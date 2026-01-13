# 🚀 Production Deployment Checklist

## ✅ Pre-Deployment - Code Quality

### Critical URL Fixes (COMPLETED ✓)
- [x] Fixed hardcoded localhost URLs in `apps/deposits/nowpayments_views.py`
- [x] Fixed hardcoded localhost URLs in `apps/users/views.py` (password reset)
- [x] Fixed hardcoded localhost URLs in `apps/users/emails.py` (8+ locations)
- [x] All URLs now use environment-aware domain detection

### Code Verification
- [ ] Run `python manage.py check --deploy` (checks deployment issues)
- [ ] Verify no hardcoded localhost URLs: `grep -r "127.0.0.1\|localhost" apps/`
- [ ] Check for debug print statements: `grep -r "print(" apps/`
- [ ] Review TODO/FIXME comments: `grep -r "TODO\|FIXME" apps/`

---

## 🔧 Environment Configuration

### Required Environment Variables on Render
```bash
# Django Settings
DEBUG=False
SECRET_KEY=<generate-new-secret-key>  # NEVER use development key!
ALLOWED_HOSTS=your-app-name.onrender.com
DATABASE_URL=<automatically-set-by-render>

# Email Configuration (SendGrid, Gmail, etc.)
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=<your-sendgrid-api-key>
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
ADMIN_EMAIL=admin@yourdomain.com

# NOWPayments API (PRODUCTION KEYS!)
NOWPAYMENTS_API_KEY=<production-api-key>  # NOT sandbox!
NOWPAYMENTS_IPN_SECRET=<production-ipn-secret>
NOWPAYMENTS_CALLBACK_URL=https://your-app-name.onrender.com/api/deposits/nowpayments/callback/

# Cloudinary (for media files)
CLOUDINARY_CLOUD_NAME=<your-cloud-name>
CLOUDINARY_API_KEY=<your-api-key>
CLOUDINARY_API_SECRET=<your-api-secret>
```

### Generate New SECRET_KEY
```python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 🗄️ Database Setup

### Render PostgreSQL
- [ ] Create PostgreSQL database on Render (14 or higher recommended)
- [ ] Note the `DATABASE_URL` from Render dashboard
- [ ] Add `DATABASE_URL` to environment variables

### Migrations
```bash
# After deployment, run these commands in Render shell:
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

---

## 💳 Payment System Configuration

