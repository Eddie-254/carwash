-- Car Wash Management System Database Schema
-- PostgreSQL 12+

-- Drop existing tables if recreating
DROP TABLE IF EXISTS loyalty_logs CASCADE;
DROP TABLE IF EXISTS job_assignments CASCADE;
DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS job_items CASCADE;
DROP TABLE IF EXISTS jobs CASCADE;
DROP TABLE IF EXISTS staff CASCADE;
DROP TABLE IF EXISTS services CASCADE;
DROP TABLE IF EXISTS vehicles CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS pending_stk_requests CASCADE;

-- ============================================
-- CORE ENTITIES
-- ============================================

-- CUSTOMERS: Phone number is the primary identifier for M-Pesa
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    phone_number VARCHAR(15) UNIQUE NOT NULL, -- Format: 254722123456
    full_name VARCHAR(100),
    loyalty_points INT DEFAULT 0,
    total_visits INT DEFAULT 0,
    total_spent DECIMAL(10, 2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- VEHICLES: Decoupled from customers for ownership transfers
CREATE TABLE vehicles (
    vehicle_id SERIAL PRIMARY KEY,
    plate_number VARCHAR(10) UNIQUE NOT NULL, -- e.g., KCA123B
    model VARCHAR(50),
    color VARCHAR(30),
    customer_id INT REFERENCES customers(customer_id) ON DELETE SET NULL,
    last_service_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- SERVICES: The service catalog/menu
CREATE TABLE services (
    service_id SERIAL PRIMARY KEY,
    service_name VARCHAR(50) NOT NULL,
    description TEXT,
    base_price DECIMAL(10, 2) NOT NULL,
    estimated_duration_minutes INT DEFAULT 30,
    loyalty_points_earned INT DEFAULT 10, -- Points per service
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- STAFF: Employees who perform services
CREATE TABLE staff (
    staff_id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    phone_number VARCHAR(15),
    pin_code VARCHAR(4), -- For quick tablet login
    role VARCHAR(20) DEFAULT 'WASHER', -- WASHER, MANAGER, ADMIN
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TRANSACTIONAL CORE
-- ============================================

-- JOBS: The core transaction representing a car visit
CREATE TABLE jobs (
    job_id SERIAL PRIMARY KEY,
    vehicle_id INT REFERENCES vehicles(vehicle_id),
    customer_id INT REFERENCES customers(customer_id),
    
    -- Financials
    total_amount DECIMAL(10, 2) NOT NULL,
    discount_amount DECIMAL(10, 2) DEFAULT 0.00,
    loyalty_discount DECIMAL(10, 2) DEFAULT 0.00,
    final_amount_due DECIMAL(10, 2) NOT NULL,
    amount_paid DECIMAL(10, 2) DEFAULT 0.00, -- Running total
    
    -- Status workflow
    status VARCHAR(20) DEFAULT 'QUEUED', 
    -- Possible values: QUEUED, WASHING, PAYMENT_PENDING, COMPLETED, CANCELLED
    
    -- Timestamps for performance tracking
    check_in_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    start_wash_time TIMESTAMP,
    finish_wash_time TIMESTAMP,
    payment_time TIMESTAMP,
    
    -- Notes
    notes TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- JOB_ITEMS: Services included in a job (supports multiple services per job)
CREATE TABLE job_items (
    item_id SERIAL PRIMARY KEY,
    job_id INT REFERENCES jobs(job_id) ON DELETE CASCADE,
    service_id INT REFERENCES services(service_id),
    service_name VARCHAR(50), -- Snapshot for historical accuracy
    price_at_moment DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- JOB_ASSIGNMENTS: Staff assigned to jobs (supports team washes)
CREATE TABLE job_assignments (
    assignment_id SERIAL PRIMARY KEY,
    job_id INT REFERENCES jobs(job_id) ON DELETE CASCADE,
    staff_id INT REFERENCES staff(staff_id),
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- PAYMENT SYSTEM
-- ============================================

-- PAYMENTS: Supports split payments and multiple payment methods
CREATE TABLE payments (
    payment_id SERIAL PRIMARY KEY,
    job_id INT REFERENCES jobs(job_id) ON DELETE CASCADE,
    
    -- Payment details
    amount_paid DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(20) NOT NULL, -- MPESA, CASH, LOYALTY_REDEEM
    
    -- M-Pesa specific fields
    mpesa_receipt_number VARCHAR(20),
    mpesa_phone_number VARCHAR(15),
    mpesa_transaction_date TIMESTAMP,
    
    -- Status tracking
    payment_status VARCHAR(20) DEFAULT 'COMPLETED', -- PENDING, COMPLETED, FAILED
    
    -- Metadata
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- PENDING_STK_REQUESTS: Track STK Push requests for callback matching
CREATE TABLE pending_stk_requests (
    request_id SERIAL PRIMARY KEY,
    job_id INT REFERENCES jobs(job_id) ON DELETE CASCADE,
    checkout_request_id VARCHAR(50) UNIQUE NOT NULL, -- From M-Pesa
    merchant_request_id VARCHAR(50),
    phone_number VARCHAR(15) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING', -- PENDING, SUCCESS, FAILED, TIMEOUT
    result_code INT,
    result_desc TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- LOYALTY SYSTEM
-- ============================================

-- LOYALTY_LOGS: Audit trail for all loyalty point transactions
CREATE TABLE loyalty_logs (
    log_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id) ON DELETE CASCADE,
    job_id INT REFERENCES jobs(job_id) ON DELETE SET NULL,
    points_change INT NOT NULL, -- Positive for earned, negative for redeemed
    balance_after INT NOT NULL,
    transaction_type VARCHAR(20), -- EARNED, REDEEMED, ADJUSTED, EXPIRED
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- INDEXES FOR PERFORMANCE
-- ============================================

CREATE INDEX idx_vehicles_plate ON vehicles(plate_number);
CREATE INDEX idx_vehicles_customer ON vehicles(customer_id);
CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_customer ON jobs(customer_id);
CREATE INDEX idx_jobs_created ON jobs(check_in_time);
CREATE INDEX idx_payments_job ON payments(job_id);
CREATE INDEX idx_payments_method ON payments(payment_method);
CREATE INDEX idx_pending_stk_checkout ON pending_stk_requests(checkout_request_id);
CREATE INDEX idx_loyalty_logs_customer ON loyalty_logs(customer_id);

-- ============================================
-- SEED DATA
-- ============================================

-- Default services
INSERT INTO services (service_name, description, base_price, estimated_duration_minutes, loyalty_points_earned) VALUES
('Body Wash', 'Exterior wash with soap and water', 200.00, 15, 10),
('Full Valet', 'Complete interior and exterior cleaning', 1500.00, 60, 75),
('Vacuum Only', 'Interior vacuum cleaning', 100.00, 10, 5),
('Underwash', 'Chassis and undercarriage cleaning', 300.00, 20, 15),
('Polish & Wax', 'Paint polishing and wax protection', 800.00, 45, 40),
('Interior Detail', 'Deep interior cleaning and conditioning', 1200.00, 90, 60);

-- Default staff (for testing)
INSERT INTO staff (name, phone_number, pin_code, role) VALUES
('John Kamau', '254722111111', '1234', 'WASHER'),
('Peter Omondi', '254733222222', '2345', 'WASHER'),
('Mary Wanjiku', '254744333333', '3456', 'MANAGER');

-- Test customer
INSERT INTO customers (phone_number, full_name, loyalty_points) VALUES
('254708374149', 'Test Customer', 100);

-- Test vehicle
INSERT INTO vehicles (plate_number, model, color, customer_id) VALUES
('KCD123X', 'Toyota Vitz', 'Silver', 1);

COMMENT ON TABLE customers IS 'Customer records with phone number as primary identifier for M-Pesa';
COMMENT ON TABLE pending_stk_requests IS 'Tracks M-Pesa STK Push requests for callback matching';
COMMENT ON TABLE payments IS 'Supports split payments - multiple records can exist per job';
COMMENT ON COLUMN jobs.amount_paid IS 'Running total of all payments for this job';
