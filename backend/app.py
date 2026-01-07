"""
Car Wash Management System - Main Flask Application
Handles M-Pesa integration, job management, and customer operations
"""

import os
import base64
import requests
from datetime import datetime, timedelta
from decimal import Decimal
from flask import Flask, request, jsonify
from flask_cors import CORS
from sqlalchemy import func

from config import get_config
from models import (
    db, Customer, Vehicle, Service, Staff, Job, JobItem, 
    JobAssignment, Payment, PendingSTKRequest, LoyaltyLog
)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(get_config())
CORS(app, origins=app.config['CORS_ORIGINS'])

# Initialize database
db.init_app(app)


# ============================================
# M-PESA INTEGRATION
# ============================================

def get_mpesa_access_token():
    """Get OAuth access token from M-Pesa"""
    try:
        credentials = f"{app.config['MPESA_CONSUMER_KEY']}:{app.config['MPESA_CONSUMER_SECRET']}"
        encoded = base64.b64encode(credentials.encode()).decode()
        
        headers = {'Authorization': f'Basic {encoded}'}
        response = requests.get(app.config['MPESA_AUTH_URL'], headers=headers, timeout=30)
        response.raise_for_status()
        
        return response.json().get('access_token')
    except Exception as e:
        app.logger.error(f"Error getting M-Pesa token: {e}")
        return None


