# 🔧 FIXED - Database Setup Instructions

## The Issue
PostgreSQL had permission problems. I've fixed the setup script!

## ✅ Solution Applied

1. **Fixed setup script** to use `postgres` user for schema creation
2. **Added proper permissions** for `carwash_user`
3. **Removed automatic table creation** from Flask app

---

## 🚀 Run These Commands Now:

### Step 1: Recreate the Database (Fresh Start)

```bash
cd /home/pc/Documents/carwash
./setup_database.sh
```

When prompted "Do you want to recreate it?", type **`y`** and press Enter.

You should see:
```
✅ Database created
✅ Schema initialized successfully
✅ Permissions configured
🎉 Database setup complete!
```

### Step 2: Start the Backend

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

**✅ If you see this, it's working!** Keep this terminal open.

### Step 3: Start the Frontend (New Terminal)

Open a **new terminal** and run:

```bash
cd /home/pc/Documents/carwash
./run_frontend.sh
```

### Step 4: Open Browser

Go to: **http://localhost:8000**

---

## 🧪 Quick Test

1. Click **"+ NEW CAR ARRIVAL"**
2. Enter plate: **KCA123B**
3. Enter phone: **254708374149**
4. Select **"Body Wash"**
5. Click **"START WASH & CREATE JOB"**

You should see the job appear in the dashboard! ✨

---

## ❓ If You Still Get Errors

Run this command to manually fix permissions:

```bash
sudo -u postgres psql -d carwash_db -c "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO carwash_user; GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO carwash_user;"
```

Then try `./run_backend.sh` again.
