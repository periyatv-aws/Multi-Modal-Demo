#!/usr/bin/env python3
"""
Simple test to query vectors with different approaches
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

# Generate a query embedding
test_query = "dog"
print(f"Generating embedding for: '{test_query}'")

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

print(f"Generated embedding with {len(query_embedding)} dimensions\n")

# Try querying with different topK values
for topK in [100, 50, 10, 5]:
    print(f"Querying with topK={topK}...")
    try:
        response = s3vectors_client.query_vectors(
            vectorBucketName=bucket_name,
            indexName="nova-multimodal-index",
            queryVector={"float32": query_embedding},
            topK=topK
        )
        
        matches = response.get('Matches', [])
        print(f"  Found {len(matches)} matches")
        
        if matches:
            print(f"  Top match similarity: {matches[0].get('Similarity', 0):.4f}")
            metadata = matches[0].get('VectorMetadata', {})
            print(f"  Top match image: {metadata.get('image_name', 'unknown')}")
        print()
        
    except Exception as e:
        print(f"  Error: {e}\n")
