"""
Configuration management for Car Wash Management System
Loads environment variables and provides configuration objects
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://carwash_user:carwash_pass@localhost/carwash_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = DEBUG
    
    # M-Pesa Daraja API Configuration
    MPESA_ENVIRONMENT = os.environ.get('MPESA_ENVIRONMENT', 'sandbox')  # 'sandbox' or 'production'
    MPESA_CONSUMER_KEY = os.environ.get('MPESA_CONSUMER_KEY')
    MPESA_CONSUMER_SECRET = os.environ.get('MPESA_CONSUMER_SECRET')
    MPESA_PASSKEY = os.environ.get('MPESA_PASSKEY')
    MPESA_SHORTCODE = os.environ.get('MPESA_SHORTCODE', '174379')  # Default sandbox shortcode
    
    # Callback URL (must be HTTPS and publicly accessible)
    MPESA_CALLBACK_URL = os.environ.get('MPESA_CALLBACK_URL') or 'https://your-domain.com/api/mpesa/callback'
    
    # M-Pesa API URLs
    @property
    def MPESA_BASE_URL(self):
        if self.MPESA_ENVIRONMENT == 'production':
            return 'https://api.safaricom.co.ke'
        return 'https://sandbox.safaricom.co.ke'
    
    @property
    def MPESA_AUTH_URL(self):
        return f'{self.MPESA_BASE_URL}/oauth/v1/generate?grant_type=client_credentials'
    
    @property
    def MPESA_STK_PUSH_URL(self):
        return f'{self.MPESA_BASE_URL}/mpesa/stkpush/v1/processrequest'
    
    @property
    def MPESA_QUERY_URL(self):
        return f'{self.MPESA_BASE_URL}/mpesa/stkpushquery/v1/query'
    
    # Business Logic
    LOYALTY_POINTS_PER_100_KES = int(os.environ.get('LOYALTY_POINTS_PER_100_KES', '5'))
    LOYALTY_POINTS_REDEMPTION_RATE = int(os.environ.get('LOYALTY_POINTS_REDEMPTION_RATE', '10'))  # 10 points = 1 KES
    
    # Session timeout for pending STK requests (seconds)
    STK_TIMEOUT_SECONDS = int(os.environ.get('STK_TIMEOUT_SECONDS', '120'))
    
    # Pagination
    JOBS_PER_PAGE = int(os.environ.get('JOBS_PER_PAGE', '50'))
    
    # CORS (if frontend is on different domain)
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    # In production, require these to be set
    @property
    def MPESA_CONSUMER_KEY(self):
        key = os.environ.get('MPESA_CONSUMER_KEY')
        if not key:
            raise ValueError("MPESA_CONSUMER_KEY must be set in production")
        return key
    
    @property
    def MPESA_CONSUMER_SECRET(self):
        secret = os.environ.get('MPESA_CONSUMER_SECRET')
        if not secret:
            raise ValueError("MPESA_CONSUMER_SECRET must be set in production")
        return secret


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get configuration based on environment"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
