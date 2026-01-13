# Deploying Tesla Capital to Hostinger

## Important: Choose the Right Hosting Plan

**⚠️ Django apps CANNOT run on Hostinger's shared hosting plans.**

You need one of these:
- **VPS Hosting** (Recommended) - $4.99/month+
- **Cloud Hosting** - $9.99/month+
- **Hostinger Python Hosting** (if available in your region)

---

## Option 1: VPS Hosting (Recommended)

### Step 1: Purchase & Setup VPS
1. Go to Hostinger → VPS Hosting
2. Choose a plan (KVM 1 or higher recommended)
3. Select Ubuntu 25.10 as operating system
4. Complete purchase and get SSH credentials

### Step 2: Connect to Your VPS
```bash
ssh root@your-vps-ip
```

### Step 3: Initial Server Setup
```bash
# Update system
apt update && apt upgrade -y

# Install Python 3.11+ and required packages
apt install python3.11 python3.11-venv python3-pip postgresql postgresql-contrib nginx git supervisor -y

# Create a new user (don't use root)
adduser tesla
usermod -aG sudo tesla
su - tesla
```

### Step 4: Setup PostgreSQL Database
```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE tesla_capital;
CREATE USER tesla_user WITH PASSWORD 'your-strong-password';
ALTER ROLE tesla_user SET client_encoding TO 'utf8';
ALTER ROLE tesla_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE tesla_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE tesla_capital TO tesla_user;
\q
```

### Step 5: Deploy Your Application
```bash
# Navigate to home directory
cd /home/tesla

# Clone your repository (or upload via SFTP)
git clone https://github.com/yourusername/qfs-main.git
cd qfs-main/qfs-main

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

### Step 6: Configure Environment Variables
```bash
# Create .env file
nano .env
```

Add this content:
```bash
SECRET_KEY=your-secret-key-here-change-this
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com,your-vps-ip
CSRF_TRUSTED_ORIGINS=https://your-domain.com,https://www.your-domain.com

# Database
DB_NAME=tesla_capital
DB_USER=tesla_user
DB_PASSWORD=your-strong-password
DB_HOST=localhost
DB_PORT=5432

# Email (Gmail example)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@teslacapital.com

# Environment
ENVIRONMENT=production
DJANGO_SETTINGS_MODULE=config.settings_production
```

Save (Ctrl+O, Enter, Ctrl+X)

### Step 7: Setup Django
```bash
# Make sure you're in virtual environment
source venv/bin/activate

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput

# Test if it works
python manage.py runserver 0.0.0.0:8000
# Visit http://your-vps-ip:8000 to verify
# Press Ctrl+C to stop
```

### Step 8: Configure Gunicorn
```bash
# Create Gunicorn systemd service
sudo nano /etc/systemd/system/gunicorn.service
```

Add this content:
```ini
[Unit]
Description=gunicorn daemon for Tesla Capital
After=network.target

[Service]
User=tesla
Group=www-data
WorkingDirectory=/home/tesla/qfs-main/qfs-main
Environment="PATH=/home/tesla/qfs-main/qfs-main/venv/bin"
EnvironmentFile=/home/tesla/qfs-main/qfs-main/.env
ExecStart=/home/tesla/qfs-main/qfs-main/venv/bin/gunicorn \
          --workers 3 \
          --bind unix:/home/tesla/qfs-main/qfs-main/gunicorn.sock \
          config.wsgi:application

[Install]
WantedBy=multi-user.target
```

Save and enable:
```bash
sudo systemctl start gunicorn
sudo systemctl enable gunicorn
sudo systemctl status gunicorn
```

### Step 9: Configure Nginx
```bash
# Create Nginx config
sudo nano /etc/nginx/sites-available/tesla_capital
```

Add this content:
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /home/tesla/qfs-main/qfs-main/staticfiles/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/tesla/qfs-main/qfs-main/gunicorn.sock;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/tesla_capital /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 10: Configure Firewall
```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw enable
```

### Step 11: Setup SSL with Let's Encrypt (FREE HTTPS)
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Follow the prompts
# Choose option 2 to redirect HTTP to HTTPS
```

### Step 12: Point Your Domain
In Hostinger's domain panel:
1. Go to DNS settings
2. Add/Update these records:
   ```
   Type: A
   Name: @
   Value: your-vps-ip
   
   Type: A
   Name: www
   Value: your-vps-ip
   ```

---

## Option 2: Using Hostinger hPanel (Python App)

Some Hostinger plans support Python apps directly:

