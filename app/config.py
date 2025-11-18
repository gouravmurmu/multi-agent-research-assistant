import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration"""
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    CHAT_MODEL = os.getenv('CHAT_MODEL', 'gpt-4o-mini')
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    
    # ArXiv Configuration
    ARXIV_MAX_RESULTS = int(os.getenv('ARXIV_MAX_RESULTS', 5))
    
    # FAISS Configuration
    FAISS_DIM = int(os.getenv('FAISS_DIM', 1536))


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    # Stricter settings for production
    ARXIV_MAX_RESULTS = int(os.getenv('ARXIV_MAX_RESULTS', 10))


# Load based on environment
ENV = os.getenv('FLASK_ENV', 'production').lower()
if ENV == 'development':
    config = DevelopmentConfig()
else:
    config = ProductionConfig()
