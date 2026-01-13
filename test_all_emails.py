#!/usr/bin/env python
"""Send test emails to verify all templates are light-themed."""

import os
import django
import sys
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.users.emails import (
    send_verification_email,
    send_password_reset_email,
    send_deposit_notification,
    send_withdrawal_notification,
    send_investment_notification,
    send_investment_completed_notification
)
from apps.deposits.models import Deposit
from apps.withdrawals.models import Withdrawal
from apps.investments.models import UserInvestment, InvestmentPlan
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

def test_all_emails():
    """Send all email types to test recipient."""
    print("\n" + "="*60)
    print("TESTING ALL EMAIL TEMPLATES")
    print("="*60 + "\n")
    
    test_email = "noobodii6@gmail.com"
    
    try:
        # Get or create test user
        user = User.objects.filter(email=test_email).first()
        if not user:
            user = User.objects.create(
                email=test_email,
                username="testuser_email",
                first_name="Test",
                last_name="User",
                balance=Decimal('1000.00')
            )
            user.set_password("testpass123")
            user.save()
        
        print(f"Using test user: {user.email}\n")
        
        # 1. Verification Email
        print("1. Sending verification email...")
        send_verification_email(user, "123456")
        print("   ✓ Sent\n")
        
        # 2. Password Reset Email
        print("2. Sending password reset email...")
        reset_link = "http://127.0.0.1:8001/reset-password/test/token/"
        send_password_reset_email(user, reset_link)
        print("   ✓ Sent\n")
        
        # 3. Deposit Notification
        print("3. Sending deposit notification...")
        deposit = Deposit.objects.create(
            user=user,
            amount=Decimal('0.001'),
            cryptocurrency='BTC',
            currency_amount=Decimal('100.00'),
            status='approved'
        )
        send_deposit_notification(deposit)
        print("   ✓ Sent\n")
        
        # 4. Withdrawal Notification
        print("4. Sending withdrawal notification...")
        withdrawal = Withdrawal.objects.create(
            user=user,
            amount=Decimal('50.00'),
            cryptocurrency='BTC',
            wallet_address='test_wallet_address',
            status='completed'
        )
        send_withdrawal_notification(withdrawal)
        print("   ✓ Sent\n")
        
        # 5. Investment Notification
        print("5. Sending investment notification...")
        plan = InvestmentPlan.objects.first()
        if plan:
            investment = UserInvestment.objects.create(
                user=user,
                plan=plan,
                amount=Decimal('200.00'),
                expected_return=Decimal('240.00'),
                start_date=timezone.now(),
                end_date=timezone.now() + timedelta(days=plan.duration_days),
                status='active'
            )
            send_investment_notification(investment)
            print("   ✓ Sent\n")
        else:
            print("   ✗ No investment plan found\n")
        
        # 6. Investment Completed Notification
        print("6. Sending investment completed notification...")
        if plan:
            investment.status = 'completed'
            investment.earned = Decimal('40.00')
            investment.save()
            send_investment_completed_notification(investment)
            print("   ✓ Sent\n")
        
        print("="*60)
        print("✓ ALL TEST EMAILS SENT!")
        print(f"Check your inbox at: {test_email}")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_all_emails()
