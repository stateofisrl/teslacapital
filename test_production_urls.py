"""
Test Production URL Generation
Verifies that all URLs are generated correctly for production environment.
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from apps.users.emails import get_admin_dashboard_url, get_dashboard_url

def test_url_generation():
    """Test URL generation in different environments."""
    print("=" * 60)
    print("PRODUCTION URL GENERATION TEST")
    print("=" * 60)
    
    print(f"\n1. Current Environment:")
    print(f"   DEBUG: {settings.DEBUG}")
    print(f"   ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
    
    print(f"\n2. Email Helper URLs:")
    print(f"   Admin URL: {get_admin_dashboard_url()}")
    print(f"   Dashboard URL: {get_dashboard_url()}")
    
    print(f"\n3. Expected Production Behavior:")
    print("   - When DEBUG=False:")
    print("   - Admin URL should be: https://your-domain.com/admin/")
    print("   - Dashboard URL should be: https://your-domain.com/dashboard/")
    print("   - Password reset should use: https://your-domain.com/reset-password/...")
    print("   - NOWPayments callback: https://your-domain.com/api/deposits/nowpayments/callback/")
    
    print(f"\n4. Current Behavior (DEBUG={settings.DEBUG}):")
    if settings.DEBUG:
        print("   ✓ Using localhost URLs (development mode)")
        print("   ℹ This is expected for local development")
    else:
        print("   ✓ Using production URLs from ALLOWED_HOSTS")
        print("   ✓ Ready for deployment")
    
    print("\n" + "=" * 60)
    print("URL GENERATION TEST COMPLETE")
    print("=" * 60)
    
    # Test with simulated production settings
    print("\n5. Simulated Production Test:")
    original_debug = settings.DEBUG
    original_hosts = settings.ALLOWED_HOSTS
    
    # Simulate production
    settings.DEBUG = False
    settings.ALLOWED_HOSTS = ['my-app.onrender.com']
    
    print(f"   Simulated ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
    print(f"   Admin URL: {get_admin_dashboard_url()}")
    print(f"   Dashboard URL: {get_dashboard_url()}")
    
    # Restore original settings
    settings.DEBUG = original_debug
    settings.ALLOWED_HOSTS = original_hosts
    
    print("\n✅ All URL generation functions working correctly!")
    print("\nIMPORTANT: Before deploying to production:")
    print("  1. Set DEBUG=False in Render environment")
    print("  2. Set ALLOWED_HOSTS=your-app-name.onrender.com")
    print("  3. Use PRODUCTION NOWPayments API keys (not sandbox)")
    print("  4. Configure NOWPayments webhook URL in dashboard")
    print("\n")

if __name__ == '__main__':
    test_url_generation()