### Step 1: Access hPanel
1. Login to Hostinger
2. Go to Advanced → Python App

### Step 2: Create Python Application
1. Click "Create Application"
2. Select Python 3.11+
3. Set application root: `/public_html/tesla`
4. Set application URL: `https://your-domain.com`

### Step 3: Upload Files via FTP
1. Use FileZilla or Hostinger File Manager
2. Upload your project to the application root
3. Upload structure:
   ```
   /public_html/tesla/
   ├── config/
   ├── apps/
   ├── templates/
   ├── static/
   ├── manage.py
   ├── requirements.txt
   └── .env
   ```

### Step 4: Install Dependencies
In hPanel Python App section:
```bash
pip install -r requirements.txt
```

### Step 5: Configure Application
Set these in hPanel:
- **Application startup file:** `config/wsgi.py`
- **Application entry point:** `application`

### Step 6: Set Environment Variables
In hPanel environment variables:
```
DJANGO_SETTINGS_MODULE=config.settings_production
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com
```

### Step 7: Setup Database
Create MySQL/PostgreSQL database in hPanel and configure in .env

---

## Option 3: Deploy via Git (If VPS supports it)

### Create deployment script on VPS:
```bash
nano deploy.sh
```

Add:
```bash
#!/bin/bash
cd /home/tesla/qfs-main/qfs-main
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
sudo systemctl restart nginx
echo "Deployment complete!"
```

Make executable:
```bash
chmod +x deploy.sh
```

To deploy updates:
```bash
./deploy.sh
```

---

## Comparison: Hostinger vs Render

| Feature | Hostinger VPS | Render |
|---------|--------------|--------|
| **Price** | $4.99/mo | $7/mo (starter) |
| **Setup** | Manual (30-60 min) | Auto (5 min) |
| **Control** | Full control | Managed |
| **SSL** | Free (Let's Encrypt) | Free (automatic) |
| **Database** | Manual setup | One-click PostgreSQL |
| **Best For** | Custom configs | Quick deployment |

---

## Which Should You Choose?

### Choose Hostinger VPS if:
- ✅ You want more control
- ✅ You're comfortable with Linux/terminal
- ✅ You want to save money long-term
- ✅ You need custom configurations

### Choose Render if:
- ✅ You want fastest deployment
- ✅ You don't want to manage servers
- ✅ You want automatic deployments from Git
- ✅ You prefer managed services

---

## After Deployment Checklist

Regardless of method, verify:

1. **Site loads:** `https://your-domain.com`
2. **Admin works:** `https://your-domain.com/admin/`
3. **Static files load** (CSS, images)
4. **Database connected** (try logging in)
5. **SSL enabled** (padlock in browser)
6. **PWA installable** (check on mobile)

---

## Common Hostinger Issues & Solutions

### Issue 1: "502 Bad Gateway"
```bash
# Check if Gunicorn is running
sudo systemctl status gunicorn
sudo systemctl restart gunicorn

# Check Gunicorn logs
sudo journalctl -u gunicorn
```

### Issue 2: Static files not loading
```bash
# Ensure permissions are correct
sudo chown -R tesla:www-data /home/tesla/qfs-main
sudo chmod -R 755 /home/tesla/qfs-main
python manage.py collectstatic --noinput
```

### Issue 3: Database connection error
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify credentials in .env match database
```

### Issue 4: Can't access via domain
- Wait 24-48 hours for DNS propagation
- Check DNS settings in Hostinger panel
- Clear browser cache

---

## Maintenance Commands

### View logs:
```bash
# Gunicorn logs
sudo journalctl -u gunicorn -n 50

# Nginx logs
sudo tail -f /var/log/nginx/error.log
```

### Restart services:
```bash
sudo systemctl restart gunicorn
sudo systemctl restart nginx
```

### Update application:
```bash
cd /home/tesla/qfs-main/qfs-main
source venv/bin/activate
git pull
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
```

---

## Cost Breakdown

**Hostinger VPS:**
- VPS hosting: $4.99/mo
- Domain (optional): $9.99/year
- **Total:** ~$5-6/mo

**Render:**
- Web service: $7/mo
- PostgreSQL: $7/mo
- **Total:** $14/mo

**Savings with Hostinger: ~$8-9/mo** 💰

---

## Need Help?

If you choose Hostinger VPS and need assistance:
1. Share your VPS IP
2. Confirm Ubuntu version
3. Tell me where you're stuck

I can provide specific commands for your setup! 🚀
