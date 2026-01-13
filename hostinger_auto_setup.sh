#!/bin/bash

# ============================================
# TESLA CAPITAL - AUTOMATED HOSTINGER VPS SETUP
# ============================================
# This script automates the entire deployment process
# Run this on your Hostinger VPS after first SSH login
# ============================================

set -e  # Exit on any error

echo "============================================"
echo "  Tesla Capital - Automated Setup"
echo "============================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}➜ $1${NC}"
}

# ============================================
# STEP 1: System Update & Package Installation
# ============================================
print_info "Step 1/10: Updating system packages..."
sudo apt update && sudo apt upgrade -y
print_success "System updated"

print_info "Installing required packages..."
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    postgresql \
    postgresql-contrib \
    nginx \
    git \
    certbot \
    python3-certbot-nginx \
    ufw \
    supervisor
print_success "All packages installed"

# ============================================
# STEP 2: Create Application User
# ============================================
print_info "Step 2/10: Creating application user..."
if id "tesla" &>/dev/null; then
    print_info "User 'tesla' already exists, skipping..."
else
    sudo adduser --disabled-password --gecos "" tesla
    sudo usermod -aG sudo tesla
    print_success "User 'tesla' created"
fi

# ============================================
# STEP 3: Setup PostgreSQL Database
# ============================================
print_info "Step 3/10: Setting up PostgreSQL database..."

# Generate random password
DB_PASSWORD=$(openssl rand -base64 32)

sudo -u postgres psql << EOF
DROP DATABASE IF EXISTS tesla_capital;
DROP USER IF EXISTS tesla_user;
CREATE DATABASE tesla_capital;
CREATE USER tesla_user WITH PASSWORD '$DB_PASSWORD';
ALTER ROLE tesla_user SET client_encoding TO 'utf8';
ALTER ROLE tesla_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE tesla_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE tesla_capital TO tesla_user;
EOF

print_success "Database created with user 'tesla_user'"
echo "$DB_PASSWORD" > /tmp/db_password.txt
print_info "Database password saved to /tmp/db_password.txt"

# ============================================
# STEP 4: Clone/Upload Application
# ============================================
print_info "Step 4/10: Setting up application directory..."

# Ask for GitHub repo or skip
echo ""
read -p "Do you have the code on GitHub? (y/n): " has_github

if [ "$has_github" = "y" ]; then
    read -p "Enter GitHub repository URL: " github_url
    sudo -u tesla bash << EOF
    cd /home/tesla
    if [ -d "qfs-main" ]; then
        echo "Directory exists, pulling latest..."
        cd qfs-main
        git pull
    else
        git clone $github_url qfs-main
    fi
EOF
    print_success "Code cloned from GitHub"
else
    print_info "Creating directory for manual upload..."
    sudo -u tesla mkdir -p /home/tesla/qfs-main/qfs-main
    print_info "Upload your code to: /home/tesla/qfs-main/qfs-main"
    print_info "Use SFTP or SCP to upload files"
    read -p "Press Enter after you've uploaded the code..."
fi

# ============================================
# STEP 5: Setup Virtual Environment
# ============================================
print_info "Step 5/10: Creating Python virtual environment..."

sudo -u tesla bash << 'EOF'
cd /home/tesla/qfs-main/qfs-main
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
EOF

print_success "Virtual environment created and dependencies installed"

# ============================================
# STEP 6: Create Environment File
# ============================================
print_info "Step 6/10: Creating environment configuration..."

# Get domain name
echo ""
read -p "Enter your domain name (e.g., teslacapital.com): " domain_name

# Generate secret key
SECRET_KEY=$(python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')

# Create .env file
sudo -u tesla bash << EOF
cat > /home/tesla/qfs-main/qfs-main/.env << 'ENVFILE'
SECRET_KEY=$SECRET_KEY
DEBUG=False
ALLOWED_HOSTS=$domain_name,www.$domain_name
CSRF_TRUSTED_ORIGINS=https://$domain_name,https://www.$domain_name

# Database
DB_NAME=tesla_capital
DB_USER=tesla_user
DB_PASSWORD=$DB_PASSWORD
DB_HOST=localhost
DB_PORT=5432

# Email (configure later)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=noreply@$domain_name

# Environment
ENVIRONMENT=production
DJANGO_SETTINGS_MODULE=config.settings_production
ENVFILE
EOF

print_success "Environment file created"

# ============================================
# STEP 7: Run Django Setup
# ============================================
print_info "Step 7/10: Setting up Django application..."

sudo -u tesla bash << 'EOF'
cd /home/tesla/qfs-main/qfs-main
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
EOF

print_success "Django setup complete"

# Create superuser
print_info "Creating Django superuser..."
echo ""
read -p "Enter admin email: " admin_email
read -p "Enter admin username: " admin_username

sudo -u tesla bash << EOF
cd /home/tesla/qfs-main/qfs-main
source venv/bin/activate
python manage.py shell << PYTHON
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='$admin_username').exists():
    User.objects.create_superuser('$admin_username', '$admin_email', 'ChangeMe123!')
    print('Superuser created')
