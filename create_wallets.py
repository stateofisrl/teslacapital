"""
Create sample crypto wallet addresses
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.deposits.models import CryptoWallet

def create_sample_wallets():
    """Create sample cryptocurrency wallet addresses."""
    
    print("\n" + "="*60)
    print("CREATING CRYPTO WALLET ADDRESSES")
    print("="*60 + "\n")
    
    wallets_data = [
        {
            'cryptocurrency': 'BTC',
            'wallet_address': 'bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh',
            'name': 'Bitcoin'
        },
        {
            'cryptocurrency': 'ETH',
            'wallet_address': '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
            'name': 'Ethereum'
        },
        {
            'cryptocurrency': 'USDT-ERC20',
            'wallet_address': '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
            'name': 'USDT (ERC-20)'
        },
        {
            'cryptocurrency': 'USDT-TRC20',
            'wallet_address': 'TYASr5UV6HEcXatwdFQfmLVUqQQQMUxHLS',
            'name': 'USDT (TRC-20)'
        },
        {
            'cryptocurrency': 'USDT-BEP20',
            'wallet_address': '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
            'name': 'USDT (BEP-20)'
        },
        {
            'cryptocurrency': 'USDC',
            'wallet_address': '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
            'name': 'USD Coin'
        },
        {
            'cryptocurrency': 'BNB',
            'wallet_address': 'bnb1grpf0955h0ykzq3ar5nmum7y6gdfl6lxfn46h2',
            'name': 'Binance Coin'
        },
        {
            'cryptocurrency': 'LTC',
            'wallet_address': 'LQTpS4RFpYm4WGKvNUMPmWRbWEECnGAGhm',
            'name': 'Litecoin'
        },
        {
            'cryptocurrency': 'XRP',
            'wallet_address': 'rEb8TK3gBgk5auZkwc6sHnwrGVJH8DuaLh',
            'name': 'Ripple'
        },
        {
            'cryptocurrency': 'ADA',
            'wallet_address': 'addr1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh0123456789',
            'name': 'Cardano'
        },
    ]
    
    created_count = 0
    updated_count = 0
    
    for wallet_data in wallets_data:
        crypto = wallet_data['cryptocurrency']
        address = wallet_data['wallet_address']
        name = wallet_data['name']
        
        wallet, created = CryptoWallet.objects.update_or_create(
            cryptocurrency=crypto,
            defaults={
                'wallet_address': address,
                'is_active': True
            }
        )
        
        if created:
            print(f"✓ Created: {name} ({crypto})")
            print(f"  Address: {address}")
            created_count += 1
        else:
            print(f"✓ Updated: {name} ({crypto})")
            print(f"  Address: {address}")
            updated_count += 1
        print()
    
    print("="*60)
    print(f"SUMMARY: {created_count} created, {updated_count} updated")
    print(f"Total active wallets: {CryptoWallet.objects.filter(is_active=True).count()}")
    print("="*60 + "\n")
    
    print("⚠️  IMPORTANT: These are sample addresses!")
    print("Replace them with your actual wallet addresses in Django Admin:")
    print("http://127.0.0.1:8001/admin/deposits/cryptowallet/\n")

if __name__ == '__main__':
    create_sample_wallets()
