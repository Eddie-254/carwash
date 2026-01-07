# Car Wash Management System

A comprehensive car wash management system for the Kenyan market with M-Pesa (Daraja API) integration, automated customer management, loyalty points, and real-time reporting.

## Features

✅ **Automated Customer Management & Loyalty Points**
- Automatic customer profile creation
- Service history tracking
- Points-based loyalty system

✅ **Staff-Driven Operations**
- Wet-finger optimized tablet interface
- Real-time job tracking
- Team wash support

✅ **M-Pesa Integration**
- STK Push for seamless payments
- Split payment support (Cash + M-Pesa)
- Automatic payment reconciliation

✅ **Real-Time Reporting**
- Daily/weekly/monthly revenue reports
- Payment method breakdown
- Staff performance tracking

## Technology Stack

- **Backend**: Python Flask + PostgreSQL
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Payment**: Safaricom Daraja API (M-Pesa)

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- M-Pesa Daraja API credentials (sandbox or production)
- Ngrok (for development callback URL)

## Installation

### 1. Clone and Setup

```bash
cd /home/pc/Documents/carwash
```

### 2. Database Setup

```bash
# Create PostgreSQL database
sudo -u postgres psql
CREATE DATABASE carwash_db;
CREATE USER carwash_user WITH PASSWORD 'carwash_pass';
GRANT ALL PRIVILEGES ON DATABASE carwash_db TO carwash_user;
\q

# Initialize schema
psql -U carwash_user -d carwash_db -f database/schema.sql
```

### 3. Backend Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your M-Pesa credentials
```

### 4. M-Pesa Configuration

1. Register at https://developer.safaricom.co.ke
2. Create a new app (sandbox or production)
3. Get your credentials:
   - Consumer Key
   - Consumer Secret
   - Passkey
   - Shortcode

4. Update `.env` file:
```bash
MPESA_CONSUMER_KEY=your_key_here
MPESA_CONSUMER_SECRET=your_secret_here
MPESA_PASSKEY=your_passkey_here
MPESA_SHORTCODE=your_shortcode
```

### 5. Setup Ngrok (Development Only)

M-Pesa requires a public HTTPS callback URL. For development:

```bash
# Install ngrok
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz
tar xvzf ngrok-v3-stable-linux-amd64.tgz
sudo mv ngrok /usr/local/bin/

# Start ngrok tunnel
ngrok http 5000
```

Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`) and update `.env`:
```bash
MPESA_CALLBACK_URL=https://abc123.ngrok.io/api/mpesa/callback
```

## Running the Application

### Start Backend

```bash
cd backend
source ../venv/bin/activate
python app.py
```

Backend will run on `http://localhost:5000`

### Start Frontend

```bash
cd frontend
python3 -m http.server 8000
```

Frontend will be available at `http://localhost:8000`

## Usage Guide

### Staff Workflow

1. **Car Arrival**
   - Click "NEW CAR ARRIVAL"
   - Enter registration number (auto-searches existing vehicles)
   - Enter customer phone (auto-searches existing customers)
   - Select services
   - Assign staff (optional)
   - Click "START WASH & CREATE JOB"

2. **During Wash**
   - Job appears in "In Progress" section
   - Click "START WASH" to begin timer
   - Click "MARK WASH DONE" when complete

3. **Payment**
   - Click "COLLECT PAYMENT"
   - Choose payment method:
     - **M-Pesa STK Push**: Sends prompt to customer's phone
     - **Cash/Manual**: For cash or manual M-Pesa code entry
   - System automatically awards loyalty points

### Reports

- Click 📊 icon in header
- View daily revenue, job count, payment breakdown

## API Endpoints

### Jobs
- `GET /api/jobs` - List jobs
- `POST /api/jobs` - Create job
- `PATCH /api/jobs/:id/status` - Update job status

### Payments
- `POST /api/mpesa/stk_push` - Trigger M-Pesa payment
- `POST /api/mpesa/callback` - M-Pesa callback (internal)
- `POST /api/jobs/:id/payment` - Record cash payment

### Customers & Vehicles
- `GET /api/customers/search?q=` - Search customers
- `POST /api/customers` - Create customer
- `GET /api/vehicles/search?plate=` - Search vehicle
- `POST /api/vehicles` - Create vehicle

### Reports
- `GET /api/reports/daily?date=YYYY-MM-DD` - Daily report

## Production Deployment

### 1. Database
- Use managed PostgreSQL (e.g., AWS RDS, DigitalOcean)
- Update `DATABASE_URL` in `.env`

### 2. Backend
- Deploy to cloud server (AWS EC2, DigitalOcean Droplet)
- Use Gunicorn + Nginx
- Setup SSL certificate (Let's Encrypt)

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 3. M-Pesa Production
- Switch to production credentials
- Update `MPESA_ENVIRONMENT=production` in `.env`
- Use your domain's HTTPS URL for callback

### 4. Frontend
- Serve via Nginx
- Update `API_BASE_URL` in `app.js` to your backend domain

## Troubleshooting

### M-Pesa STK Push Not Received

1. Check phone number format (254722123456)
2. Verify ngrok tunnel is running
3. Check callback URL in `.env` matches ngrok URL
4. View backend logs for errors

### Payment Callback Not Working

1. Ensure callback URL is HTTPS
2. Check Safaricom IP whitelist (production only)
3. Verify callback endpoint is accessible publicly

### Database Connection Error

1. Check PostgreSQL is running: `sudo systemctl status postgresql`
2. Verify credentials in `.env`
3. Ensure database exists: `psql -l`

## Security Notes

⚠️ **Important for Production:**

1. Change `SECRET_KEY` in `.env`
2. Use strong database passwords
3. Enable HTTPS (required for M-Pesa)
4. Implement authentication for staff dashboard
5. Regularly backup database
6. Monitor M-Pesa transaction logs

## Support

For M-Pesa integration issues:
- Daraja Portal: https://developer.safaricom.co.ke
- Support: apisupport@safaricom.co.ke

## License

MIT License - See LICENSE file for details
