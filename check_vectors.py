#!/usr/bin/env python3
"""
Check if vectors are actually stored in the indexes
"""

import boto3
import os
from dotenv import load_dotenv
import json

load_dotenv()

region = os.getenv('AWS_REGION', 'us-east-1')
vector_index_arn = os.getenv('VECTOR_INDEX_ARN')

# Parse ARN to get bucket name
arn_parts = vector_index_arn.split(':')
bucket_part = arn_parts[5]
bucket_name = bucket_part.split('/')[1]

s3vectors_client = boto3.client('s3vectors', region_name=region)

print("Checking vector counts in indexes...\n")

for index_name in ["nova-multimodal-index", "titan-multimodal-index"]:
    print(f"Index: {index_name}")
    
    try:
        # Describe the index to get details
        response = s3vectors_client.describe_index(
            vectorBucketName=bucket_name,
            indexName=index_name
        )
        
        print(f"  Status: {response.get('status', 'unknown')}")
        print(f"  Details: {json.dumps(response, indent=2, default=str)}")
        
    except Exception as e:
        print(f"  Error: {e}")
    
    print()
