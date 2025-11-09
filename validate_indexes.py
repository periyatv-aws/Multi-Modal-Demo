#!/usr/bin/env python3
"""
Script to validate that S3 Vector Store indexes are queriable with real search queries.
"""

import boto3
import os
from dotenv import load_dotenv
import json

load_dotenv()

region = os.getenv('AWS_REGION', 'us-east-1')
vector_index_arn = os.getenv('VECTOR_INDEX_ARN')
nova_model_id = os.getenv('NOVA_MODEL_ID', 'amazon.nova-2-multimodal-embeddings-v1:0')
titan_model_id = os.getenv('TITAN_MODEL_ID', 'amazon.titan-embed-image-v1')

if not vector_index_arn:
    print("ERROR: VECTOR_INDEX_ARN not set")
    exit(1)

# Parse ARN to get bucket name
arn_parts = vector_index_arn.split(':')
bucket_part = arn_parts[5]
bucket_name = bucket_part.split('/')[1]

print(f"Bucket: {bucket_name}")
print(f"Region: {region}")

# Initialize clients
s3vectors_client = boto3.client('s3vectors', region_name=region)
bedrock_client = boto3.client('bedrock-runtime', region_name=region)

# List indexes
print("\n=== Listing Indexes ===")
try:
    response = s3vectors_client.list_indexes(vectorBucketName=bucket_name)
    indexes = response.get('indexes', [])
    print(f"Found {len(indexes)} indexes:")
    for idx in indexes:
        print(f"  - {idx['indexName']}")
except Exception as e:
    print(f"ERROR listing indexes: {e}")
    exit(1)

# Test with a real text query
test_query = "a person walking a dog"
print(f"\n=== Testing Search with Query: '{test_query}' ===")

# Generate Nova embedding for the query
print("\n1. Generating Nova embedding...")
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
    nova_embedding = response_body["embeddings"][0]["embedding"]
    print(f"   ✅ Generated Nova embedding ({len(nova_embedding)} dimensions)")
except Exception as e:
    print(f"   ❌ Failed to generate Nova embedding: {e}")
    nova_embedding = None

# Generate Titan embedding for the query
print("\n2. Generating Titan embedding...")
try:
    titan_request = {
        "inputText": test_query
    }
    
    response = bedrock_client.invoke_model(
        modelId=titan_model_id,
        body=json.dumps(titan_request)
    )
    
    response_body = json.loads(response['body'].read())
    titan_embedding = response_body.get('embedding')
    print(f"   ✅ Generated Titan embedding ({len(titan_embedding)} dimensions)")
except Exception as e:
    print(f"   ❌ Failed to generate Titan embedding: {e}")
    titan_embedding = None

# Query Nova index
if nova_embedding:
    print("\n3. Querying nova-multimodal-index...")
    try:
        response = s3vectors_client.query_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            queryVector={"float32": nova_embedding},
            topK=5
        )
        
        matches = response.get('Matches', [])
        print(f"   ✅ Found {len(matches)} matches")
        
        if matches:
            for i, match in enumerate(matches[:3], 1):
                metadata = match.get('VectorMetadata', {})
                similarity = match.get('Similarity', 0)
                image_name = metadata.get('image_name', 'unknown')
                print(f"      {i}. {image_name} (similarity: {similarity:.4f})")
        
    except Exception as e:
        print(f"   ❌ Query failed: {e}")

# Query Titan index
if titan_embedding:
    print("\n4. Querying titan-multimodal-index...")
    try:
        response = s3vectors_client.query_vectors(
            vectorBucketName=bucket_name,
            indexName="titan-multimodal-index",
            queryVector={"float32": titan_embedding},
            topK=5
        )
        
        matches = response.get('Matches', [])
        print(f"   ✅ Found {len(matches)} matches")
        
        if matches:
            for i, match in enumerate(matches[:3], 1):
                metadata = match.get('VectorMetadata', {})
                similarity = match.get('Similarity', 0)
                image_name = metadata.get('image_name', 'unknown')
                print(f"      {i}. {image_name} (similarity: {similarity:.4f})")
        
    except Exception as e:
        print(f"   ❌ Query failed: {e}")

print("\n=== Validation Complete ===")