@app.route('/api/mpesa/stk_push', methods=['POST'])
def trigger_stk_push():
    """
    Trigger M-Pesa STK Push to customer's phone
    Request body: {job_id, phone, amount}
    """
    try:
        data = request.json
        job_id = data.get('job_id')
        phone_number = data.get('phone')  # Format: 254722123456
        amount = data.get('amount')
        
        if not all([job_id, phone_number, amount]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Validate job exists
        job = Job.query.get(job_id)
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        # Generate timestamp and password
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password_str = f"{app.config['MPESA_SHORTCODE']}{app.config['MPESA_PASSKEY']}{timestamp}"
        password = base64.b64encode(password_str.encode()).decode()
        
        # Prepare STK Push payload
        payload = {
            'BusinessShortCode': app.config['MPESA_SHORTCODE'],
            'Password': password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': int(float(amount)),  # M-Pesa requires integer
            'PartyA': phone_number,
            'PartyB': app.config['MPESA_SHORTCODE'],
            'PhoneNumber': phone_number,
            'CallBackURL': app.config['MPESA_CALLBACK_URL'],
            'AccountReference': f'Job-{job_id}',
            'TransactionDesc': f'Car Wash Payment - Job {job_id}'
        }
        
        # Get access token and send request
        access_token = get_mpesa_access_token()
        if not access_token:
            return jsonify({'error': 'Failed to authenticate with M-Pesa'}), 500
        
        headers = {'Authorization': f'Bearer {access_token}'}
        response = requests.post(
            app.config['MPESA_STK_PUSH_URL'],
            json=payload,
            headers=headers,
            timeout=30
        )
        
        result = response.json()
        
        # Store pending request for callback matching
        if result.get('ResponseCode') == '0':
            pending_request = PendingSTKRequest(
                job_id=job_id,
                checkout_request_id=result.get('CheckoutRequestID'),
                merchant_request_id=result.get('MerchantRequestID'),
                phone_number=phone_number,
                amount=Decimal(str(amount)),
                status='PENDING'
            )
            db.session.add(pending_request)
            db.session.commit()
            
            app.logger.info(f"STK Push initiated for Job {job_id}: {result.get('CheckoutRequestID')}")
        
        return jsonify(result), response.status_code
        
    except Exception as e:
        app.logger.error(f"Error in STK Push: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/mpesa/callback', methods=['POST'])
def mpesa_callback():
    """
    M-Pesa callback endpoint - receives payment confirmation
    This is called by Safaricom after customer enters PIN
    """
    try:
        data = request.json
        app.logger.info(f"M-Pesa Callback received: {data}")
        
        # Parse the deeply nested callback structure
        stk_callback = data.get('Body', {}).get('stkCallback', {})
        result_code = stk_callback.get('ResultCode')
        checkout_request_id = stk_callback.get('CheckoutRequestID')
        
        # Find the pending request
        pending_request = PendingSTKRequest.query.filter_by(
            checkout_request_id=checkout_request_id
        ).first()
        
        if not pending_request:
            app.logger.warning(f"No pending request found for {checkout_request_id}")
            return jsonify({'ResultCode': 0, 'ResultDesc': 'Accepted'}), 200
        
        # Update pending request status
        pending_request.result_code = result_code
        pending_request.result_desc = stk_callback.get('ResultDesc')
        pending_request.updated_at = datetime.utcnow()
        
        if result_code == 0:
            # SUCCESS - Extract payment details
            callback_metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
            
            # Parse metadata items
            metadata_dict = {item['Name']: item.get('Value') for item in callback_metadata}
            
            amount = Decimal(str(metadata_dict.get('Amount', 0)))
            receipt_number = metadata_dict.get('MpesaReceiptNumber')
            transaction_date_str = str(metadata_dict.get('TransactionDate', ''))
            phone_number = str(metadata_dict.get('PhoneNumber', ''))
            
            # Parse transaction date (format: 20240106130000)
            transaction_date = None
            if transaction_date_str:
                try:
                    transaction_date = datetime.strptime(transaction_date_str, '%Y%m%d%H%M%S')
                except:
                    transaction_date = datetime.utcnow()
            
            # Create payment record
            payment = Payment(
                job_id=pending_request.job_id,
                amount_paid=amount,
                payment_method='MPESA',
                mpesa_receipt_number=receipt_number,
                mpesa_phone_number=phone_number,
                mpesa_transaction_date=transaction_date,
                payment_status='COMPLETED'
            )
            db.session.add(payment)
            
            # Update job
            job = Job.query.get(pending_request.job_id)
            if job:
                job.amount_paid = float(job.amount_paid or 0) + float(amount)
                
                # Check if fully paid
                if job.amount_paid >= job.final_amount_due:
                    job.status = 'COMPLETED'
                    job.payment_time = datetime.utcnow()
                    
                    # Award loyalty points
                    if job.customer_id:
                        award_loyalty_points(job.customer_id, job.job_id, float(job.final_amount_due))
                
                job.updated_at = datetime.utcnow()
            
            pending_request.status = 'SUCCESS'
            app.logger.info(f"Payment successful: {receipt_number} for Job {pending_request.job_id}")
            
        else:
            # FAILED - User cancelled or insufficient funds
            pending_request.status = 'FAILED'
            app.logger.warning(f"Payment failed for Job {pending_request.job_id}: {result_code}")
        
        db.session.commit()
        
        return jsonify({'ResultCode': 0, 'ResultDesc': 'Accepted'}), 200
        
    except Exception as e:
        app.logger.error(f"Error processing M-Pesa callback: {e}")
        db.session.rollback()
        return jsonify({'ResultCode': 1, 'ResultDesc': 'Failed'}), 500


@app.route('/api/mpesa/query/<checkout_request_id>', methods=['GET'])
def query_stk_status(checkout_request_id):
    """Query the status of an STK Push request"""
    try:
        pending_request = PendingSTKRequest.query.filter_by(
            checkout_request_id=checkout_request_id
        ).first()
        
        if not pending_request:
            return jsonify({'error': 'Request not found'}), 404
        
        return jsonify(pending_request.to_dict()), 200
        
    except Exception as e:
        app.logger.error(f"Error querying STK status: {e}")
        return jsonify({'error': str(e)}), 500


# ============================================
# CUSTOMER & VEHICLE MANAGEMENT
# ============================================

@app.route('/api/customers/search', methods=['GET'])
def search_customer():
    """Search customer by phone number or name"""
    query = request.args.get('q', '')
    
    if not query:
        # Return all customers if no query provided
        customers = Customer.query.order_by(Customer.created_at.desc()).limit(100).all()
        return jsonify([c.to_dict() for c in customers]), 200
    
    # Search by phone or name
    customers = Customer.query.filter(
        (Customer.phone_number.like(f'%{query}%')) |
        (Customer.full_name.ilike(f'%{query}%'))
    ).limit(10).all()
    
    return jsonify([c.to_dict() for c in customers]), 200


@app.route('/api/customers', methods=['POST'])
def create_customer():
    """Create new customer"""
    try:
        data = request.json
        
        # Check if customer exists
        existing = Customer.query.filter_by(phone_number=data['phone_number']).first()
        if existing:
            return jsonify({'error': 'Customer already exists', 'customer': existing.to_dict()}), 409
        
        customer = Customer(
            phone_number=data['phone_number'],
            full_name=data.get('full_name')
        )
        db.session.add(customer)
        db.session.commit()
        
        return jsonify(customer.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/vehicles/search', methods=['GET'])
def search_vehicle():
    """Search vehicle by plate number"""
    plate = request.args.get('plate', '').upper()
    
    if not plate:
        return jsonify({'error': 'Plate number required'}), 400
    
    vehicle = Vehicle.query.filter_by(plate_number=plate).first()
    
    if vehicle:
        result = vehicle.to_dict()
        result['customer'] = vehicle.customer.to_dict() if vehicle.customer else None
        return jsonify(result), 200
    
    return jsonify({'error': 'Vehicle not found'}), 404


@app.route('/api/vehicles', methods=['POST'])
def create_vehicle():
    """Create new vehicle"""
    try:
        data = request.json
        
        vehicle = Vehicle(
            plate_number=data['plate_number'].upper(),
            model=data.get('model'),
            color=data.get('color'),
            customer_id=data.get('customer_id')
        )
        db.session.add(vehicle)
        db.session.commit()
        
        return jsonify(vehicle.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# JOB MANAGEMENT
# ============================================

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get jobs with optional status filter"""
    status = request.args.get('status')
    
    query = Job.query
    if status:
        query = query.filter_by(status=status)
    
    jobs = query.order_by(Job.check_in_time.desc()).limit(50).all()
    
    return jsonify([job.to_dict(include_details=True) for job in jobs]), 200


@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job(job_id):
    """Get specific job details"""
    job = Job.query.get(job_id)
    
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify(job.to_dict(include_details=True)), 200


@app.route('/api/jobs', methods=['POST'])
def create_job():
    """Create new job (check-in)"""
    try:
        data = request.json
        
        # Calculate totals
        total_amount = Decimal('0')
        service_ids = data.get('service_ids', [])
        
        services = Service.query.filter(Service.service_id.in_(service_ids)).all()
        for service in services:
            total_amount += service.base_price
        
        # Apply discounts
        discount = Decimal(str(data.get('discount_amount', 0)))
        loyalty_discount = Decimal(str(data.get('loyalty_discount', 0)))
        final_amount = total_amount - discount - loyalty_discount
        
        # Create job
        job = Job(
            vehicle_id=data['vehicle_id'],
            customer_id=data.get('customer_id'),
            total_amount=total_amount,
            discount_amount=discount,
            loyalty_discount=loyalty_discount,
            final_amount_due=final_amount,
            status='QUEUED',
            notes=data.get('notes')
        )
        db.session.add(job)
        db.session.flush()  # Get job_id
        
        # Add job items
        for service in services:
            item = JobItem(
                job_id=job.job_id,
                service_id=service.service_id,
                service_name=service.service_name,
                price_at_moment=service.base_price
            )
            db.session.add(item)
        
        # Assign staff
        staff_ids = data.get('staff_ids', [])
        for staff_id in staff_ids:
            assignment = JobAssignment(job_id=job.job_id, staff_id=staff_id)
            db.session.add(assignment)
        
        db.session.commit()
        
        return jsonify(job.to_dict(include_details=True)), 201
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error creating job: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs/<int:job_id>/status', methods=['PATCH'])
def update_job_status(job_id):
    """Update job status"""
    try:
        job = Job.query.get(job_id)
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        data = request.json
        new_status = data.get('status')
        
        if new_status:
            job.status = new_status
            
            # Update timestamps based on status
            if new_status == 'WASHING' and not job.start_wash_time:
                job.start_wash_time = datetime.utcnow()
            elif new_status == 'PAYMENT_PENDING' and not job.finish_wash_time:
                job.finish_wash_time = datetime.utcnow()
            
            job.updated_at = datetime.utcnow()
            db.session.commit()
        
        return jsonify(job.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs/<int:job_id>/payment', methods=['POST'])
def add_payment(job_id):
    """Add payment to job (for cash or manual M-Pesa code)"""
    try:
        job = Job.query.get(job_id)
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        data = request.json
        amount = Decimal(str(data['amount']))
        
        payment = Payment(
            job_id=job_id,
            amount_paid=amount,
            payment_method=data['payment_method'],  # CASH or MPESA
            mpesa_receipt_number=data.get('mpesa_receipt_number'),
            payment_status='COMPLETED',
            notes=data.get('notes')
        )
        db.session.add(payment)
        
        # Update job
        job.amount_paid = float(job.amount_paid or 0) + float(amount)
        
        if job.amount_paid >= job.final_amount_due:
            job.status = 'COMPLETED'
            job.payment_time = datetime.utcnow()
            
            # Award loyalty points
            if job.customer_id:
                award_loyalty_points(job.customer_id, job.job_id, float(job.final_amount_due))
        
        job.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify(job.to_dict(include_details=True)), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# SERVICES & STAFF
# ============================================

@app.route('/api/services', methods=['GET'])
def get_services():
    """Get all active services"""
    services = Service.query.filter_by(is_active=True).all()
    return jsonify([s.to_dict() for s in services]), 200


@app.route('/api/staff', methods=['GET'])
def get_staff():
    """Get all active staff"""
    staff = Staff.query.filter_by(is_active=True).all()
    return jsonify([s.to_dict() for s in staff]), 200


# ============================================
# LOYALTY SYSTEM
# ============================================

def award_loyalty_points(customer_id, job_id, amount_spent):
    """Award loyalty points to customer"""
    try:
        customer = Customer.query.get(customer_id)
        if not customer:
            return
        
        # Calculate points (configurable rate)
        points_earned = int((amount_spent / 100) * app.config['LOYALTY_POINTS_PER_100_KES'])
        
        # Update customer
        customer.loyalty_points += points_earned
        customer.total_visits += 1
        customer.total_spent = float(customer.total_spent or 0) + amount_spent
        customer.updated_at = datetime.utcnow()
        
        # Log transaction
        log = LoyaltyLog(
            customer_id=customer_id,
            job_id=job_id,
            points_change=points_earned,
            balance_after=customer.loyalty_points,
            transaction_type='EARNED',
            description=f'Earned from Job #{job_id}'
        )
        db.session.add(log)
        
        app.logger.info(f"Awarded {points_earned} points to Customer {customer_id}")
        
    except Exception as e:
        app.logger.error(f"Error awarding loyalty points: {e}")


@app.route('/api/customers/<int:customer_id>/loyalty', methods=['GET'])
def get_loyalty_history(customer_id):
    """Get customer loyalty history"""
    logs = LoyaltyLog.query.filter_by(customer_id=customer_id).order_by(
        LoyaltyLog.created_at.desc()
    ).limit(50).all()
    
    return jsonify([log.to_dict() for log in logs]), 200


# ============================================
# REPORTING
# ============================================

@app.route('/api/reports/daily', methods=['GET'])
def daily_report():
    """Generate daily revenue report"""
    date_str = request.args.get('date')  # Format: YYYY-MM-DD
    
    if date_str:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    else:
        target_date = datetime.now().date()
    
    # Get jobs for the day
    jobs = Job.query.filter(
        func.date(Job.check_in_time) == target_date
    ).all()
    
    total_revenue = sum(float(job.amount_paid or 0) for job in jobs)
    total_jobs = len(jobs)
    completed_jobs = len([j for j in jobs if j.status == 'COMPLETED'])
    
    # Payment breakdown
    payments = Payment.query.join(Job).filter(
        func.date(Job.check_in_time) == target_date,
        Payment.payment_status == 'COMPLETED'
    ).all()
    
    mpesa_total = sum(float(p.amount_paid) for p in payments if p.payment_method == 'MPESA')
    cash_total = sum(float(p.amount_paid) for p in payments if p.payment_method == 'CASH')
    
    return jsonify({
        'date': target_date.isoformat(),
        'total_revenue': total_revenue,
        'total_jobs': total_jobs,
        'completed_jobs': completed_jobs,
        'mpesa_revenue': mpesa_total,
        'cash_revenue': cash_total,
        'jobs': [j.to_dict() for j in jobs]
    }), 200


# ============================================
# HEALTH CHECK
# ============================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()}), 200


# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500


# ============================================
# MAIN
# ============================================

if __name__ == '__main__':
    # Tables are created via schema.sql, not here
    app.run(host='0.0.0.0', port=5000, debug=app.config['DEBUG'])
