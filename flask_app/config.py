import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def validate_config():
    """Validate that all required environment variables are set."""
    required_vars = [
        'VECTOR_INDEX_ARN',
        'AWS_ACCESS_KEY_ID',
        'AWS_SECRET_ACCESS_KEY',
        'SECRET_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}. "
                         f"Please check your .env file.")
    
    # Validate numeric values
    try:
        max_results = int(os.getenv('MAX_RESULTS', '10'))
        if max_results <= 0:
            raise ValueError("MAX_RESULTS must be a positive integer")
    except ValueError:
        raise ValueError("MAX_RESULTS must be a valid integer")
    
    try:
        search_timeout = int(os.getenv('SEARCH_TIMEOUT_SECONDS', '5'))
        if search_timeout <= 0:
            raise ValueError("SEARCH_TIMEOUT_SECONDS must be a positive integer")
    except ValueError:
        raise ValueError("SEARCH_TIMEOUT_SECONDS must be a valid integer")

class Config:
    """Configuration class for the Flask application."""
    
    # Validate configuration on import
    validate_config()
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    
    # S3 Configuration
    S3_IMAGE_BUCKET = os.getenv('S3_IMAGE_BUCKET', 'multi-modal-nova-demo')
    S3_IMAGE_PREFIX = os.getenv('S3_IMAGE_PREFIX', 'image/')
    VECTOR_INDEX_ARN = os.getenv('VECTOR_INDEX_ARN')
    
    # Bedrock Models
    NOVA_MODEL_ID = os.getenv('NOVA_MODEL_ID', 'amazon.nova-2-multimodal-embeddings-v1:0')
    TITAN_MODEL_ID = os.getenv('TITAN_MODEL_ID', 'amazon.titan-embed-image-v1:0')
    
    # Flask Configuration
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    # Search Configuration
    MAX_RESULTS = int(os.getenv('MAX_RESULTS', '10'))
    SEARCH_TIMEOUT_SECONDS = int(os.getenv('SEARCH_TIMEOUT_SECONDS', '5'))