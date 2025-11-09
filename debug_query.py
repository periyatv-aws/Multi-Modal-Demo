#!/usr/bin/env python3
"""
Debug script to understand why queries return 0 matches
"""

import boto3
import os
from dotenv import load_dotenv
import json

load_dotenv()

region = os.getenv('AWS_REGION', 'us-east-1')
vector_index_arn = os.getenv('VECTOR_INDEX_ARN')
nova_model_id = 'amazon.nova-2-multimodal-embeddings-v1:0'

# Parse ARN
arn_parts = vector_index_arn.split(':')
bucket_name = arn_parts[5].split('/')[1]

s3vectors_client = boto3.client('s3vectors', region_name=region)
bedrock_client = boto3.client('bedrock-runtime', region_name=region)

print("=== Debugging S3 Vector Search ===\n")

# Step 1: Check how many vectors are in the index
print("1. Checking vector count...")
try:
    response = s3vectors_client.list_vectors(
        vectorBucketName=bucket_name,
        indexName="nova-multimodal-index",
        maxResults=30
    )
    vectors = response.get('vectors', [])
    print(f"   Found {len(vectors)} vectors in nova-multimodal-index")
    
    # Get one vector to check its structure
    if vectors:
        first_vector_key = vectors[0].get('key')
        print(f"   Sample vector key: {first_vector_key}")
        
        # Try to get the vector details
        vector_response = s3vectors_client.get_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            keys=[first_vector_key]
        )
        print(f"   Vector details: {json.dumps(vector_response, indent=2, default=str)}")
except Exception as e:
    print(f"   Error: {e}")

# Step 2: Generate a query embedding
print("\n2. Generating query embedding...")
test_query = "dog"
try:
    nova_request = {
        "taskType": "SINGLE_EMBEDDING",
        "singleEmbeddingParams": {
            "embeddingPurpose": "GENERIC_RETRIEVAL",
            "embeddingDimension": 1024,
            "text": {"truncationMode": "END", "value": test_query}
        }
    }
    
    response = bedrock_client.invoke_model(
        modelId=nova_model_id,
        body=json.dumps(nova_request)
    )
    
    response_body = json.loads(response['body'].read())
    query_embedding = response_body["embeddings"][0]["embedding"]
    print(f"   Generated embedding with {len(query_embedding)} dimensions")
    print(f"   First 5 values: {query_embedding[:5]}")
except Exception as e:
    print(f"   Error: {e}")
    query_embedding = None

# Step 3: Try different query approaches
if query_embedding:
    print("\n3. Testing different query approaches...")
    
    # Approach 1: Basic query
    print("\n   a) Basic query with topK=10")
    try:
        response = s3vectors_client.query_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            queryVector={"float32": query_embedding},
            topK=10
        )
        matches = response.get('Matches', [])
        print(f"      Result: {len(matches)} matches")
        if matches:
            print(f"      Top match similarity: {matches[0].get('Similarity', 0):.4f}")
    except Exception as e:
        print(f"      Error: {e}")
    
    # Approach 2: Query with topK=30 (max)
    print("\n   b) Query with topK=30 (maximum)")
    try:
        response = s3vectors_client.query_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            queryVector={"float32": query_embedding},
            topK=30
        )
        matches = response.get('Matches', [])
        print(f"      Result: {len(matches)} matches")
        if matches:
            print(f"      Top match similarity: {matches[0].get('Similarity', 0):.4f}")
    except Exception as e:
        print(f"      Error: {e}")
    
    # Approach 3: Check response structure
    print("\n   c) Full response structure")
    try:
        response = s3vectors_client.query_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            queryVector={"float32": query_embedding},
            topK=5
        )
        print(f"      Response keys: {response.keys()}")
        print(f"      Full response: {json.dumps(response, indent=2, default=str)}")
    except Exception as e:
        print(f"      Error: {e}")

print("\n=== Debug Complete ===")
