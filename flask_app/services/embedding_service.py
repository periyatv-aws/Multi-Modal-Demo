import boto3
import json
import logging
from typing import List, Tuple
from flask import current_app

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmbeddingService:
    """
    Service for generating embeddings using Amazon Bedrock models.
    Supports both Amazon Nova Multimodal and Amazon Titan Multimodal G1 models.
    """
    
    def __init__(self):
        """Initialize Bedrock client with configured region."""
        self.bedrock_client = boto3.client('bedrock-runtime', region_name=current_app.config.get('AWS_REGION', 'us-east-1'))
        self.nova_model_id = current_app.config.get('NOVA_MODEL_ID', 'amazon.nova-2-multimodal-embeddings-v1:0')
        self.titan_model_id = current_app.config.get('TITAN_MODEL_ID', 'amazon.titan-embed-image-v1')
    
    def generate_nova_embedding(self, text_query: str) -> List[float]:
        """
        Generate embedding using Nova model for text queries.
        
        Args:
            text_query (str): Text query to generate embedding for
            
        Returns:
            List[float]: Embedding vector
            
        Raises:
            ValueError: If text query is too short
            Exception: If Bedrock API call fails
        """
        # Validate text query length (minimum 3 characters)
        if len(text_query.strip()) < 3:
            raise ValueError("Text query must be at least 3 characters long")
        
        try:
            # Prepare the request for Nova model according to the blog post
            request_body = {
                "taskType": "SINGLE_EMBEDDING",
                "singleEmbeddingParams": {
                    "embeddingPurpose": "GENERIC_RETRIEVAL",
                    "embeddingDimension": 1024,
                    "text": {"truncationMode": "END", "value": text_query}
                }
            }
            
            # Call Bedrock API
            response = self.bedrock_client.invoke_model(
                modelId=self.nova_model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            embedding = response_body["embeddings"][0]["embedding"]
            
            logger.info(f"Successfully generated Nova embedding for query: {text_query[:50]}...")
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to generate Nova embedding for query '{text_query}': {str(e)}")
            raise Exception(f"Failed to generate Nova embedding: {str(e)}")
    
    def generate_titan_embedding(self, text_query: str) -> List[float]:
        """
        Generate embedding using Amazon Titan Multimodal G1 model for text queries.
        
        Args:
            text_query (str): Text query to generate embedding for
            
        Returns:
            List[float]: Embedding vector (1024 dimensions)
            
        Raises:
            ValueError: If text query is too short
            Exception: If Bedrock API call fails
        """
        # Validate text query length (minimum 3 characters)
        if len(text_query.strip()) < 3:
            raise ValueError("Text query must be at least 3 characters long")
        
        try:
            # Prepare the request for Titan model
            request_body = {
                "inputText": text_query
            }
            
            # Call Bedrock API
            response = self.bedrock_client.invoke_model(
                modelId=self.titan_model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            embedding = response_body.get('embedding')
            
            if not embedding:
                raise ValueError("No embedding returned from Titan model")
            
            logger.info(f"Successfully generated Titan embedding for query: {text_query[:50]}...")
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to generate Titan embedding for query '{text_query}': {str(e)}")
            raise Exception(f"Failed to generate Titan embedding: {str(e)}")
    
    def generate_both_embeddings(self, text_query: str) -> Tuple[List[float], List[float]]:
        """
        Generate embeddings from both models in parallel.
        
        Args:
            text_query (str): Text query to generate embeddings for
            
        Returns:
            Tuple[List[float], List[float]]: Tuple of (nova_embedding, titan_embedding)
            
        Raises:
            ValueError: If text query is too short
            Exception: If Bedrock API call fails for either model
        """
        # Validate text query length (minimum 3 characters)
        if len(text_query.strip()) < 3:
            raise ValueError("Text query must be at least 3 characters long")
        
        try:
            # Generate both embeddings
            nova_embedding = self.generate_nova_embedding(text_query)
            titan_embedding = self.generate_titan_embedding(text_query)
            
            return (nova_embedding, titan_embedding)
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings for query '{text_query}': {str(e)}")
            raise Exception(f"Failed to generate embeddings: {str(e)}")