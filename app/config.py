import os
from datetime import timedelta

class Config:

    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/Study_Planner')

    SESSION_COOKIE_SECURE = False  # Keep False for Localhost, True for Production
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    REMEMBER_COOKIE_DURATION = timedelta(days=7)