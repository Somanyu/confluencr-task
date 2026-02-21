import os

class Config:
    DATABASE_URL = os.getenv("DATABASE_URL")
    REDIS_URL = os.getenv("REDIS_URL")
    APP_ENV = os.getenv("APP_ENV", "http://127.0.0.1:5000")
