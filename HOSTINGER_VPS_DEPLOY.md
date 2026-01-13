# 🚀 Hostinger VPS Deployment Guide (Automated)

## 📋 What You'll Need

1. **Hostinger VPS** - Ubuntu 20.04 or 22.04 (recommended)
2. **Domain name** - Pointed to your VPS IP address
3. **SSH access** - To your VPS
4. **10-15 minutes** - For automated setup

---

## ⚡ Quick Deployment (3 Easy Steps)

### Step 1: Connect to Your VPS

```bash
ssh root@your-vps-ip
# Or use the credentials from Hostinger panel
```

### Step 2: Upload Your Code

**Option A: Using SCP from Windows**
```powershell
# On your Windows machine, run this in PowerShell:
scp -r C:\Users\joseph\Downloads\qfs-main\qfs-main root@your-vps-ip:/var/www/
```

**Option B: Upload via FTP**
1. Use FileZilla or WinSCP
2. Upload the `qfs-main` folder to `/var/www/qfs-main`

### Step 3: Run the Automated Deployment Script

```bash
cd /var/www/qfs-main
chmod +x deploy_hostinger.sh
bash deploy_hostinger.sh
```

**That's it!** The script will:
- ✅ Install Python, PostgreSQL, Nginx
- ✅ Create database and user
- ✅ Setup virtual environment
- ✅ Install all dependencies
- ✅ Run migrations
- ✅ Collect static files
- ✅ Configure Gunicorn service
- ✅ Setup Nginx with SSL certificate
- ✅ Start your application

---

## 🔧 After Deployment - Configure Credentials

### 1. Edit Environment Variables

```bash
nano /var/www/qfs/qfs-main/.env
```

**Update these values:**

```bash
# Email (Use Gmail, SendGrid, or any SMTP)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
ADMIN_EMAIL=admin@yourdomain.com

# NOWPayments (PRODUCTION KEYS!)
NOWPAYMENTS_API_KEY=your-production-api-key-here
NOWPAYMENTS_IPN_SECRET=your-ipn-secret-here
```

Save: `Ctrl+X`, then `Y`, then `Enter`

### 2. Restart Gunicorn

```bash
sudo systemctl restart gunicorn
```

### 3. Configure NOWPayments Webhook

1. Login to https://nowpayments.io/
2. Go to Settings → IPN Settings
3. Set callback URL: `https://yourdomain.com/api/deposits/nowpayments/callback/`
4. Enable IPN notifications

---

## 🎯 One-Command Update Script

Create an update script for easy code updates:

```bash
nano /var/www/qfs/qfs-main/update.sh
```

Paste this:

```bash
#!/bin/bash
cd /var/www/qfs/qfs-main
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
echo "✅ Update complete!"
```

Make executable and use:

```bash
chmod +x /var/www/qfs/qfs-main/update.sh
bash /var/www/qfs/qfs-main/update.sh
```

---

## 📱 Gmail SMTP Setup (For Email Notifications)

### Quick Setup:

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Name it "QFS Django App"
   - Copy the 16-character password

3. **Update .env:**
```bash
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=xxxx-xxxx-xxxx-xxxx  # The 16-char app password
```

4. **Restart:**
```bash
sudo systemctl restart gunicorn
```

---

## 🔍 Troubleshooting

### Check if Services are Running

```bash
# Check Gunicorn
sudo systemctl status gunicorn

# Check Nginx
sudo systemctl status nginx

# Check PostgreSQL
sudo systemctl status postgresql
```

### View Logs

```bash
# Gunicorn logs
sudo journalctl -u gunicorn -f

# Nginx error logs
sudo tail -f /var/log/nginx/error.log
```

### Common Issues

**Issue: Site shows 502 Bad Gateway**
```bash
sudo systemctl restart gunicorn
sudo journalctl -u gunicorn
```

**Issue: Static files not loading**
```bash
cd /var/www/qfs/qfs-main
source venv/bin/activate
python manage.py collectstatic --noinput
sudo systemctl restart nginx
```

---

## 🛠️ Useful Commands

```bash
# Restart your app
sudo systemctl restart gunicorn

# View app logs
sudo journalctl -u gunicorn -f

# Run migrations
cd /var/www/qfs/qfs-main
source venv/bin/activate
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

---

## 📝 Summary

1. **One script does everything** - `deploy_hostinger.sh`
2. **Edit .env after deployment** - Add real credentials
3. **Configure NOWPayments webhook** - Use production URL
4. **Test all features** - Registration, deposits, emails

**Total deployment time: 10-15 minutes** ⚡

Your site: **https://yourdomain.com**  
Admin: **https://yourdomain.com/admin**

Good luck! 🚀
