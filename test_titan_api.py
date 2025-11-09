#!/usr/bin/env python3
"""
Test Amazon Titan Multimodal Embeddings API
"""

import boto3
import json
import base64
from dotenv import load_dotenv

load_dotenv()

bedrock_client = boto3.client('bedrock-runtime', region_name='us-east-1')
s3_client = boto3.client('s3', region_name='us-east-1')

# Download a test image
bucket = 'multi-modal-nova-demo'
key = 'image/000411001ff7dd4f.jpg'

print(f"Downloading test image: {key}")
response = s3_client.get_object(Bucket=bucket, Key=key)
image_bytes = response['Body'].read()
image_base64 = base64.b64encode(image_bytes).decode('utf-8')

print(f"Image size: {len(image_bytes)} bytes")

# Test Titan Multimodal Embeddings G1
print("\n" + "="*60)
print("Testing: Amazon Titan Multimodal Embeddings G1")
print("="*60)

titan_model_id = 'amazon.titan-embed-image-v1'

# Test with image only
test_body = {
    "inputImage": image_base64
}

print(f"Request: inputImage only")

try:
    response = bedrock_client.invoke_model(
        modelId=titan_model_id,
        body=json.dumps(test_body),
        contentType='application/json',
        accept='application/json'
    )
    
    response_body = json.loads(response['body'].read())
    embedding = response_body.get('embedding')
    
    if embedding:
        print(f"✅ SUCCESS! Got image embedding with {len(embedding)} dimensions")
        print(f"Embedding type: {type(embedding)}")
        print(f"First 5 values: {embedding[:5]}")
    else:
        print(f"❌ Unexpected response: {response_body}")
        
except Exception as e:
    print(f"❌ FAILED: {e}")

# Test with text query
print("\n" + "="*60)
print("Testing: Titan with text query")
print("="*60)

test_body_text = {
    "inputText": "a beautiful sunset over the ocean"
}

try:
    response = bedrock_client.invoke_model(
        modelId=titan_model_id,
        body=json.dumps(test_body_text),
        contentType='application/json',
        accept='application/json'
    )
    
    response_body = json.loads(response['body'].read())
    embedding = response_body.get('embedding')
    
    if embedding:
        print(f"✅ SUCCESS! Got text embedding with {len(embedding)} dimensions")
    else:
        print(f"❌ Unexpected response: {response_body}")
        
except Exception as e:
    print(f"❌ FAILED: {e}")

print("\n" + "="*60)
print("Testing complete")
