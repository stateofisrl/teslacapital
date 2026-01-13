#!/bin/bash
# Automated Deployment Script for Hostinger VPS
# Usage: bash deploy_hostinger.sh

set -e  # Exit on error

echo "======================================"
echo "🚀 Hostinger VPS Deployment Script"
echo "======================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get your domain
echo -e "${YELLOW}Enter your domain (e.g., yourdomain.com):${NC}"
read DOMAIN

echo -e "${YELLOW}Enter your database password (for PostgreSQL):${NC}"
read -s DB_PASSWORD

# Update system
echo -e "\n${GREEN}[1/10] Updating system packages...${NC}"
sudo apt update && sudo apt upgrade -y

# Install required packages
echo -e "\n${GREEN}[2/10] Installing Python, PostgreSQL, Nginx, and dependencies...${NC}"
sudo apt install -y python3.11 python3.11-venv python3-pip postgresql postgresql-contrib nginx certbot python3-certbot-nginx git

# Setup PostgreSQL
echo -e "\n${GREEN}[3/10] Setting up PostgreSQL database...${NC}"
sudo -u postgres psql <<EOF
CREATE DATABASE qfs_db;
CREATE USER qfs_user WITH PASSWORD '$DB_PASSWORD';
ALTER ROLE qfs_user SET client_encoding TO 'utf8';
ALTER ROLE qfs_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE qfs_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE qfs_db TO qfs_user;
\q
EOF

# Create app directory
echo -e "\n${GREEN}[4/10] Setting up application directory...${NC}"
sudo mkdir -p /var/www/qfs
sudo chown -R $USER:$USER /var/www/qfs
cd /var/www/qfs

# Clone or copy your code (modify this based on your setup)
if [ ! -d "/var/www/qfs/qfs-main" ]; then
    echo "Copy your project files to /var/www/qfs/qfs-main"
    mkdir -p /var/www/qfs/qfs-main
fi

# Create virtual environment
echo -e "\n${GREEN}[5/10] Creating Python virtual environment...${NC}"
cd /var/www/qfs/qfs-main
python3.11 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo -e "\n${GREEN}[6/10] Installing Python packages...${NC}"
pip install --upgrade pip
pip install Django==4.2.7 djangorestframework==3.14.0 django-cors-headers==4.3.1 \
    django-filter==23.4 python-decouple==3.8 psycopg2-binary PyJWT==2.10.1 \
    django-extensions==3.2.3 gunicorn whitenoise==6.6.0 requests==2.31.0 \
    celery==5.3.4 redis==5.0.1 dj-database-url==2.1.0

# Generate SECRET_KEY
echo -e "\n${GREEN}[7/10] Generating secure credentials...${NC}"
SECRET_KEY=$(python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")

# Create .env file
cat > .env <<EOF
# Django Settings
DEBUG=False
SECRET_KEY=$SECRET_KEY
ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN
DATABASE_URL=postgresql://qfs_user:$DB_PASSWORD@localhost:5432/qfs_db

# Email Configuration (Update with your SMTP details)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@$DOMAIN
ADMIN_EMAIL=admin@$DOMAIN

# NOWPayments (Update with production keys)
NOWPAYMENTS_API_KEY=your-production-api-key
NOWPAYMENTS_IPN_SECRET=your-ipn-secret

# Cloudinary (Optional - for media files)
CLOUDINARY_CLOUD_NAME=
CLOUDINARY_API_KEY=
CLOUDINARY_API_SECRET=
EOF

echo -e "${YELLOW}⚠️  .env file created. Please edit /var/www/qfs/qfs-main/.env with your actual credentials!${NC}"

# Run Django setup
echo -e "\n${GREEN}[8/10] Running Django migrations and collecting static files...${NC}"
python manage.py migrate
python manage.py collectstatic --noinput

# Create superuser prompt
echo -e "\n${YELLOW}Create Django admin superuser:${NC}"
python manage.py createsuperuser

# Create Gunicorn systemd service
echo -e "\n${GREEN}[9/10] Setting up Gunicorn service...${NC}"
sudo tee /etc/systemd/system/gunicorn.service > /dev/null <<EOF
[Unit]
Description=Gunicorn daemon for QFS Django app
After=network.target

[Service]
User=$USER
Group=www-data
WorkingDirectory=/var/www/qfs/qfs-main
Environment="PATH=/var/www/qfs/qfs-main/venv/bin"
ExecStart=/var/www/qfs/qfs-main/venv/bin/gunicorn --workers 3 --bind unix:/var/www/qfs/qfs-main/gunicorn.sock config.wsgi:application

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl start gunicorn
sudo systemctl enable gunicorn

# Configure Nginx
echo -e "\n${GREEN}[10/10] Setting up Nginx...${NC}"
sudo tee /etc/nginx/sites-available/qfs > /dev/null <<EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /var/www/qfs/qfs-main/staticfiles/;
    }

    location /media/ {
        alias /var/www/qfs/qfs-main/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/qfs/qfs-main/gunicorn.sock;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header Host \$host;
        proxy_redirect off;
    }
}
EOF

# Enable Nginx site
sudo ln -sf /etc/nginx/sites-available/qfs /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL with Let's Encrypt
echo -e "\n${GREEN}Setting up SSL certificate...${NC}"
sudo certbot --nginx -d $DOMAIN -d www.$DOMAIN --non-interactive --agree-tos --email admin@$DOMAIN

echo -e "\n${GREEN}======================================"
echo "✅ Deployment Complete!"
echo "======================================${NC}"
echo -e "\n${YELLOW}Next Steps:${NC}"
echo "1. Edit /var/www/qfs/qfs-main/.env with your actual credentials"
echo "2. Update NOWPayments API keys (production, not sandbox)"
echo "3. Configure email SMTP settings"
echo "4. Replace sample crypto wallet addresses"
echo ""
echo -e "${GREEN}Your site is live at: https://$DOMAIN${NC}"
echo ""
echo -e "${YELLOW}Useful Commands:${NC}"
echo "- Restart Gunicorn: sudo systemctl restart gunicorn"
echo "- Check Gunicorn logs: sudo journalctl -u gunicorn"
echo "- Restart Nginx: sudo systemctl restart nginx"
echo "- View Nginx logs: sudo tail -f /var/log/nginx/error.log"
echo "- Run migrations: cd /var/www/qfs/qfs-main && source venv/bin/activate && python manage.py migrate"
echo ""
echo -e "${RED}IMPORTANT:${NC} Edit the .env file and restart Gunicorn!"
echo "sudo nano /var/www/qfs/qfs-main/.env"
echo "sudo systemctl restart gunicorn"
