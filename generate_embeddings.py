#!/usr/bin/env python3
"""
Script to generate embeddings for all images in the S3 bucket
using both Nova and Nova Canvas models and store them in S3 Vector Store.
"""

import boto3
import os
from typing import List, Dict, Any
import json
from datetime import datetime
import logging

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def list_images_from_s3(bucket: str, prefix: str) -> List[str]:
    """
    List all image files from S3 bucket.
    
    Args:
        bucket: S3 bucket name
        prefix: Prefix to filter objects
        
    Returns:
        List of image file keys
    """
    s3_client = boto3.client('s3', region_name=os.getenv('AWS_REGION', 'us-east-1'))
    
    # Common image extensions
    image_extensions = ['.jpg', '.jpeg', '.png', '.webp']
    
    try:
        paginator = s3_client.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket, Prefix=prefix)
        
        images = []
        for page in pages:
            if 'Contents' in page:
                for obj in page['Contents']:
                    key = obj['Key']
                    # Check if the file has an image extension
                    if any(key.lower().endswith(ext) for ext in image_extensions):
                        images.append(key)
                    
        logger.info(f"Found {len(images)} images in {bucket}/{prefix}")
        return images
    except Exception as e:
        logger.error(f"Error listing images from S3: {e}")
        raise

def generate_nova_embedding(image_bytes: bytes, model_id: str) -> List[float]:
    """
    Generate embedding using Nova model.
    
    Args:
        image_bytes: Image data as bytes
        model_id: Nova model ID
        
    Returns:
        Embedding vector as list of floats
    """
    bedrock_client = boto3.client('bedrock-runtime', region_name=os.getenv('AWS_REGION', 'us-east-1'))
    
    try:
        # Convert image bytes to base64
        import base64
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # Prepare the request body according to the blog post
        body = json.dumps({
            "taskType": "SINGLE_EMBEDDING",
            "singleEmbeddingParams": {
                "embeddingPurpose": "GENERIC_INDEX",
                "embeddingDimension": 1024,
                "image": {
                    "format": "jpeg",
                    "source": {"bytes": image_base64}
                }
            }
        })
        
        response = bedrock_client.invoke_model(
            modelId=model_id,
            body=body,
            contentType='application/json',
            accept='application/json'
        )
        
        response_body = json.loads(response.get('body').read())
        embedding = response_body["embeddings"][0]["embedding"]
        return embedding
    except Exception as e:
        logger.error(f"Error generating Nova embedding: {e}")
        raise

def generate_nova_canvas_embedding(image_bytes: bytes, model_id: str) -> List[float]:
    """
    Generate embedding using Nova Canvas model.
    
    Args:
        image_bytes: Image data as bytes
        model_id: Nova Canvas model ID
        
    Returns:
        Embedding vector as list of floats
    """
    bedrock_client = boto3.client('bedrock-runtime', region_name=os.getenv('AWS_REGION', 'us-east-1'))
    
    try:
        import base64
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        body = json.dumps({
            "inputImage": image_base64
        })
        
        response = bedrock_client.invoke_model(
            modelId=model_id,
            body=body,
            contentType='application/json',
            accept='application/json'
        )
        
        response_body = json.loads(response.get('body').read())
        return response_body.get('embedding')
    except Exception as e:
        logger.error(f"Error generating Nova Canvas embedding: {e}")
        raise

def generate_titan_embedding(image_bytes: bytes, model_id: str) -> List[float]:
    """
    Generate embedding using Amazon Titan Multimodal G1 model.
    
    Args:
        image_bytes: Image data as bytes
        model_id: Titan model ID (amazon.titan-embed-image-v1)
        
    Returns:
        Embedding vector as list of floats (1024 dimensions)
    """
    bedrock_client = boto3.client('bedrock-runtime', region_name=os.getenv('AWS_REGION', 'us-east-1'))
    
    try:
        import base64
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # Prepare the request body for Titan Multimodal Embeddings
        body = json.dumps({
            "inputImage": image_base64
        })
        
        response = bedrock_client.invoke_model(
            modelId=model_id,
            body=body,
            contentType='application/json',
            accept='application/json'
        )
        
        response_body = json.loads(response.get('body').read())
        # Extract embedding from response
        embedding = response_body.get('embedding')
        if embedding:
            return embedding
        
        logger.error(f"Unexpected response format: {response_body}")
        raise ValueError("Could not extract embedding from Titan response")
    except Exception as e:
        logger.error(f"Error generating Titan embedding: {e}")
        raise

