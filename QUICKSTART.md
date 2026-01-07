# 🚀 Quick Start Guide

## Step-by-Step Instructions to Run the System

### Step 1: Setup Database (One-time only)

```bash
cd /home/pc/Documents/carwash
./setup_database.sh
```

This will:
- Create PostgreSQL database `carwash_db`
- Create user `carwash_user`
- Initialize all tables with sample data

### Step 2: Start the Backend

Open a terminal and run:

```bash
cd /home/pc/Documents/carwash
./run_backend.sh
```

You should see:
```
🚀 Starting Car Wash Backend Server...
Starting Flask server on http://localhost:5000
 * Running on http://0.0.0.0:5000
```

**Keep this terminal open!**

### Step 3: Start the Frontend

Open a **NEW terminal** and run:

```bash
cd /home/pc/Documents/carwash
./run_frontend.sh
```

You should see:
```
🎨 Starting Car Wash Frontend...
Dashboard will be available at: http://localhost:8000
Serving HTTP on 0.0.0.0 port 8000
```

### Step 4: Open the Dashboard

Open your browser and go to:
```
http://localhost:8000
```

You should see the CarWash Pro dashboard!

---

## Testing Without M-Pesa (Local Mode)

The system will work for everything EXCEPT actual M-Pesa payments. You can:

✅ Create new jobs (check-in cars)  
✅ Start and complete washes  
✅ Record CASH payments  
✅ View reports  
✅ Track loyalty points  

❌ M-Pesa STK Push (requires credentials)

---

## To Enable M-Pesa Payments

### 1. Get Sandbox Credentials

1. Go to https://developer.safaricom.co.ke
2. Sign up for a developer account
3. Create a new app
4. Get your credentials:
   - Consumer Key
   - Consumer Secret
   - Passkey

### 2. Update .env File

Edit `/home/pc/Documents/carwash/.env`:

```bash
MPESA_CONSUMER_KEY=your_actual_key_here
MPESA_CONSUMER_SECRET=your_actual_secret_here
MPESA_PASSKEY=your_actual_passkey_here
```

### 3. Setup Ngrok (for callback URL)

```bash
# Install ngrok
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz
tar xvzf ngrok-v3-stable-linux-amd64.tgz
sudo mv ngrok /usr/local/bin/

# Start ngrok in a new terminal
ngrok http 5000
```

Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`) and update `.env`:

```bash
MPESA_CALLBACK_URL=https://abc123.ngrok.io/api/mpesa/callback
```

### 4. Restart Backend

Stop the backend (Ctrl+C) and run `./run_backend.sh` again.

---

## Quick Test Flow

1. **Create a Job**:
   - Click "NEW CAR ARRIVAL"
   - Enter plate: `KCA123B`
   - Enter phone: `254708374149` (test customer)
   - Select "Body Wash"
   - Click "START WASH & CREATE JOB"

2. **Process the Wash**:
   - Click "START WASH" on the job card
   - Wait a moment
   - Click "MARK WASH DONE"

3. **Collect Payment**:
   - Click "COLLECT PAYMENT"
   - Choose "CASH / MANUAL CODE"
   - Enter amount: `200`
   - Click "RECORD PAYMENT"

4. **View Reports**:
   - Click 📊 icon in header
   - See today's revenue!

---

## Troubleshooting

### "Connection refused" error
- Make sure PostgreSQL is running: `sudo systemctl status postgresql`
- If not running: `sudo systemctl start postgresql`

### Backend won't start
- Check if port 5000 is in use: `lsof -i :5000`
- Kill the process: `kill -9 <PID>`

### Frontend won't start
- Check if port 8000 is in use: `lsof -i :8000`
- Use a different port: `python3 -m http.server 8080`

### Database connection error
- Verify credentials in `.env` match the database setup
- Test connection: `psql -U carwash_user -d carwash_db`

---

## Stopping the System

1. Stop frontend: Press `Ctrl+C` in frontend terminal
2. Stop backend: Press `Ctrl+C` in backend terminal
3. Stop ngrok (if running): Press `Ctrl+C` in ngrok terminal

---

## File Structure

```
/home/pc/Documents/carwash/
├── setup_database.sh    ← Run this first
├── run_backend.sh       ← Start backend
├── run_frontend.sh      ← Start frontend
├── .env                 ← Your configuration
├── backend/
│   ├── app.py          ← Main server
│   ├── models.py       ← Database models
│   └── config.py       ← Settings
├── frontend/
│   ├── index.html      ← Dashboard UI
│   ├── styles.css      ← Styling
│   └── app.js          ← Frontend logic
└── database/
    └── schema.sql      ← Database structure
```
