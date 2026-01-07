#!/bin/bash
# Debug script to check database contents

echo "🔍 Checking Car Wash Database Contents"
echo "======================================"
echo ""

echo "📊 CUSTOMERS:"
sudo -u postgres psql -d carwash_db -c "SELECT customer_id, phone_number, full_name, loyalty_points, created_at FROM customers ORDER BY created_at DESC LIMIT 10;"

echo ""
echo "🚗 VEHICLES:"
sudo -u postgres psql -d carwash_db -c "SELECT vehicle_id, plate_number, model, customer_id, created_at FROM vehicles ORDER BY created_at DESC LIMIT 10;"

echo ""
echo "📋 JOBS:"
sudo -u postgres psql -d carwash_db -c "SELECT job_id, vehicle_id, customer_id, status, final_amount_due, created_at FROM jobs ORDER BY created_at DESC LIMIT 10;"

echo ""
echo "💰 PAYMENTS:"
sudo -u postgres psql -d carwash_db -c "SELECT payment_id, job_id, amount_paid, payment_method, payment_status, created_at FROM payments ORDER BY created_at DESC LIMIT 10;"

echo ""
echo "📊 TABLE COUNTS:"
sudo -u postgres psql -d carwash_db -c "SELECT 'customers' as table_name, COUNT(*) as count FROM customers UNION ALL SELECT 'vehicles', COUNT(*) FROM vehicles UNION ALL SELECT 'jobs', COUNT(*) FROM jobs UNION ALL SELECT 'payments', COUNT(*) FROM payments;"
