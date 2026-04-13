"""הגדרות האפליקציה"""
import os
from dotenv import load_dotenv

load_dotenv()

# נתיב בסיסי לתיקיית הפרויקט (school_management/)
_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
_DEFAULT_DB = f"sqlite:///{os.path.join(_BASE_DIR, 'instance', 'school.db')}"

class Config:
    """הגדרות בסיסיות"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', _DEFAULT_DB)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY', 'dev-encryption-key-32-bytes-long!')


class DevelopmentConfig(Config):
    """הגדרות פיתוח"""
    DEBUG = True


class ProductionConfig(Config):
    """הגדרות ייצור"""
    DEBUG = False


class TestingConfig(Config):
    """הגדרות בדיקות"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'connect_args': {'check_same_thread': False},
        'poolclass': __import__('sqlalchemy.pool', fromlist=['StaticPool']).StaticPool,
    }


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
