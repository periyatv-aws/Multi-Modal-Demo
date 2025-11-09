#!/usr/bin/env python3
"""
Test if metadata is returned by get_vectors
"""

import boto3
import os
from dotenv import load_dotenv
import json

load_dotenv()

region = os.getenv('AWS_REGION', 'us-east-1')
vector_index_arn = os.getenv('VECTOR_INDEX_ARN')

# Parse ARN
arn_parts = vector_index_arn.split(':')
bucket_name = arn_parts[5].split('/')[1]

s3vectors_client = boto3.client('s3vectors', region_name=region)

# List some vectors
response = s3vectors_client.list_vectors(
    vectorBucketName=bucket_name,
    indexName="nova-multimodal-index",
    maxResults=5
)

vectors = response.get('vectors', [])
print(f"Found {len(vectors)} vectors\n")

if vectors:
    # Get details for first vector
    vector_key = vectors[0].get('key')
    print(f"Getting details for vector: {vector_key}\n")
    
    # Try get_vectors with returnMetadata parameter
    try:
        response = s3vectors_client.get_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            keys=[vector_key],
            returnMetadata=True
        )
        print("Response with returnMetadata=True:")
        print(json.dumps(response, indent=2, default=str))
    except Exception as e:
        print(f"Error with returnMetadata: {e}")
    
    print("\n" + "="*60 + "\n")
    
    # Try without includeMetadata
    try:
        response = s3vectors_client.get_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            keys=[vector_key]
        )
        print("Response without includeMetadata:")
        print(json.dumps(response, indent=2, default=str))
    except Exception as e:
        print(f"Error: {e}")