### NOWPayments Setup (CRITICAL!)
1. **Switch to Production API:**
   - [ ] Login to NOWPayments dashboard (https://nowpayments.io/)
   - [ ] Go to Settings → API Keys
   - [ ] Copy **PRODUCTION** API key (NOT sandbox!)
   - [ ] Copy **IPN Secret** for webhook verification

2. **Configure Webhook URL:**
   - [ ] In NOWPayments dashboard, set IPN Callback URL to:
     ```
     https://your-app-name.onrender.com/api/deposits/nowpayments/callback/
     ```
   - [ ] Enable IPN notifications
   - [ ] Test webhook delivery after deployment

3. **Update Environment Variables:**
   - [ ] Set `NOWPAYMENTS_API_KEY` to production key
   - [ ] Set `NOWPAYMENTS_IPN_SECRET` to IPN secret
   - [ ] Set `DEBUG=False` (ensures production URLs are used)

### Manual Payment (CryptoWallet)
- [ ] Replace sample wallet addresses with REAL ones:
  ```bash
  python manage.py shell
  from apps.deposits.models import CryptoWallet
  # Update each wallet address with real ones
  ```

---

## 📧 Email Configuration

### Email Provider Setup
1. **Recommended: SendGrid (Free tier: 100 emails/day)**
   - [ ] Sign up at https://sendgrid.com/
   - [ ] Create API key
   - [ ] Verify sender email address
   - [ ] Add environment variables (see above)

2. **Alternative: Gmail SMTP**
   - [ ] Enable 2-factor authentication
   - [ ] Generate app-specific password
   - [ ] Use credentials in environment variables

### Test Emails After Deployment
```bash
python test_email.py  # Test email sending
```

---

## 🔒 Security Checklist

### Django Settings
- [ ] `DEBUG = False` in production
- [ ] `SECRET_KEY` is unique and never committed to Git
- [ ] `ALLOWED_HOSTS` contains your Render domain
- [ ] `CSRF_COOKIE_SECURE = True`
- [ ] `SESSION_COOKIE_SECURE = True`
- [ ] `SECURE_SSL_REDIRECT = True`
- [ ] `SECURE_HSTS_SECONDS = 31536000`

### API Keys
- [ ] All API keys are in environment variables (NOT in code)
- [ ] NOWPayments using production keys
- [ ] Email credentials secured
- [ ] Database credentials secured

---

## 📦 Static Files

### Whitenoise Configuration (Already Done)
- [x] Whitenoise installed in requirements.txt
- [x] Middleware configured in settings.py
- [x] `collectstatic` will run on deployment

### After Deployment
```bash
# Verify static files are serving correctly
curl https://your-app-name.onrender.com/static/css/style.css
```

---

## 🧪 Testing After Deployment

### Critical Features to Test

#### 1. User Authentication
- [ ] Register new account
- [ ] Verify email link works (check email inbox)
- [ ] Login with new account
- [ ] Test password reset flow (check email)

#### 2. Deposits
- [ ] Test manual deposit (upload proof)
- [ ] Test automatic deposit with NOWPayments
- [ ] Verify deposit appears in dashboard
- [ ] Check admin can approve deposits

#### 3. Withdrawals
- [ ] Request withdrawal
- [ ] Verify notification email received
- [ ] Check admin can process withdrawal

#### 4. Investments
- [ ] Create investment
- [ ] Verify investment notification email
- [ ] Check dashboard shows investment

#### 5. NOWPayments Integration (MOST CRITICAL!)
- [ ] Generate payment address
- [ ] Verify address is from NOWPayments (not manual wallet)
- [ ] Send small test payment (use sandbox first!)
- [ ] Check webhook callback is received
- [ ] Verify deposit auto-approved

### Webhook Testing
```bash
# Check Render logs for webhook callbacks
# Look for: "Received payment callback from NOWPayments"
```

---

## 🚨 Common Production Issues & Solutions

### Issue 1: Emails Not Sending
**Symptoms:** No emails received, no errors in logs
**Solutions:**
- Check `EMAIL_HOST_PASSWORD` is correct
- Verify sender email is verified with provider
- Check spam folder
- Review Render logs for email errors

### Issue 2: NOWPayments Webhook Not Working
**Symptoms:** Payments made but deposits not auto-approved
**Solutions:**
- Verify webhook URL in NOWPayments dashboard matches your domain
- Check `DEBUG=False` (production URLs only work when DEBUG is off)
- Review Render logs for incoming webhook requests
- Verify `NOWPAYMENTS_IPN_SECRET` matches dashboard

### Issue 3: Static Files Not Loading
**Symptoms:** CSS/JS not working, site looks broken
**Solutions:**
- Run `python manage.py collectstatic` in Render shell
- Check `STATIC_ROOT` and `STATIC_URL` in settings
- Verify Whitenoise middleware is enabled

### Issue 4: Database Connection Errors
**Symptoms:** 500 errors, "connection refused"
**Solutions:**
- Verify `DATABASE_URL` is set correctly
- Check PostgreSQL database is running on Render
- Review database connection settings in `settings_production.py`

### Issue 5: 404 on All Pages
**Symptoms:** Every page returns 404
**Solutions:**
- Check `ALLOWED_HOSTS` includes your Render domain
- Verify migrations ran: `python manage.py showmigrations`
- Check URL patterns in `config/urls.py`

---

## 📊 Monitoring After Deployment

### Check Logs Regularly
```bash
# In Render dashboard, monitor:
- Application logs
- Database logs
- Error rates
```

### Key Metrics to Watch
- [ ] User registration rate
- [ ] Deposit success rate (manual vs automatic)
- [ ] Email delivery rate
- [ ] Webhook callback success rate
- [ ] Error rates in logs

---

## 🔄 Post-Deployment Tasks

### Immediate (First Hour)
- [ ] Test all critical features (see testing section)
- [ ] Create admin account
- [ ] Upload real crypto wallet addresses
- [ ] Test NOWPayments with small amount
- [ ] Verify email notifications work

### Within 24 Hours
- [ ] Monitor Render logs for errors
- [ ] Check database for test data/cleanup
- [ ] Review security headers: https://securityheaders.com/
- [ ] Test on mobile devices
- [ ] Verify SSL certificate is working

### Within 1 Week
- [ ] Monitor user feedback
- [ ] Check payment success rates
- [ ] Review webhook delivery logs
- [ ] Optimize database queries if needed
- [ ] Set up uptime monitoring (e.g., UptimeRobot)

---

## 🆘 Emergency Rollback Plan

If deployment fails catastrophically:
1. **Disable site temporarily:**
   - Set `DEBUG=True` temporarily to see error details
   - Check Render logs for specific errors

2. **Database Backup:**
   - Render provides automatic backups
   - Can restore from snapshot in dashboard

3. **Revert Code:**
   - Push previous working commit to trigger redeploy
   - Or use Render's "Manual Deploy" with previous commit

---

## ✅ Final Checklist Before Going Live

- [ ] All environment variables set correctly
- [ ] `DEBUG=False`
- [ ] New `SECRET_KEY` generated
- [ ] NOWPayments using **production** API keys
- [ ] Real crypto wallet addresses uploaded
- [ ] Email provider configured and tested
- [ ] Database migrations completed
- [ ] Superuser account created
- [ ] All critical features tested
- [ ] Webhook URL configured in NOWPayments
- [ ] SSL certificate active (HTTPS working)
- [ ] No hardcoded localhost URLs in code
- [ ] Static files serving correctly
- [ ] Sample/test data removed from database

---

## 📝 Notes

### Why Your Previous Deployment Failed
The grep search found 20+ hardcoded `localhost` URLs that would cause:
1. **NOWPayments webhooks to fail** - External service can't reach localhost
2. **Email links to break** - Users click links pointing to localhost
3. **Password resets to fail** - Reset links point to localhost

These issues are now **FIXED**. All URLs use environment-aware domain detection.

### Testing Before Production
1. Test locally with `DEBUG=False` first
2. Use NOWPayments sandbox before production API
3. Test email sending with real provider (not console backend)
4. Verify all links in emails work with your domain

---

**Good luck with deployment! 🚀**
