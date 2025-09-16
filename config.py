# config.py
from pydantic import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # MongoDB Configuration
    mongodb_url: str = "mongodb://localhost:27017/"
    database_name: str = "assessment_db"
    collection_name: str = "employees"
    
    # JWT Configuration
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # API Configuration
    api_title: str = "Employee Management System"
    api_description: str = "A comprehensive employee management API with MongoDB"
    api_version: str = "1.0.0"
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # Authentication Configuration
    default_username: str = "admin"
    default_password: str = "admin123"
    
    # Pagination Configuration
    default_page_size: int = 10
    max_page_size: int = 100
    
    # Logging Configuration
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Create settings instance
settings = Settings()

# Export commonly used settings
MONGODB_URL = settings.mongodb_url
DATABASE_NAME = settings.database_name
COLLECTION_NAME = settings.collection_name
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes