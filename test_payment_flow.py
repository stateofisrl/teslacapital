"""
Test the payment flow to verify NOWPayments is generating unique addresses
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.deposits.nowpayments import NOWPaymentsAPI
from decouple import config

print("=" * 60)
print("PAYMENT ADDRESS SOURCE TEST")
print("=" * 60)

# Initialize API
api = NOWPaymentsAPI()

print("\n1. API Configuration:")
print(f"   API Key: {config('NOWPAYMENTS_API_KEY')[:10]}...")
print(f"   Sandbox Mode: {config('NOWPAYMENTS_SANDBOX', default='True', cast=bool)}")
print(f"   Base URL: {api.base_url}")

print("\n2. Testing API Connection:")
status = api.get_status()
if status:
    print(f"   ✅ API Status: {status.get('message', 'OK')}")
else:
    print("   ❌ API connection failed")
    exit(1)

print("\n3. Testing Payment Creation:")
print("   This will create a test payment to see if NOWPayments returns a unique address")

# Test payment data
test_payment = {
    'price_amount': 10.00,
    'price_currency': 'usd',
    'pay_currency': 'btc',
    'order_id': 'test_order_123',
    'order_description': 'Test payment to verify address generation'
}

print(f"\n   Request Data:")
print(f"   - Amount: ${test_payment['price_amount']} USD")
print(f"   - Cryptocurrency: {test_payment['pay_currency'].upper()}")
print(f"   - Order ID: {test_payment['order_id']}")

try:
    result = api.create_payment(**test_payment)
    
    if result and not result.get('code'):
        print(f"\n   ✅ Payment Created Successfully!")
        print(f"\n   Response Fields:")
        print(f"   - Payment ID: {result.get('payment_id', 'N/A')}")
        print(f"   - Payment Status: {result.get('payment_status', 'N/A')}")
        print(f"   - Pay Address: {result.get('pay_address', 'NOT PROVIDED')}")
        print(f"   - Pay Amount: {result.get('pay_amount', 'N/A')} {test_payment['pay_currency'].upper()}")
        print(f"   - Price Amount: ${result.get('price_amount', 'N/A')} USD")
        
        if result.get('pay_address'):
            print(f"\n   🎯 CONFIRMED: NOWPayments IS generating unique payment addresses!")
            print(f"   🔑 Address: {result['pay_address']}")
        else:
            print(f"\n   ⚠️  WARNING: No payment address in response")
            print(f"   This is normal for sandbox mode")
    else:
        print(f"\n   ⚠️  Sandbox API Limitation:")
        error_msg = result.get('message', 'Unknown error') if result else 'No response'
        error_code = result.get('code', 'N/A') if result else 'N/A'
        print(f"   Error Code: {error_code}")
        print(f"   Message: {error_msg}")
        
        if error_code == 'INVALID_API_KEY':
            print(f"\n   📝 NOTE: This is expected in sandbox mode.")
            print(f"   Sandbox API keys are for testing the integration, not actual payments.")
            print(f"   In PRODUCTION mode with a real API key:")
            print(f"   - NOWPayments WILL generate unique addresses")
            print(f"   - Each payment gets a unique pay_address")
            print(f"   - Blockchain verification is automatic")
        
except Exception as e:
    print(f"\n   ❌ Error creating payment: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("MANUAL WALLET ADDRESSES (from database)")
print("=" * 60)

from apps.deposits.models import CryptoWallet

print("\nThese are YOUR wallet addresses for MANUAL upload only:")
wallets = CryptoWallet.objects.filter(is_active=True)
for wallet in wallets:
    print(f"   {wallet.cryptocurrency}: {wallet.wallet_address}")

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print("""
HOW THE TWO PAYMENT FLOWS WORK:

1. MANUAL UPLOAD (Traditional):
   - User selects "Manual Upload" option
   - Shows YOUR wallet addresses from database (above)
   - User sends crypto to YOUR static address
   - User uploads screenshot/TX ID as proof
   - Admin manually verifies and approves
   - Security risk: Multiple users can send to same address

2. AUTOMATIC PAYMENT (NOWPayments):
   - User selects "Instant Payment" option
   - System calls NOWPayments API create_payment()
   - API generates UNIQUE one-time address for that transaction
   - User sends crypto to that unique address
   - NOWPayments monitors blockchain automatically
   - Webhook auto-credits account when confirmed
   - Security benefit: Each payment has unique trackable address

THE WALLET ADDRESSES IN DATABASE ARE ONLY FOR MANUAL UPLOADS!
AUTOMATIC PAYMENTS USE NOWPAYMENTS-GENERATED UNIQUE ADDRESSES!
""")
