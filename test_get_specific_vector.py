#!/usr/bin/env python3
"""
Get a specific vector to see its full details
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

# List vectors to get a key
response = s3vectors_client.list_vectors(
    vectorBucketName=bucket_name,
    indexName="nova-multimodal-index",
    maxResults=1
)

vectors = response.get('vectors', [])
if vectors:
    vector_key = vectors[0].get('key')
    print(f"Getting details for vector: {vector_key}\n")
    
    # Get the full vector details
    try:
        response = s3vectors_client.get_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            keys=[vector_key]
        )
        
        print("Full vector details:")
        print(json.dumps(response, indent=2, default=str))
        
    except Exception as e:
        print(f"Error: {e}")
else:
    print("No vectors found")
