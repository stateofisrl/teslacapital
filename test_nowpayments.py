"""
Test NOWPayments API connection
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.deposits.nowpayments import NOWPaymentsAPI

def test_nowpayments():
    """Test NOWPayments API connectivity."""
    print("\n" + "="*60)
    print("TESTING NOWPAYMENTS API CONNECTION")
    print("="*60 + "\n")
    
    # Initialize API client
    np_api = NOWPaymentsAPI()
    
    print(f"API Key: {np_api.api_key[:10]}..." if np_api.api_key else "API Key: NOT SET")
    print(f"IPN Secret: {np_api.ipn_secret[:10]}..." if np_api.ipn_secret else "IPN Secret: NOT SET")
    print(f"Sandbox Mode: {np_api.sandbox}")
    print(f"Base URL: {np_api.base_url}\n")
    
    # Test 1: Check API Status
    print("[1/4] Checking API Status...")
    status = np_api.get_status()
    if 'error' in status:
        print(f"   ❌ Error: {status['error']}\n")
    else:
        print(f"   ✅ Status: {status.get('message', 'OK')}\n")
    
    # Test 2: Get Available Currencies
    print("[2/4] Getting Available Currencies...")
    currencies = np_api.get_available_currencies()
    if 'error' in currencies:
        print(f"   ❌ Error: {currencies['error']}\n")
    else:
        currency_list = currencies.get('currencies', [])
        print(f"   ✅ Found {len(currency_list)} cryptocurrencies")
        print(f"   Sample: {', '.join(currency_list[:10])}\n")
    
    # Test 3: Get Estimate
    print("[3/4] Getting Crypto Estimate (100 USD to BTC)...")
    estimate = np_api.get_estimate(100, 'usd', 'btc')
    if 'error' in estimate:
        print(f"   ❌ Error: {estimate['error']}\n")
    else:
        print(f"   ✅ Estimated Amount: {estimate.get('estimated_amount')} BTC")
        print(f"   Currency From: {estimate.get('currency_from')}")
        print(f"   Currency To: {estimate.get('currency_to')}\n")
    
    # Test 4: Get Minimum Payment Amount
    print("[4/4] Getting Minimum Payment Amount (BTC)...")
    min_amount = np_api.get_minimum_payment_amount('btc', 'usd')
    if 'error' in min_amount:
        print(f"   ❌ Error: {min_amount['error']}\n")
    else:
        print(f"   ✅ Minimum BTC: {min_amount.get('min_amount')}")
        print(f"   In USD: ~${min_amount.get('fiat_equivalent', 'N/A')}\n")
    
    print("="*60)
    print("TEST COMPLETE")
    print("="*60 + "\n")
    
    # Summary
    if all('error' not in result for result in [status, currencies, estimate, min_amount]):
        print("✅ ALL TESTS PASSED - NOWPayments is configured correctly!")
        print("\nNext Steps:")
        print("1. Configure webhook in NOWPayments dashboard")
        print("2. Test creating a payment with /api/deposits/nowpayments/create/")
        print("3. Update frontend to show payment options")
    else:
        print("⚠️  SOME TESTS FAILED - Check your API credentials")
        print("\nTroubleshooting:")
        print("1. Verify API key is correct in .env file")
        print("2. Ensure IPN secret is correct")
        print("3. Check if sandbox mode is enabled in your NOWPayments account")

if __name__ == '__main__':
    test_nowpayments()
