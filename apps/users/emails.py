"""
Email utilities for user notifications.
"""

from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def get_admin_dashboard_url():
    """Get admin dashboard URL."""
    if settings.DEBUG:
        return "http://127.0.0.1:8001/admin/"
    else:
        domain = settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS and settings.ALLOWED_HOSTS[0] != '*' else 'qfs-investment-platform.onrender.com'
        return f"https://{domain}/admin/"


def get_dashboard_url():
    """Get user dashboard URL."""
    if settings.DEBUG:
        return "http://127.0.0.1:8001/dashboard/"
    else:
        domain = settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS and settings.ALLOWED_HOSTS[0] != '*' else 'qfs-investment-platform.onrender.com'
        return f"https://{domain}/dashboard/"


def send_verification_email(user, verification_code):
    """Send email verification code to user."""
    subject = 'Verify Your Email Address'
    
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="color-scheme" content="light only">
        <meta name="supported-color-schemes" content="light">
        <style type="text/css">
            @media (prefers-color-scheme: dark) {{
                .force-light {{ background-color: #ffffff !important; color: #000000 !important; }}
                .force-light-bg {{ background-color: #f8f9fa !important; }}
            }}
        </style>
    </head>
    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; background-color: #f8f9fa !important; color-scheme: light only;">
        <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 40px 20px;">
            <div class="force-light" style="max-width: 600px; margin: 0 auto; background-color: #ffffff !important; border: 1px solid #dee2e6; box-shadow: 0 2px 8px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">
                <div class="force-light" style="padding: 40px 30px; background-color: #ffffff !important;">
                    <h2 style="color: #212529 !important; margin: 0 0 20px 0; font-size: 24px; font-weight: 600;">✉️ Verify Your Email</h2>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 15px 0; font-size: 16px;">Hello <strong>{user.first_name}</strong>,</p>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 25px 0; font-size: 16px;">
                        Thank you for joining Tesla Capital! Please verify your email address to activate your account.
                    </p>
                    <div style="background: linear-gradient(135deg, #e7f3ff 0%, #f0f7ff 100%); padding: 30px; border-radius: 8px; margin: 25px 0; text-align: center; border: 2px solid #0066cc;">
                        <p style="color: #0066cc !important; margin: 0 0 15px 0; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 2px;">Verification Code</p>
                        <div class="force-light" style="background-color: #ffffff !important; padding: 25px; border-radius: 8px; border: 2px solid #0066cc; box-shadow: 0 2px 4px rgba(0,102,204,0.1);">
                            <h1 style="color: #0066cc !important; font-size: 36px; letter-spacing: 10px; margin: 0; font-family: 'Courier New', monospace; font-weight: 800;">{verification_code}</h1>
                        </div>
                    </div>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 15px 0; font-size: 16px;">
                        Enter this code on the verification page to complete your registration.
                    </p>
                    <div style="background-color: #fff3cd !important; border-left: 4px solid #ffc107; padding: 15px 20px; margin: 25px 0; border-radius: 4px;">
                        <p style="color: #856404 !important; margin: 0; font-size: 14px; line-height: 1.6;">
                            ⏰ <strong>Expires in 24 hours</strong> • If you didn't request this, please ignore this email.
                        </p>
                    </div>
                </div>
                <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 25px 30px; border-top: 1px solid #dee2e6;">
                    <p style="color: #6c757d !important; font-size: 13px; line-height: 1.6; margin: 0; text-align: center;">
                        © 2026 Tesla Capital • Secure Investment Platform
                    </p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = f"""
Verify Your Email Address

Hello {user.first_name},

Thank you for signing up! To complete your registration, please verify your email address.

Your verification code: {verification_code}

Enter this code on the verification page to activate your account.

This code expires in 24 hours. If you didn't request this, please ignore this email.
    """
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
        fail_silently=False,
    )


def send_password_reset_email(user, reset_link):
    """Send password reset email to user."""
    subject = 'Reset Your Password - Tesla Capital'
    
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="color-scheme" content="light only">
        <meta name="supported-color-schemes" content="light">
        <style type="text/css">
            @media (prefers-color-scheme: dark) {{
                .force-light {{ background-color: #ffffff !important; color: #000000 !important; }}
                .force-light-bg {{ background-color: #f8f9fa !important; }}
            }}
        </style>
    </head>
    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; background-color: #f8f9fa !important; color-scheme: light only;">
        <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 40px 20px;">
            <div class="force-light" style="max-width: 600px; margin: 0 auto; background-color: #ffffff !important; border: 1px solid #dee2e6; box-shadow: 0 2px 8px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">
                <div class="force-light" style="padding: 40px 30px; background-color: #ffffff !important;">
                    <h2 style="color: #212529 !important; margin: 0 0 20px 0; font-size: 24px; font-weight: 600;">🔐 Reset Password</h2>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 15px 0; font-size: 16px;">Hi <strong>{user.first_name}</strong>,</p>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 25px 0; font-size: 16px;">
                        We received a request to reset your password. Click the button below to create a new password.
                    </p>
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{reset_link}" style="background: linear-gradient(135deg, #0066cc 0%, #0052a3 100%); color: #ffffff !important; padding: 16px 40px; text-decoration: none; border-radius: 8px; font-weight: 600; font-size: 16px; display: inline-block; box-shadow: 0 4px 12px rgba(0,102,204,0.3);">
                            Reset Your Password →
                        </a>
                    </div>
                    <div style="background-color: #fff3cd !important; border-left: 4px solid #ffc107; padding: 15px 20px; margin: 25px 0; border-radius: 4px;">
                        <p style="color: #856404 !important; font-size: 14px; margin: 0; line-height: 1.6;">
                            🔒 <strong>Security Notice:</strong> Link expires in 24 hours. Didn't request this? Ignore this email.
                        </p>
                    </div>
                    <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 15px; border-radius: 6px; margin: 20px 0;">
                        <p style="color: #6c757d !important; font-size: 13px; line-height: 1.5; margin: 0;">
                            <strong>Button not working?</strong> Copy this link:<br>
                            <span style="color: #0066cc !important; word-break: break-all; font-family: monospace; font-size: 12px;">{reset_link}</span>
                        </p>
                    </div>
                </div>
                <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 25px 30px; border-top: 1px solid #dee2e6;">
                    <p style="color: #6c757d !important; font-size: 13px; line-height: 1.6; margin: 0; text-align: center;">
                        © 2026 Tesla Capital • Secure Investment Platform
                    </p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    print(f"[EMAIL] Sending password reset email to {user.email}")
    print(f"[EMAIL] Reset link: {reset_link}")
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
        fail_silently=False,
    )
    
    print(f"[EMAIL] Password reset email sent successfully to {user.email}")


def send_deposit_notification(deposit):
    """Send email notification when deposit is approved."""
    user = deposit.user
    subject = f'Deposit {"Approved" if deposit.status == "approved" else "Rejected"} - Tesla Capital'
    
    # Use currency_amount (USD) for display, fallback to amount if not set
    amount_display = f"${deposit.currency_amount:,.2f}" if deposit.currency_amount else f"{deposit.amount} {deposit.cryptocurrency}"
    
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="color-scheme" content="light only">
        <meta name="supported-color-schemes" content="light">
        <style type="text/css">
            @media (prefers-color-scheme: dark) {{
                .force-light {{ background-color: #ffffff !important; color: #000000 !important; }}
                .force-light-bg {{ background-color: #f8f9fa !important; }}
            }}
        </style>
    </head>
    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; background-color: #f8f9fa !important; color-scheme: light only;">
        <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 40px 20px;">
            <div class="force-light" style="max-width: 600px; margin: 0 auto; background-color: #ffffff !important; border: 1px solid #dee2e6; box-shadow: 0 2px 8px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">
                <div class="force-light" style="padding: 40px 30px; background-color: #ffffff !important;">
                    <h2 style="color: #212529 !important; margin: 0 0 20px 0; font-size: 24px; font-weight: 600;">{'✅' if deposit.status == 'approved' else '❌'} Deposit {deposit.get_status_display()}</h2>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 15px 0; font-size: 16px;">Hi <strong>{user.first_name}</strong>,</p>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 25px 0; font-size: 16px;">
                        Your deposit of <strong style="color: #0066cc !important; font-size: 18px;">{amount_display}</strong> has been <strong>{deposit.get_status_display().lower()}</strong>.
                    </p>
                    <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 25px; border-radius: 8px; margin: 25px 0; border: 2px solid #dee2e6;">
                        <p style="color: #0066cc !important; margin: 0 0 15px 0; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 2px;">Transaction Details</p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Amount: <strong style="color: #212529 !important;">{amount_display}</strong></p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Crypto: <strong style="color: #212529 !important;">{deposit.amount:.8f} {deposit.cryptocurrency}</strong></p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Status: <strong style="color: #{'28a745' if deposit.status == 'approved' else 'dc3545'} !important;">{deposit.get_status_display()}</strong></p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Date: <strong style="color: #212529 !important;">{deposit.created_at.strftime('%B %d, %Y at %I:%M %p')}</strong></p>
                    </div>
                    {"<div style='background-color: #d4edda !important; border-left: 4px solid #28a745; padding: 15px 20px; margin: 20px 0; border-radius: 4px;'><p style='color: #155724 !important; margin: 0; font-size: 15px; font-weight: 500;'>✓ Your account balance has been successfully credited.</p></div>" if deposit.status == 'approved' else "<div style='background-color: #f8d7da !important; border-left: 4px solid #dc3545; padding: 15px 20px; margin: 20px 0; border-radius: 4px;'><p style='color: #721c24 !important; margin: 0; font-size: 15px; font-weight: 500;'>✗ Contact support for questions about this rejection.</p></div>"}
                    <p style="color: #495057 !important; line-height: 1.7; margin: 20px 0 15px 0; font-size: 16px;">
                        <a href="{settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS and settings.ALLOWED_HOSTS[0] != '*' else 'http://127.0.0.1:8001'}/dashboard/" style="background: linear-gradient(135deg, #0066cc 0%, #0052a3 100%); color: #ffffff !important; padding: 12px 30px; text-decoration: none; border-radius: 8px; font-weight: 600; font-size: 15px; display: inline-block; box-shadow: 0 4px 12px rgba(0,102,204,0.3);">View Dashboard →</a>
                    </p>
                </div>
                <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 25px 30px; border-top: 1px solid #dee2e6;">
                    <p style="color: #6c757d !important; font-size: 13px; line-height: 1.6; margin: 0; text-align: center;">
                        © 2026 Tesla Capital • Secure Investment Platform
                    </p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_withdrawal_notification(withdrawal):
    """Send email notification when withdrawal is processed."""
    user = withdrawal.user
    subject = f'Withdrawal {withdrawal.get_status_display()} - Tesla Capital'
    
    # Use amount (already in USD) for display
    amount_display = f"${withdrawal.amount:,.2f}"
    
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="color-scheme" content="light only">
        <meta name="supported-color-schemes" content="light">
        <style type="text/css">
            @media (prefers-color-scheme: dark) {{
                .force-light {{ background-color: #ffffff !important; color: #000000 !important; }}
                .force-light-bg {{ background-color: #f8f9fa !important; }}
            }}
        </style>
    </head>
    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; background-color: #f8f9fa !important; color-scheme: light only;">
        <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 40px 20px;">
            <div class="force-light" style="max-width: 600px; margin: 0 auto; background-color: #ffffff !important; border: 1px solid #dee2e6; box-shadow: 0 2px 8px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">
                <div class="force-light" style="padding: 40px 30px; background-color: #ffffff !important;">
                    <h2 style="color: #212529 !important; margin: 0 0 20px 0; font-size: 24px; font-weight: 600;">{'✅' if withdrawal.status == 'completed' else '❌' if withdrawal.status == 'rejected' else '⏳'} Withdrawal {withdrawal.get_status_display()}</h2>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 15px 0; font-size: 16px;">Hi <strong>{user.first_name}</strong>,</p>
                    <p style="color: #495057 !important; line-height: 1.7; margin: 0 0 25px 0; font-size: 16px;">
                        Your withdrawal request of <strong style="color: #0066cc !important; font-size: 18px;">{amount_display}</strong> has been <strong>{withdrawal.get_status_display().lower()}</strong>.
                    </p>
                    <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 25px; border-radius: 8px; margin: 25px 0; border: 2px solid #dee2e6;">
                        <p style="color: #0066cc !important; margin: 0 0 15px 0; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 2px;">Transaction Details</p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Amount: <strong style="color: #212529 !important;">{amount_display}</strong></p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Cryptocurrency: <strong style="color: #212529 !important;">{withdrawal.cryptocurrency}</strong></p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Status: <strong style="color: #{'28a745' if withdrawal.status == 'completed' else 'dc3545' if withdrawal.status == 'rejected' else 'ffc107'} !important;">{withdrawal.get_status_display()}</strong></p>
                        <p style="color: #495057 !important; margin: 10px 0; font-size: 15px;">Date: <strong style="color: #212529 !important;">{withdrawal.created_at.strftime('%B %d, %Y at %I:%M %p')}</strong></p>
                    </div>
                    {"<div style='background-color: #d4edda !important; border-left: 4px solid #28a745; padding: 15px 20px; margin: 20px 0; border-radius: 4px;'><p style='color: #155724 !important; margin: 0; font-size: 15px; font-weight: 500;'>✓ Your funds have been sent to your wallet.</p></div>" if withdrawal.status == 'completed' else "<div style='background-color: #f8d7da !important; border-left: 4px solid #dc3545; padding: 15px 20px; margin: 20px 0; border-radius: 4px;'><p style='color: #721c24 !important; margin: 0; font-size: 15px; font-weight: 500;'>✗ Balance refunded. Contact support for details.</p></div>" if withdrawal.status == 'rejected' else "<div style='background-color: #fff3cd !important; border-left: 4px solid #ffc107; padding: 15px 20px; margin: 20px 0; border-radius: 4px;'><p style='color: #856404 !important; margin: 0; font-size: 15px; font-weight: 500;'>⏳ Your withdrawal is being processed.</p></div>"}
                    <p style="color: #495057 !important; line-height: 1.7; margin: 20px 0 15px 0; font-size: 16px;">
                        <a href="{settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS and settings.ALLOWED_HOSTS[0] != '*' else 'http://127.0.0.1:8001'}/withdrawals/" style="background: linear-gradient(135deg, #0066cc 0%, #0052a3 100%); color: #ffffff !important; padding: 12px 30px; text-decoration: none; border-radius: 8px; font-weight: 600; font-size: 15px; display: inline-block; box-shadow: 0 4px 12px rgba(0,102,204,0.3);">View Withdrawals →</a>
                    </p>
                </div>
                <div class="force-light-bg" style="background-color: #f8f9fa !important; padding: 25px 30px; border-top: 1px solid #dee2e6;">
                    <p style="color: #6c757d !important; font-size: 13px; line-height: 1.6; margin: 0; text-align: center;">
                        © 2026 Tesla Capital • Secure Investment Platform
                    </p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_admin_deposit_notification(deposit):
    """Send email notification to admin when new deposit is created."""
    from django.core.mail import EmailMultiAlternatives
    import os
    
    if not settings.ADMIN_EMAIL:
        print("[EMAIL] No ADMIN_EMAIL configured, skipping admin notification")
        return
    
    user = deposit.user
    # Use currency_amount (USD) for display
    amount_display = f"${deposit.currency_amount:,.2f}" if deposit.currency_amount else f"{deposit.amount} {deposit.cryptocurrency}"
    subject = f'New Deposit Request - {amount_display} from {user.get_full_name()}'
    admin_url = get_admin_dashboard_url()
    
    # Build the full URL for the screenshot
    screenshot_url = ""
    if deposit.proof_image:
        base_url = "https://qfs-investment-platform.onrender.com" if not settings.DEBUG else "http://127.0.0.1:8001"
        screenshot_url = f"{base_url}{deposit.proof_image.url}"
    
    print(f"[EMAIL] Preparing admin deposit notification:")
    print(f"  From: {settings.DEFAULT_FROM_EMAIL}")
    print(f"  To: {settings.ADMIN_EMAIL}")
    print(f"  Subject: {subject}")
    print(f"  Screenshot URL: {screenshot_url}")
    
    html_message = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #ffffff; color: #1f2937; padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e5e7eb; padding: 30px; border-radius: 8px;">
            <h2 style="color: #f59e0b; margin-bottom: 20px;">⚠️ New Deposit Pending Approval</h2>
            <p style="color: #374151; line-height: 1.6;">
                A new deposit request requires your attention.
            </p>
            <div style="background-color: #fef3c7; padding: 20px; border-radius: 6px; margin: 20px 0;">
                <p style="color: #92400e; margin: 5px 0;">User: <strong style="color: #111827;">{user.get_full_name()} ({user.email})</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Deposit Amount: <strong style="color: #10b981;">{amount_display}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Cryptocurrency Received: <strong style="color: #111827;">{deposit.amount:.8f} {deposit.cryptocurrency}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Proof Type: <strong style="color: #111827;">{deposit.get_proof_type_display()}</strong></p>
                {"<p style='color: #92400e; margin: 5px 0;'>Transaction ID: <strong style='color: #111827;'>" + deposit.proof_content + "</strong></p>" if deposit.proof_type == 'transaction_id' and deposit.proof_content else ""}
                {"<p style='color: #92400e; margin: 5px 0;'>Note: <strong style='color: #111827;'>" + deposit.proof_content + "</strong></p>" if deposit.proof_type == 'note' and deposit.proof_content else ""}
                <p style="color: #92400e; margin: 5px 0;">Status: <strong style="color: #f59e0b;">Pending</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Date: <strong style="color: #111827;">{deposit.created_at.strftime('%B %d, %Y at %I:%M %p')}</strong></p>
            </div>
            {"<div style='margin: 20px 0; padding: 20px; background-color: #f9fafb; border-radius: 6px;'><p style='color: #6b7280; margin-bottom: 10px;'><strong>Payment Screenshot:</strong></p><img src='" + screenshot_url + "' style='max-width: 100%; height: auto; border-radius: 4px; border: 1px solid #e5e7eb;' alt='Deposit Proof' /></div>" if deposit.proof_image else ""}
            <div style="text-align: center; margin: 30px 0;">
                <a href="{admin_url}deposits/deposit/{deposit.pk}/change/" style="background-color: #f59e0b; color: #000; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">
                    Review Deposit
                </a>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [settings.ADMIN_EMAIL],
        html_message=html_message,
        fail_silently=True,
    )


def send_admin_withdrawal_notification(withdrawal):
    """Send email notification to admin when new withdrawal is created."""
    if not settings.ADMIN_EMAIL:
        print("[EMAIL] No ADMIN_EMAIL configured, skipping admin notification")
        return
    
    user = withdrawal.user
    subject = f'New Withdrawal Request - ${withdrawal.amount} from {user.get_full_name()}'
    admin_url = get_admin_dashboard_url()
    
    print(f"[EMAIL] Preparing admin withdrawal notification:")
    print(f"  From: {settings.DEFAULT_FROM_EMAIL}")
    print(f"  To: {settings.ADMIN_EMAIL}")
    print(f"  Subject: {subject}")
    
    html_message = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #ffffff; color: #1f2937; padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e5e7eb; padding: 30px; border-radius: 8px;">
            <h2 style="color: #f59e0b; margin-bottom: 20px;">⚠️ New Withdrawal Pending Approval</h2>
            <p style="color: #374151; line-height: 1.6;">
                A new withdrawal request requires your attention.
            </p>
            <div style="background-color: #fef3c7; padding: 20px; border-radius: 6px; margin: 20px 0;">
                <p style="color: #92400e; margin: 5px 0;">User: <strong style="color: #111827;">{user.get_full_name()} ({user.email})</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Amount: <strong style="color: #ef4444;">${withdrawal.amount}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Cryptocurrency: <strong style="color: #111827;">{withdrawal.cryptocurrency}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Wallet Address: <strong style="color: #111827;">{withdrawal.wallet_address}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">User Balance: <strong style="color: #10b981;">${user.balance}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Status: <strong style="color: #f59e0b;">Pending</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Date: <strong style="color: #111827;">{withdrawal.created_at.strftime('%B %d, %Y at %I:%M %p')}</strong></p>
            </div>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{admin_url}withdrawals/withdrawal/{withdrawal.pk}/change/" style="background-color: #f59e0b; color: #000; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">
                    Review Withdrawal
                </a>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [settings.ADMIN_EMAIL],
        html_message=html_message,
        fail_silently=True,
    )


def send_admin_support_notification(ticket):
    """Send email notification to admin when new support ticket is created."""
    if not settings.ADMIN_EMAIL:
        return
    
    user = ticket.user
    subject = f'New Support Ticket #{ticket.pk} - {ticket.subject}'
    admin_url = get_admin_dashboard_url()
    
    html_message = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #ffffff; color: #1f2937; padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e5e7eb; padding: 30px; border-radius: 8px;">
            <h2 style="color: #f59e0b; margin-bottom: 20px;">📩 New Support Ticket</h2>
            <p style="color: #374151; line-height: 1.6;">
                A new support ticket has been created and needs your response.
            </p>
            <div style="background-color: #fef3c7; padding: 20px; border-radius: 6px; margin: 20px 0;">
                <p style="color: #92400e; margin: 5px 0;">Ticket: <strong style="color: #111827;">#{ticket.pk}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">User: <strong style="color: #111827;">{user.get_full_name()} ({user.email})</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Subject: <strong style="color: #111827;">{ticket.subject}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Category: <strong style="color: #111827;">{ticket.get_category_display()}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Priority: <strong style="color: {'#ef4444' if ticket.priority == 'high' else '#f59e0b' if ticket.priority == 'medium' else '#10b981'};">{ticket.get_priority_display()}</strong></p>
                <p style="color: #92400e; margin: 5px 0;">Date: <strong style="color: #111827;">{ticket.created_at.strftime('%B %d, %Y at %I:%M %p')}</strong></p>
            </div>
            <div style="background-color: #f3f4f6; padding: 15px; border-radius: 6px; margin: 20px 0;">
                <p style="color: #6b7280; margin: 0; font-size: 14px;">Message:</p>
                <p style="color: #374151; margin: 10px 0; line-height: 1.6;">{ticket.message[:200]}{"..." if len(ticket.message) > 200 else ""}</p>
            </div>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{admin_url}support/supportticket/{ticket.pk}/change/" style="background-color: #f59e0b; color: #000; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">
                    Reply to Ticket
                </a>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [settings.ADMIN_EMAIL],
        html_message=html_message,
        fail_silently=True,
    )


def send_investment_notification(investment):
    """Send email notification when investment is created."""
    user = investment.user
    subject = f'Investment Confirmation - ${investment.amount:,.2f} - Tesla Capital'
    
    # Get proper base URL
    if settings.DEBUG:
        base_url = "http://127.0.0.1:8001"
    else:
        domain = settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS and settings.ALLOWED_HOSTS[0] != '*' else 'qfs-investment-platform.onrender.com'
        base_url = f"https://{domain}"
    
    html_message = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #ffffff; color: #1f2937; padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e5e7eb; padding: 30px; border-radius: 8px;">
            <h2 style="color: #111827; margin-bottom: 20px;">✓ Investment Confirmed</h2>
            <p style="color: #374151; line-height: 1.6;">Hi {user.first_name},</p>
            <p style="color: #374151; line-height: 1.6;">
                Your investment has been successfully created. You will earn returns based on your investment plan.
            </p>
            <div style="background-color: #f0fdf4; padding: 20px; border-radius: 6px; margin: 20px 0;">
                <p style="color: #166534; margin: 5px 0;">Investment Amount: <strong style="color: #10b981;">${investment.amount:,.2f}</strong></p>
                <p style="color: #166534; margin: 5px 0;">Plan: <strong style="color: #111827;">{investment.plan.name}</strong></p>
                <p style="color: #166534; margin: 5px 0;">Expected Return: <strong style="color: #10b981;">${investment.expected_return:,.2f}</strong></p>
                <p style="color: #166534; margin: 5px 0;">ROI: <strong style="color: #111827;">{investment.plan.roi_percentage}%</strong></p>
                <p style="color: #166534; margin: 5px 0;">Duration: <strong style="color: #111827;">{investment.plan.duration_days} days</strong></p>
                <p style="color: #166534; margin: 5px 0;">Start Date: <strong style="color: #111827;">{investment.start_date.strftime('%B %d, %Y')}</strong></p>
                <p style="color: #166534; margin: 5px 0;">End Date: <strong style="color: #111827;">{(investment.end_date).strftime('%B %d, %Y')}</strong></p>
            </div>
            <p style="color: #10b981; line-height: 1.6;">✓ Your investment is actively earning returns.</p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{base_url}/investments/" style="background-color: #2563eb; color: #fff; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">
                    View Investments
                </a>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_investment_completed_notification(investment):
    """Send email notification when investment completes and earnings are credited."""
    user = investment.user
    subject = f'Investment Completed - ${investment.earned:,.2f} Earnings - Tesla Capital'
    
    # Get proper base URL
    if settings.DEBUG:
        base_url = "http://127.0.0.1:8001"
    else:
        domain = settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS and settings.ALLOWED_HOSTS[0] != '*' else 'qfs-investment-platform.onrender.com'
        base_url = f"https://{domain}"
    
    html_message = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #ffffff; color: #1f2937; padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e5e7eb; padding: 30px; border-radius: 8px;">
            <h2 style="color: #10b981; margin-bottom: 20px;">🎉 Investment Completed & Earnings Credited</h2>
            <p style="color: #374151; line-height: 1.6;">Hi {user.first_name},</p>
            <p style="color: #374151; line-height: 1.6;">
                Your investment has completed and your earnings have been credited to your account!
            </p>
            <div style="background-color: #f0fdf4; padding: 20px; border-radius: 6px; margin: 20px 0;">
                <p style="color: #166534; margin: 5px 0;">Original Investment: <strong style="color: #111827;">${investment.amount:,.2f}</strong></p>
                <p style="color: #166534; margin: 5px 0;">Earnings (ROI): <strong style="color: #10b981;">${investment.earned:,.2f}</strong></p>
                <p style="color: #166534; margin: 5px 0;">Total Returned: <strong style="color: #10b981;">${(investment.amount + investment.earned):,.2f}</strong></p>
                <p style="color: #166534; margin: 5px 0;">Plan: <strong style="color: #111827;">{investment.plan.name}</strong></p>
                <p style="color: #166534; margin: 5px 0;">Completed Date: <strong style="color: #111827;">{investment.updated_at.strftime('%B %d, %Y')}</strong></p>
            </div>
            <p style="color: #10b981; line-height: 1.6;">✓ Your account balance has been updated with your original investment plus earnings.</p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{base_url}/dashboard/" style="background-color: #2563eb; color: #fff; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">
                    View Dashboard
                </a>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
        fail_silently=True,
    )





