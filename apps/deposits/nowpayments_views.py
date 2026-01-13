"""
NOWPayments Integration Views
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.conf import settings
from decimal import Decimal
import json

from .nowpayments import NOWPaymentsAPI, get_nowpayments_currency
from .models import Deposit
from apps.users.models import CustomUser


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_nowpayment(request):
    """
    Create a NOWPayments payment.
    
    Request:
    {
        "cryptocurrency": "BTC",
        "amount_usd": 100.00
    }
    
    Response:
    {
        "success": true,
        "payment_id": "123456",
        "pay_address": "bc1q...",
        "pay_amount": 0.00234,
        "pay_currency": "BTC",
        "order_id": "deposit_123",
        "payment_url": "https://nowpayments.io/payment/...",
        "deposit_id": 123
    }
    """
    try:
        cryptocurrency = request.data.get('cryptocurrency')
        amount_usd = request.data.get('amount_usd')
        
        if not cryptocurrency or not amount_usd:
            return Response({
                'success': False,
                'error': 'cryptocurrency and amount_usd are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate amount
        try:
            amount_usd = Decimal(str(amount_usd))
            if amount_usd <= 0:
                raise ValueError('Amount must be positive')
        except (ValueError, TypeError) as e:
            return Response({
                'success': False,
                'error': f'Invalid amount: {str(e)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create deposit record first
        deposit = Deposit.objects.create(
            user=request.user,
            cryptocurrency=cryptocurrency,
            currency_amount=amount_usd,
            amount=Decimal('0'),  # Will be updated when payment is received
            proof_type='transaction_id',
            proof_content='Pending NOWPayments confirmation',
            status='pending'
        )
        
        # Initialize NOWPayments API
        np_api = NOWPaymentsAPI()
        
        # Convert cryptocurrency to NOWPayments format
        pay_currency = get_nowpayments_currency(cryptocurrency)
        
        # Build callback URL
        if settings.DEBUG:
            domain = 'http://127.0.0.1:8001'
        else:
            # Use first non-wildcard host from ALLOWED_HOSTS, or get from request
            domain = settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS and settings.ALLOWED_HOSTS[0] != '*' else request.get_host()
            domain = f'https://{domain}' if not domain.startswith('http') else domain
        
        callback_url = f'{domain}/api/deposits/nowpayments/callback/'
        success_url = f'{domain}/deposits/?payment=success'
        cancel_url = f'{domain}/deposits/?payment=cancelled'
        
        # Create payment
        order_id = f'deposit_{deposit.id}'
        payment_result = np_api.create_payment(
            price_amount=float(amount_usd),
            price_currency='usd',
            pay_currency=pay_currency,
            order_id=order_id,
            order_description=f'Deposit ${amount_usd} to Tesla Capital',
            ipn_callback_url=callback_url,
            success_url=success_url,
            cancel_url=cancel_url
        )
        
        # Check for errors in NOWPayments response
        if 'error' in payment_result or 'code' in payment_result or not payment_result.get('pay_address'):
            error_msg = payment_result.get('error') or payment_result.get('message') or 'Payment creation failed'
            
            deposit.status = 'rejected'
            deposit.admin_notes = f'NOWPayments error: {error_msg}'
            deposit.save()
            
            return Response({
                'success': False,
                'error': error_msg
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update deposit with payment info
        deposit.proof_content = f'NOWPayments ID: {payment_result.get("payment_id")}'
        deposit.amount = Decimal(str(payment_result.get('pay_amount', 0)))
        deposit.save()
        
        return Response({
            'success': True,
            'payment_id': payment_result.get('payment_id'),
            'pay_address': payment_result.get('pay_address'),
            'pay_amount': payment_result.get('pay_amount'),
            'pay_currency': payment_result.get('pay_currency'),
            'order_id': order_id,
            'payment_url': payment_result.get('payment_url'),
            'deposit_id': deposit.id,
            'expires_at': payment_result.get('expiration_estimate_date')
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_payment_status(request, payment_id):
    """
    Check NOWPayments payment status.
    
    GET /api/deposits/nowpayments/status/{payment_id}/
    
    Response:
    {
        "success": true,
        "payment_status": "waiting|confirming|confirmed|finished|failed",
        "pay_amount": 0.00234,
        "actually_paid": 0.00234,
        "outcome_amount": 100.00
    }
    """
    try:
        np_api = NOWPaymentsAPI()
        payment_result = np_api.get_payment_status(payment_id)
        
        if 'error' in payment_result:
            return Response({
                'success': False,
                'error': payment_result['error']
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'payment_status': payment_result.get('payment_status'),
            'pay_amount': payment_result.get('pay_amount'),
            'actually_paid': payment_result.get('actually_paid'),
            'outcome_amount': payment_result.get('outcome_amount'),
            'created_at': payment_result.get('created_at'),
            'updated_at': payment_result.get('updated_at')
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def nowpayments_callback(request):
    """
    NOWPayments IPN callback handler.
    
    This endpoint receives automatic updates from NOWPayments when payment status changes.
    Must be publicly accessible (no authentication required).
    
    NOWPayments will send:
    {
        "payment_id": 123456,
        "payment_status": "finished",
        "pay_address": "bc1q...",
        "price_amount": 100,
        "price_currency": "usd",
        "pay_amount": 0.00234,
        "pay_currency": "btc",
        "order_id": "deposit_123",
        "order_description": "...",
        "actually_paid": 0.00234,
        "outcome_amount": 100,
        "created_at": "2026-01-12T12:00:00.000Z",
        "updated_at": "2026-01-12T12:05:00.000Z"
    }
    """
    try:
        # Get signature from headers
        signature = request.META.get('HTTP_X_NOWPAYMENTS_SIG', '')
        
        # Get payload
        if isinstance(request.body, bytes):
            body = json.loads(request.body.decode('utf-8'))
        else:
            body = json.loads(request.body)
        
        # Verify signature
        np_api = NOWPaymentsAPI()
        if not np_api.verify_ipn(body, signature):
            print('[NOWPAYMENTS] Invalid IPN signature')
            return Response({
                'success': False,
                'error': 'Invalid signature'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Extract payment info
        payment_id = body.get('payment_id')
        payment_status = body.get('payment_status')
        order_id = body.get('order_id')
        outcome_amount = body.get('outcome_amount')
        actually_paid = body.get('actually_paid')
        
        print(f'[NOWPAYMENTS] Callback received: payment_id={payment_id}, status={payment_status}, order_id={order_id}')
        
        # Extract deposit ID from order_id (format: "deposit_123")
        if order_id and order_id.startswith('deposit_'):
            deposit_id = int(order_id.split('_')[1])
            
            try:
                deposit = Deposit.objects.get(id=deposit_id)
                
                # Update deposit based on payment status
                if payment_status in ['finished', 'confirmed']:
                    # Payment successful - approve deposit
                    if deposit.status != 'approved':
                        deposit.status = 'approved'
                        deposit.approved_at = timezone.now()
                        deposit.admin_notes = f'Auto-approved via NOWPayments. Payment ID: {payment_id}'
                        
                        # Update actual crypto amount received
                        if actually_paid:
                            deposit.amount = Decimal(str(actually_paid))
                        
                        # Credit user account
                        user = deposit.user
                        user.balance += deposit.currency_amount
                        user.save()
                        
                        deposit.save()
                        
                        print(f'[NOWPAYMENTS] Deposit #{deposit.id} approved. User {user.email} credited ${deposit.currency_amount}')
                
                elif payment_status in ['failed', 'expired', 'refunded']:
                    # Payment failed - reject deposit
                    if deposit.status != 'rejected':
                        deposit.status = 'rejected'
                        deposit.admin_notes = f'Payment {payment_status} via NOWPayments. Payment ID: {payment_id}'
                        deposit.save()
                        
                        print(f'[NOWPAYMENTS] Deposit #{deposit.id} rejected due to {payment_status}')
                
                else:
                    # Payment still in progress - update notes
                    deposit.admin_notes = f'Payment status: {payment_status}. Payment ID: {payment_id}'
                    deposit.save()
                    
                    print(f'[NOWPAYMENTS] Deposit #{deposit.id} status updated: {payment_status}')
                
            except Deposit.DoesNotExist:
                print(f'[NOWPAYMENTS] Deposit not found for order_id: {order_id}')
        
        return Response({'success': True}, status=status.HTTP_200_OK)
        
    except Exception as e:
        print(f'[NOWPAYMENTS] Callback error: {str(e)}')
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_cryptocurrencies(request):
    """
    Get list of available cryptocurrencies from NOWPayments.
    
    Response:
    {
        "success": true,
        "currencies": ["btc", "eth", "usdt", ...]
    }
    """
    try:
        np_api = NOWPaymentsAPI()
        result = np_api.get_available_currencies()
        
        if 'error' in result:
            return Response({
                'success': False,
                'error': result['error']
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'currencies': result.get('currencies', [])
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_crypto_estimate(request):
    """
    Get crypto amount estimate for USD amount.
    
    GET /api/deposits/nowpayments/estimate/?amount=100&currency=btc
    
    Response:
    {
        "success": true,
        "estimated_amount": 0.00234,
        "currency_from": "usd",
        "currency_to": "btc"
    }
    """
    try:
        amount = request.GET.get('amount')
        currency = request.GET.get('currency', 'btc')
        
        if not amount:
            return Response({
                'success': False,
                'error': 'amount parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        np_api = NOWPaymentsAPI()
        currency_np = get_nowpayments_currency(currency.upper())
        
        result = np_api.get_estimate(
            amount_usd=float(amount),
            currency_from='usd',
            currency_to=currency_np
        )
        
        if 'error' in result:
            return Response({
                'success': False,
                'error': result['error']
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'estimated_amount': result.get('estimated_amount'),
            'currency_from': result.get('currency_from'),
            'currency_to': result.get('currency_to'),
            'amount_from': result.get('amount_from')
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Import timezone for datetime operations
from django.utils import timezone