def store_embedding_in_vector_store(
    embedding: List[float],
    metadata: Dict[str, Any],
    vector_index_arn: str,
    model: str = "nova"
) -> None:
    """
    Store embedding with metadata in S3 Vector Store.
    
    Args:
        embedding: Embedding vector
        metadata: Metadata dictionary
        vector_index_arn: Vector index ARN
    """
    s3vectors_client = boto3.client('s3vectors', region_name=os.getenv('AWS_REGION', 'us-east-1'))
    
    try:
        # Parse the ARN to extract bucket name
        # ARN format: arn:aws:s3vectors:us-east-1:account:bucket/bucket-name
        arn_parts = vector_index_arn.split(':')
        if len(arn_parts) >= 6:
            # Extract bucket information from the ARN
            bucket_part = arn_parts[5]  # This should be "bucket/bucket-name"
            parts = bucket_part.split('/')
            if len(parts) >= 2:
                bucket_name = parts[1]
                
                # Determine index name and dimensions based on model
                if model.lower() == "nova":
                    index_name = "nova-multimodal-index"
                    dimensions = 1024
                elif model.lower() == "titan":
                    index_name = "titan-multimodal-index"
                    dimensions = 1024
                else:
                    index_name = "multimodal-index"
                    dimensions = 1024
                
                # Check if index exists, create if not
                try:
                    response = s3vectors_client.list_indexes(vectorBucketName=bucket_name)
                    indexes = response.get('indexes', [])
                    index_exists = any(idx['indexName'] == index_name for idx in indexes)
                    
                    if not index_exists:
                        logger.info(f"Creating new index: {index_name} with dimensions {dimensions}")
                        s3vectors_client.create_index(
                            vectorBucketName=bucket_name,
                            indexName=index_name,
                            dataType='float32',
                            dimension=dimensions,
                            distanceMetric='COSINE'
                        )
                    else:
                        logger.info(f"Using existing index: {index_name}")
                
                except Exception as e:
                    logger.warning(f"Could not list/create indexes: {e}. Attempting to create index anyway.")
                    try:
                        s3vectors_client.create_index(
                            vectorBucketName=bucket_name,
                            indexName=index_name,
                            dataType='float32',
                            dimension=dimensions,
                            distanceMetric='COSINE'
                        )
                    except Exception as create_e:
                        logger.warning(f"Index creation failed: {create_e}. Index may already exist.")
                
                # Generate a unique key for the vector
                import uuid
                vector_key = str(uuid.uuid4())
                
                s3vectors_client.put_vectors(
                    vectorBucketName=bucket_name,
                    indexName=index_name,
                    vectors=[
                        {
                            'key': vector_key,
                            'data': {'float32': embedding},
                            'metadata': metadata
                        }
                    ]
                )
                logger.info(f"Stored embedding for {metadata.get('image_name', 'unknown')} in index {index_name}")
            else:
                raise ValueError(f"Invalid ARN format: {vector_index_arn}")
        else:
            raise ValueError(f"Invalid ARN format: {vector_index_arn}")
    except Exception as e:
        logger.error(f"Error storing embedding in Vector Store: {e}")
        raise

def process_all_images(limit: int = None):
    """
    Main orchestration function to process all images.
    
    Args:
        limit: Maximum number of images to process (None for all)
    """
    # Load configuration
    region = os.getenv('AWS_REGION', 'us-east-1')
    bucket = os.getenv('S3_IMAGE_BUCKET', 'multi-modal-nova-demo')
    prefix = os.getenv('S3_IMAGE_PREFIX', 'image/')
    vector_index_arn = os.getenv('VECTOR_INDEX_ARN')
    nova_model_id = os.getenv('NOVA_MODEL_ID', 'amazon.nova-2-multimodal-embeddings-v1:0')
    titan_model_id = os.getenv('TITAN_MODEL_ID', 'amazon.titan-embed-image-v1')
    
    if not vector_index_arn:
        raise ValueError("VECTOR_INDEX_ARN environment variable is required")
    
    # Initialize AWS clients
    s3_client = boto3.client('s3', region_name=region)
    
    # List all images
    image_keys = list_images_from_s3(bucket, prefix)
    
    # Limit to specified number if provided
    if limit:
        image_keys = image_keys[:limit]
        logger.info(f"Processing limited to {limit} images")
    
    # Statistics
    processed_count = 0
    error_count = 0
    
    # Process each image
    for i, key in enumerate(image_keys):
        try:
            logger.info(f"Processing image {i+1}/{len(image_keys)}: {key}")
            
            # Download image
            response = s3_client.get_object(Bucket=bucket, Key=key)
            image_bytes = response['Body'].read()
            
            # Generate Nova embedding
            try:
                nova_embedding = generate_nova_embedding(image_bytes, nova_model_id)
                
                # Store Nova embedding
                nova_metadata = {
                    "model": "nova",
                    "s3_path": f"s3://{bucket}/{key}",
                    "image_name": os.path.basename(key),
                    "timestamp": datetime.utcnow().isoformat() + "Z"
                }
                store_embedding_in_vector_store(nova_embedding, nova_metadata, vector_index_arn, model="nova")
                logger.info(f"Successfully stored Nova embedding for {key}")
            except Exception as e:
                error_count += 1
                logger.error(f"Failed to generate/store Nova embedding for {key}: {e}")
            
            # Generate Titan embedding
            try:
                titan_embedding = generate_titan_embedding(image_bytes, titan_model_id)
                
                # Store Titan embedding
                titan_metadata = {
                    "model": "titan",
                    "s3_path": f"s3://{bucket}/{key}",
                    "image_name": os.path.basename(key),
                    "timestamp": datetime.utcnow().isoformat() + "Z"
                }
                store_embedding_in_vector_store(titan_embedding, titan_metadata, vector_index_arn, model="titan")
                logger.info(f"Successfully stored Titan embedding for {key}")
            except Exception as e:
                error_count += 1
                logger.error(f"Failed to generate/store Titan embedding for {key}: {e}")
                logger.info("Continuing with next image...")
            
            processed_count += 1
            
        except Exception as e:
            error_count += 1
            logger.error(f"Failed to process image {key}: {e}")
            # Continue with next image
    
    logger.info(f"Completed processing all images. Successfully processed: {processed_count}, Errors: {error_count}")
    logger.info("Note: Some errors may be expected if certain models are not available in your region/account.")
    logger.info("The application will still work with whichever embeddings were successfully generated.")

if __name__ == "__main__":
    import sys
    # Process first 100 images by default, or use command line argument
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    process_all_images(limit=limit)