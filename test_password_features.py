#!/usr/bin/env python
"""Test password reset and change password functionality."""

import os
import django
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.users.emails import send_password_reset_email
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes

User = get_user_model()

def test_forgot_password_email():
    """Test sending forgot password email."""
    print("\n" + "="*60)
    print("TESTING FORGOT PASSWORD EMAIL")
    print("="*60 + "\n")
    
    # Use the test email
    test_email = "noobodii6@gmail.com"
    
    try:
        user = User.objects.filter(email=test_email).first()
        
        if not user:
            print(f"❌ No user found with email: {test_email}")
            print("Creating test user...")
            user = User.objects.create(
                email=test_email,
                username=f"testuser_password",
                first_name="Test",
                last_name="User"
            )
            user.set_password("testpass123")
            user.save()
            print(f"✓ Test user created: {user.email}")
        else:
            print(f"✓ User found: {user.email}")
        
        # Generate token and reset link
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        reset_link = f"http://127.0.0.1:8001/reset-password/{uid}/{token}/"
        
        print(f"\nSending password reset email...")
        print(f"To: {user.email}")
        print(f"Reset Link: {reset_link}")
        print(f"Token: {token}")
        print(f"UID: {uid}\n")
        
        # Send email
        send_password_reset_email(user, reset_link)
        
        print("\n✓ Password reset email test completed!")
        print("Check your email inbox at:", test_email)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_forgot_password_email()
