#!/usr/bin/env python3
"""
Script to delete existing S3 Vector Store indexes to start fresh.
"""

import boto3
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def delete_indexes():
    """Delete all existing indexes in the vector store bucket."""
    
    region = os.getenv('AWS_REGION', 'us-east-1')
    vector_index_arn = os.getenv('VECTOR_INDEX_ARN')
    
    if not vector_index_arn:
        raise ValueError("VECTOR_INDEX_ARN environment variable is required")
    
    # Parse ARN to get bucket name
    arn_parts = vector_index_arn.split(':')
    if len(arn_parts) >= 6:
        bucket_part = arn_parts[5]
        parts = bucket_part.split('/')
        if len(parts) >= 2:
            bucket_name = parts[1]
        else:
            raise ValueError(f"Invalid ARN format: {vector_index_arn}")
    else:
        raise ValueError(f"Invalid ARN format: {vector_index_arn}")
    
    # Initialize S3 Vectors client
    s3vectors_client = boto3.client('s3vectors', region_name=region)
    
    try:
        # List all indexes
        response = s3vectors_client.list_indexes(vectorBucketName=bucket_name)
        indexes = response.get('indexes', [])
        
        if not indexes:
            logger.info(f"No indexes found in bucket {bucket_name}")
            return
        
        logger.info(f"Found {len(indexes)} indexes to delete")
        
        # Delete each index
        for index in indexes:
            index_name = index['indexName']
            try:
                logger.info(f"Deleting index: {index_name}")
                s3vectors_client.delete_index(
                    vectorBucketName=bucket_name,
                    indexName=index_name
                )
                logger.info(f"Successfully deleted index: {index_name}")
            except Exception as e:
                logger.error(f"Failed to delete index {index_name}: {e}")
        
        logger.info("Index deletion complete")
        
    except Exception as e:
        logger.error(f"Error listing indexes: {e}")
        raise

if __name__ == "__main__":
    delete_indexes()
