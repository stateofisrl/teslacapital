# AUTOMATED HOSTINGER DEPLOYMENT - QUICK START

## 🚀 One-Command Deployment

I've created an automated setup script that does **everything** for you!

---

## Prerequisites

1. **Hostinger VPS** purchased
2. **Ubuntu 25.10** installed
3. **SSH credentials** from Hostinger

---

## Step 1: Get Your VPS IP

1. Login to Hostinger
2. Go to VPS → Your VPS
3. Copy the IP address (e.g., `123.45.67.89`)
4. Note your SSH password

---

## Step 2: Connect to VPS

### On Windows (using PowerShell):
```powershell
ssh root@YOUR-VPS-IP
# Enter password when prompted
```

### On Mac/Linux:
```bash
ssh root@YOUR-VPS-IP
# Enter password when prompted
```

---

## Step 3: Upload the Setup Script

### Option A: Direct Upload (Easiest)

Once connected to VPS:
```bash
# Download the setup script
curl -o setup.sh https://raw.githubusercontent.com/yourusername/qfs-main/main/hostinger_auto_setup.sh

# Make it executable
chmod +x setup.sh

# Run it!
./setup.sh
```

### Option B: Copy-Paste Method

1. **On your local computer**, open the file: `hostinger_auto_setup.sh`
2. **Copy all the content** (Ctrl+A, Ctrl+C)
3. **On your VPS**, run:
   ```bash
   nano setup.sh
   ```
4. **Paste the content** (Right-click or Ctrl+Shift+V)
5. **Save**: Ctrl+O, Enter, Ctrl+X
6. **Make executable**:
   ```bash
   chmod +x setup.sh
   ```
7. **Run it**:
   ```bash
   ./setup.sh
   ```

### Option C: Upload via SFTP (FileZilla)

1. Download FileZilla
2. Connect to your VPS:
   - Host: `sftp://YOUR-VPS-IP`
   - Username: `root`
   - Password: Your VPS password
3. Upload `hostinger_auto_setup.sh` to `/root/`
4. In SSH:
   ```bash
   chmod +x hostinger_auto_setup.sh
   ./hostinger_auto_setup.sh
   ```

---

## Step 4: Answer the Prompts

The script will ask you:

1. **GitHub repository?** 
   - Say `n` (we'll upload manually first time)
   
2. **Upload code prompt**
   - Use another terminal/FileZilla to upload your `qfs-main` folder to `/home/tesla/`
   - Press Enter when done

3. **Domain name?**
   - Enter: `yourdomain.com` (without http://)

4. **Admin email?**
   - Enter your email

5. **Admin username?**
   - Enter: `admin` (or your preferred username)

6. **Setup SSL now?**
   - Say `y` if domain DNS is already pointing to VPS
   - Say `n` if you'll setup DNS later

7. **SSL email?**
   - Enter your email for Let's Encrypt notifications

---

## Step 5: Upload Your Code

### Method 1: Using FileZilla (Recommended)

1. **Open FileZilla**
2. **Connect**:
   ```
   Host: sftp://YOUR-VPS-IP
   Username: tesla
   Password: (the one you set during script, or use root)
   Port: 22
   ```

3. **Navigate to**: `/home/tesla/`

4. **Upload**: Drag your `qfs-main` folder from Windows to VPS

### Method 2: Using SCP from Windows

```powershell
# From your Downloads folder
cd C:\Users\joseph\Downloads\qfs-main

# Upload to VPS
scp -r qfs-main tesla@YOUR-VPS-IP:/home/tesla/
```

---

## Step 6: Point Your Domain

**In Hostinger's Domain Panel:**

1. Go to: **Domains → DNS/Nameservers**
2. Add these records:

```
Type: A
Name: @
Points to: YOUR-VPS-IP
TTL: 3600

Type: A  
Name: www
Points to: YOUR-VPS-IP
TTL: 3600
```

3. **Wait 5-30 minutes** for DNS to propagate

---

## Step 7: Setup SSL (if skipped earlier)

Once DNS is pointing to your VPS:

```bash
ssh root@YOUR-VPS-IP
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

---

## ✅ That's It!

Your site should now be live at:
- **https://yourdomain.com**
- **https://yourdomain.com/admin/** (to login as admin)

---

## What the Script Does Automatically

✅ Updates Ubuntu  
✅ Installs Python 3.11, PostgreSQL, Nginx  
✅ Creates database with random secure password  
✅ Creates application user  
✅ Sets up virtual environment  
✅ Installs all Python dependencies  
✅ Creates `.env` with secure settings  
✅ Runs database migrations  
✅ Collects static files  
✅ Creates admin user  
✅ Configures Gunicorn service  
✅ Configures Nginx  
✅ Sets up firewall  
✅ Installs SSL certificate (optional)  
✅ Sets proper permissions  

**Total setup time: 10-15 minutes!**

---

## After Deployment

### 1. Change Admin Password
```
https://yourdomain.com/admin/
Login with: admin / ChangeMe123!
Go to: Users → Your user → Change password
```

### 2. Configure Email (Optional)

Edit `/home/tesla/qfs-main/qfs-main/.env`:
```bash
nano /home/tesla/qfs-main/qfs-main/.env
```

Update these lines:
```
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

Restart:
```bash
sudo systemctl restart gunicorn
```

### 3. Test Your Site

Visit these URLs:
- `https://yourdomain.com/` - Homepage
- `https://yourdomain.com/login/` - Login page
- `https://yourdomain.com/admin/` - Admin panel
- `https://yourdomain.com/api/` - API root

---

## Useful Commands

### View Application Logs
```bash
sudo journalctl -u gunicorn -n 50 --follow
```

### Restart Application
```bash
sudo systemctl restart gunicorn
```

### View Nginx Logs
```bash
sudo tail -f /var/log/nginx/error.log
```

### Update Application
```bash
cd /home/tesla/qfs-main/qfs-main
source venv/bin/activate
git pull  # if using git
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
```

---

## Troubleshooting

### Site not loading?
```bash
# Check Gunicorn status
sudo systemctl status gunicorn

# Check Nginx status
sudo systemctl status nginx

# Restart both
sudo systemctl restart gunicorn nginx
```

### SSL not working?
```bash
# Make sure DNS is pointing to VPS
ping yourdomain.com

# Try again
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### Database connection error?
```bash
# Check .env file
cat /home/tesla/qfs-main/qfs-main/.env

# Check PostgreSQL
sudo systemctl status postgresql
```

---

## Need Help?

If you get stuck:

1. **Copy the error message**
2. **Check logs**:
   ```bash
   sudo journalctl -u gunicorn -n 50
   ```
3. **Share the error** and I'll help you fix it!

---

## Summary

**You just need to:**
1. ✅ SSH into VPS
2. ✅ Run the setup script
3. ✅ Answer a few questions
4. ✅ Upload your code
5. ✅ Point your domain DNS

**Everything else is automated!** 🚀
