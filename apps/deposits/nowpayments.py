"""
NOWPayments API Integration
https://documenter.getpostman.com/view/7907941/S1a32n38
"""

import requests
import hashlib
import hmac
from decimal import Decimal
from django.conf import settings


class NOWPaymentsAPI:
    """
    NOWPayments API client for cryptocurrency payments.
    """
    
    def __init__(self):
        self.api_key = getattr(settings, 'NOWPAYMENTS_API_KEY', '')
        self.ipn_secret = getattr(settings, 'NOWPAYMENTS_IPN_SECRET', '')
        self.sandbox = getattr(settings, 'NOWPAYMENTS_SANDBOX', True)
        
        if self.sandbox:
            self.base_url = 'https://api-sandbox.nowpayments.io/v1'
        else:
            self.base_url = 'https://api.nowpayments.io/v1'
        
        self.headers = {
            'x-api-key': self.api_key,
            'Content-Type': 'application/json'
        }
    
    def get_status(self):
        """Check API status."""
        try:
            response = requests.get(f'{self.base_url}/status', headers=self.headers)
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_available_currencies(self):
        """Get list of available cryptocurrencies."""
        try:
            response = requests.get(f'{self.base_url}/currencies', headers=self.headers)
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_estimate(self, amount_usd, currency_from='usd', currency_to='btc'):
        """
        Get estimated crypto amount for USD amount.
        
        Args:
            amount_usd: Amount in USD
            currency_from: Source currency (default: 'usd')
            currency_to: Target cryptocurrency
        """
        try:
            params = {
                'amount': float(amount_usd),
                'currency_from': currency_from.lower(),
                'currency_to': currency_to.lower()
            }
            response = requests.get(
                f'{self.base_url}/estimate',
                params=params,
                headers=self.headers
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def create_payment(self, price_amount, price_currency, pay_currency, order_id, 
                      order_description=None, ipn_callback_url=None, success_url=None, 
                      cancel_url=None):
        """
        Create a payment.
        
        Args:
            price_amount: Amount in fiat/crypto (e.g., 100 for $100)
            price_currency: Currency of price_amount (e.g., 'usd')
            pay_currency: Cryptocurrency to receive (e.g., 'btc')
            order_id: Your unique order ID
            order_description: Optional description
            ipn_callback_url: Optional webhook URL
            success_url: Optional success redirect URL
            cancel_url: Optional cancel redirect URL
        
        Returns:
            Payment details including payment address and amount
        """
        try:
            payload = {
                'price_amount': float(price_amount),
                'price_currency': price_currency.lower(),
                'pay_currency': pay_currency.lower(),
                'order_id': str(order_id),
                'order_description': order_description or f'Deposit {order_id}',
            }
            
            if ipn_callback_url:
                payload['ipn_callback_url'] = ipn_callback_url
            if success_url:
                payload['success_url'] = success_url
            if cancel_url:
                payload['cancel_url'] = cancel_url
            
            response = requests.post(
                f'{self.base_url}/payment',
                json=payload,
                headers=self.headers
            )
            
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_payment_status(self, payment_id):
        """
        Get payment status.
        
        Args:
            payment_id: NOWPayments payment ID
        
        Returns:
            Payment status and details
        """
        try:
            response = requests.get(
                f'{self.base_url}/payment/{payment_id}',
                headers=self.headers
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_minimum_payment_amount(self, currency_from, currency_to='usd'):
        """
        Get minimum payment amount for a cryptocurrency.
        
        Args:
            currency_from: Cryptocurrency code (e.g., 'btc')
            currency_to: Target currency (default: 'usd')
        """
        try:
            params = {
                'currency_from': currency_from.lower(),
                'currency_to': currency_to.lower()
            }
            response = requests.get(
                f'{self.base_url}/min-amount',
                params=params,
                headers=self.headers
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def verify_ipn(self, request_data, request_signature):
        """
        Verify IPN callback signature.
        
        Args:
            request_data: JSON payload from callback
            request_signature: x-nowpayments-sig header value
        
        Returns:
            True if signature is valid, False otherwise
        """
        try:
            # Sort keys and create string
            sorted_data = dict(sorted(request_data.items()))
            data_string = str(sorted_data)
            
            # Calculate HMAC
            signature = hmac.new(
                self.ipn_secret.encode('utf-8'),
                data_string.encode('utf-8'),
                hashlib.sha512
            ).hexdigest()
            
            return signature == request_signature
        except Exception as e:
            print(f"[NOWPAYMENTS] IPN verification error: {e}")
            return False
    
    def create_invoice(self, price_amount, price_currency, order_id, 
                      order_description=None, success_url=None, cancel_url=None):
        """
        Create an invoice (payment page).
        
        Args:
            price_amount: Amount in fiat (e.g., 100 for $100)
            price_currency: Currency (e.g., 'usd')
            order_id: Your unique order ID
            order_description: Optional description
            success_url: Optional success redirect URL
            cancel_url: Optional cancel redirect URL
        
        Returns:
            Invoice details with payment page URL
        """
        try:
            payload = {
                'price_amount': float(price_amount),
                'price_currency': price_currency.lower(),
                'order_id': str(order_id),
                'order_description': order_description or f'Deposit {order_id}',
            }
            
            if success_url:
                payload['success_url'] = success_url
            if cancel_url:
                payload['cancel_url'] = cancel_url
            
            response = requests.post(
                f'{self.base_url}/invoice',
                json=payload,
                headers=self.headers
            )
            
            return response.json()
        except Exception as e:
            return {'error': str(e)}


# Currency mapping from your CryptoWallet choices to NOWPayments
CURRENCY_MAPPING = {
    'BTC': 'btc',
    'ETH': 'eth',
    'USDT-ERC20': 'usdterc20',
    'USDT-TRC20': 'usdttrc20',
    'USDT-BEP20': 'usdtbep20',
    'USDC': 'usdc',
    'BNB': 'bnb',
    'LTC': 'ltc',
    'XRP': 'xrp',
    'ADA': 'ada',
}


def get_nowpayments_currency(crypto_choice):
    """Convert your cryptocurrency choice to NOWPayments currency code."""
    return CURRENCY_MAPPING.get(crypto_choice, crypto_choice.lower())