else:
    print('Superuser already exists')
PYTHON
EOF

print_success "Admin user created (password: ChangeMe123! - change this after login!)"

# ============================================
# STEP 8: Configure Gunicorn
# ============================================
print_info "Step 8/10: Configuring Gunicorn service..."

sudo cat > /etc/systemd/system/gunicorn.service << EOF
[Unit]
Description=gunicorn daemon for Tesla Capital
After=network.target

[Service]
User=tesla
Group=www-data
WorkingDirectory=/home/tesla/qfs-main/qfs-main
Environment="PATH=/home/tesla/qfs-main/qfs-main/venv/bin"
EnvironmentFile=/home/tesla/qfs-main/qfs-main/.env
ExecStart=/home/tesla/qfs-main/qfs-main/venv/bin/gunicorn \\
          --workers 3 \\
          --bind unix:/home/tesla/qfs-main/qfs-main/gunicorn.sock \\
          config.wsgi:application

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl start gunicorn
sudo systemctl enable gunicorn

print_success "Gunicorn configured and started"

# ============================================
# STEP 9: Configure Nginx
# ============================================
print_info "Step 9/10: Configuring Nginx..."

sudo cat > /etc/nginx/sites-available/tesla_capital << EOF
server {
    listen 80;
    server_name $domain_name www.$domain_name;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /home/tesla/qfs-main/qfs-main/staticfiles/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/tesla/qfs-main/qfs-main/gunicorn.sock;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/tesla_capital /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx

print_success "Nginx configured and started"

# ============================================
# STEP 10: Configure Firewall & SSL
# ============================================
print_info "Step 10/10: Configuring firewall and SSL..."

sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw --force enable

print_success "Firewall configured"

# Setup SSL
echo ""
read -p "Do you want to setup SSL certificate now? (y/n): " setup_ssl

if [ "$setup_ssl" = "y" ]; then
    read -p "Enter email for SSL certificate: " ssl_email
    sudo certbot --nginx -d $domain_name -d www.$domain_name --email $ssl_email --agree-tos --non-interactive --redirect
    print_success "SSL certificate installed"
else
    print_info "You can setup SSL later by running: sudo certbot --nginx -d $domain_name"
fi

# ============================================
# FINAL SETUP
# ============================================
print_info "Setting proper permissions..."
sudo chown -R tesla:www-data /home/tesla/qfs-main
sudo chmod -R 755 /home/tesla/qfs-main

# ============================================
# SUMMARY
# ============================================
echo ""
echo "============================================"
echo "  🎉 DEPLOYMENT COMPLETE!"
echo "============================================"
echo ""
print_success "Your application is now running!"
echo ""
echo "Access your site at:"
echo "  → http://$domain_name (or https:// if SSL is setup)"
echo ""
echo "Admin panel:"
echo "  → http://$domain_name/admin/"
echo "  → Username: $admin_username"
echo "  → Password: ChangeMe123! (CHANGE THIS!)"
echo ""
echo "Database credentials:"
echo "  → Database: tesla_capital"
echo "  → User: tesla_user"
echo "  → Password: (saved in /tmp/db_password.txt)"
echo ""
echo "Useful commands:"
echo "  → View logs: sudo journalctl -u gunicorn -n 50"
echo "  → Restart app: sudo systemctl restart gunicorn"
echo "  → View Nginx logs: sudo tail -f /var/log/nginx/error.log"
echo ""
echo "Next steps:"
echo "  1. Change admin password at /admin/"
echo "  2. Configure email settings in .env"
echo "  3. Point your domain DNS to this server's IP"
echo ""
echo "============================================"
