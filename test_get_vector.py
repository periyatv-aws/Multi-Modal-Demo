#!/usr/bin/env python3
"""
Test if we can list vectors from the indexes
"""

import boto3
import os
from dotenv import load_dotenv

load_dotenv()

region = os.getenv('AWS_REGION', 'us-east-1')
vector_index_arn = os.getenv('VECTOR_INDEX_ARN')

# Parse ARN
arn_parts = vector_index_arn.split(':')
bucket_name = arn_parts[5].split('/')[1]

s3vectors_client = boto3.client('s3vectors', region_name=region)

for index_name in ["nova-multimodal-index", "titan-multimodal-index"]:
    print(f"\n=== Listing vectors in {index_name} ===")
    try:
        response = s3vectors_client.list_vectors(
            vectorBucketName=bucket_name,
            indexName=index_name,
            maxResults=10
        )
        
        vectors = response.get('vectors', [])
        print(f"Found {len(vectors)} vectors (showing first 10)")
        
        for i, vector in enumerate(vectors[:5], 1):
            print(f"  {i}. Key: {vector.get('key', 'unknown')}")
            metadata = vector.get('metadata', {})
            print(f"     Image: {metadata.get('image_name', 'unknown')}")
        
    except Exception as e:
        print(f"Error: {e}")
