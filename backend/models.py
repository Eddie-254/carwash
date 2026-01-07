"""
SQLAlchemy ORM Models for Car Wash Management System
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Customer(db.Model):
    __tablename__ = 'customers'
    
    customer_id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(15), unique=True, nullable=False)
    full_name = db.Column(db.String(100))
    loyalty_points = db.Column(db.Integer, default=0)
    total_visits = db.Column(db.Integer, default=0)
    total_spent = db.Column(db.Numeric(10, 2), default=0.00)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    vehicles = db.relationship('Vehicle', back_populates='customer', lazy='dynamic')
    jobs = db.relationship('Job', back_populates='customer', lazy='dynamic')
    loyalty_logs = db.relationship('LoyaltyLog', back_populates='customer', lazy='dynamic')
    
    def to_dict(self):
        return {
            'customer_id': self.customer_id,
            'phone_number': self.phone_number,
            'full_name': self.full_name,
            'loyalty_points': self.loyalty_points,
            'total_visits': self.total_visits,
            'total_spent': float(self.total_spent) if self.total_spent else 0.0
        }


class Vehicle(db.Model):
    __tablename__ = 'vehicles'
    
    vehicle_id = db.Column(db.Integer, primary_key=True)
    plate_number = db.Column(db.String(10), unique=True, nullable=False)
    model = db.Column(db.String(50))
    color = db.Column(db.String(30))
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.customer_id'))
    last_service_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    customer = db.relationship('Customer', back_populates='vehicles')
    jobs = db.relationship('Job', back_populates='vehicle', lazy='dynamic')
    
    def to_dict(self):
        return {
            'vehicle_id': self.vehicle_id,
            'plate_number': self.plate_number,
            'model': self.model,
            'color': self.color,
            'customer_id': self.customer_id,
            'last_service_date': self.last_service_date.isoformat() if self.last_service_date else None
        }


class Service(db.Model):
    __tablename__ = 'services'
    
    service_id = db.Column(db.Integer, primary_key=True)
    service_name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    base_price = db.Column(db.Numeric(10, 2), nullable=False)
    estimated_duration_minutes = db.Column(db.Integer, default=30)
    loyalty_points_earned = db.Column(db.Integer, default=10)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'service_id': self.service_id,
            'service_name': self.service_name,
            'description': self.description,
            'base_price': float(self.base_price),
            'estimated_duration_minutes': self.estimated_duration_minutes,
            'loyalty_points_earned': self.loyalty_points_earned,
            'is_active': self.is_active
        }


class Staff(db.Model):
    __tablename__ = 'staff'
    
    staff_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    phone_number = db.Column(db.String(15))
    pin_code = db.Column(db.String(4))
    role = db.Column(db.String(20), default='WASHER')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    job_assignments = db.relationship('JobAssignment', back_populates='staff', lazy='dynamic')
    
    def to_dict(self):
        return {
            'staff_id': self.staff_id,
            'name': self.name,
            'role': self.role,
            'is_active': self.is_active
        }


class Job(db.Model):
    __tablename__ = 'jobs'
    
    job_id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.vehicle_id'))
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.customer_id'))
    
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    discount_amount = db.Column(db.Numeric(10, 2), default=0.00)
    loyalty_discount = db.Column(db.Numeric(10, 2), default=0.00)
    final_amount_due = db.Column(db.Numeric(10, 2), nullable=False)
    amount_paid = db.Column(db.Numeric(10, 2), default=0.00)
    
    status = db.Column(db.String(20), default='QUEUED')
    
    check_in_time = db.Column(db.DateTime, default=datetime.utcnow)
    start_wash_time = db.Column(db.DateTime)
    finish_wash_time = db.Column(db.DateTime)
    payment_time = db.Column(db.DateTime)
    
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    vehicle = db.relationship('Vehicle', back_populates='jobs')
    customer = db.relationship('Customer', back_populates='jobs')
    job_items = db.relationship('JobItem', back_populates='job', lazy='dynamic', cascade='all, delete-orphan')
    payments = db.relationship('Payment', back_populates='job', lazy='dynamic', cascade='all, delete-orphan')
    job_assignments = db.relationship('JobAssignment', back_populates='job', lazy='dynamic', cascade='all, delete-orphan')
    pending_stk_requests = db.relationship('PendingSTKRequest', back_populates='job', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self, include_details=False):
        data = {
            'job_id': self.job_id,
            'vehicle_id': self.vehicle_id,
            'customer_id': self.customer_id,
            'total_amount': float(self.total_amount),
            'final_amount_due': float(self.final_amount_due),
            'amount_paid': float(self.amount_paid),
            'status': self.status,
            'check_in_time': self.check_in_time.isoformat() if self.check_in_time else None,
            'start_wash_time': self.start_wash_time.isoformat() if self.start_wash_time else None,
            'finish_wash_time': self.finish_wash_time.isoformat() if self.finish_wash_time else None,
        }
        
        if include_details:
            data['vehicle'] = self.vehicle.to_dict() if self.vehicle else None
            data['customer'] = self.customer.to_dict() if self.customer else None
            data['items'] = [item.to_dict() for item in self.job_items]
            data['staff'] = [assignment.staff.to_dict() for assignment in self.job_assignments]
            data['payments'] = [payment.to_dict() for payment in self.payments]
        
        return data


class JobItem(db.Model):
    __tablename__ = 'job_items'
    
    item_id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('services.service_id'))
    service_name = db.Column(db.String(50))
    price_at_moment = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    job = db.relationship('Job', back_populates='job_items')
    service = db.relationship('Service')
    
    def to_dict(self):
        return {
            'item_id': self.item_id,
            'service_name': self.service_name,
            'price': float(self.price_at_moment)
        }


class JobAssignment(db.Model):
    __tablename__ = 'job_assignments'
    
    assignment_id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.staff_id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    job = db.relationship('Job', back_populates='job_assignments')
    staff = db.relationship('Staff', back_populates='job_assignments')


class Payment(db.Model):
    __tablename__ = 'payments'
    
    payment_id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'), nullable=False)
    
    amount_paid = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(20), nullable=False)
    
    mpesa_receipt_number = db.Column(db.String(20))
    mpesa_phone_number = db.Column(db.String(15))
    mpesa_transaction_date = db.Column(db.DateTime)
    
    payment_status = db.Column(db.String(20), default='COMPLETED')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    job = db.relationship('Job', back_populates='payments')
    
    def to_dict(self):
        return {
            'payment_id': self.payment_id,
            'amount_paid': float(self.amount_paid),
            'payment_method': self.payment_method,
            'mpesa_receipt_number': self.mpesa_receipt_number,
            'payment_status': self.payment_status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class PendingSTKRequest(db.Model):
    __tablename__ = 'pending_stk_requests'
    
    request_id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'), nullable=False)
    checkout_request_id = db.Column(db.String(50), unique=True, nullable=False)
    merchant_request_id = db.Column(db.String(50))
    phone_number = db.Column(db.String(15), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='PENDING')
    result_code = db.Column(db.Integer)
    result_desc = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    job = db.relationship('Job', back_populates='pending_stk_requests')
    
    def to_dict(self):
        return {
            'request_id': self.request_id,
            'checkout_request_id': self.checkout_request_id,
            'status': self.status,
            'amount': float(self.amount),
            'result_desc': self.result_desc
        }


class LoyaltyLog(db.Model):
    __tablename__ = 'loyalty_logs'
    
    log_id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.customer_id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.job_id'))
    points_change = db.Column(db.Integer, nullable=False)
    balance_after = db.Column(db.Integer, nullable=False)
    transaction_type = db.Column(db.String(20))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    customer = db.relationship('Customer', back_populates='loyalty_logs')
    
    def to_dict(self):
        return {
            'log_id': self.log_id,
            'points_change': self.points_change,
            'balance_after': self.balance_after,
            'transaction_type': self.transaction_type,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
