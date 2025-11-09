from flask import Blueprint, render_template, request, jsonify, current_app, send_file
import logging
import time
from flask_app.services.embedding_service import EmbeddingService
from flask_app.services.search_service import SearchService
import boto3
from io import BytesIO

bp = Blueprint('main', __name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@bp.route('/')
def index():
    """
    5.1 Implement main route
    Create / route to render index.html template
    Pass model information to template
    _Requirements: 1.1, 5.1_
    """
    # Pass model information to template
    model_info = {
        'nova_model_id': current_app.config.get('NOVA_MODEL_ID', 'amazon.nova-2-multimodal-embeddings-v1:0'),
        'titan_model_id': current_app.config.get('TITAN_MODEL_ID', 'amazon.titan-embed-image-v1')
    }
    
    return render_template('index.html', model_info=model_info)

@bp.route('/search', methods=['POST'])
def search():
    """
    5.2 Implement search endpoint
    Create /search POST route to handle search requests
    Validate query parameter (minimum 3 characters)
    Generate embeddings using EmbeddingService
    Execute parallel searches using SearchService
    Return JSON response with nova_results and nova_canvas_results
    Add processing time tracking
    _Requirements: 1.3, 1.5, 3.2, 4.3_
    """
    try:
        # Record start time for processing time tracking
        start_time = time.time()
        
        # Get query from request
        data = request.get_json()
        query = data.get('query', '').strip() if data else ''
        
        # Validate query parameter (minimum 3 characters)
        if len(query) < 3:
            return jsonify({'error': 'Query must be at least 3 characters long'}), 400
        
        # Initialize services
        embedding_service = EmbeddingService()
        search_service = SearchService()
        
        # Generate embeddings using EmbeddingService
        nova_embedding, titan_embedding = embedding_service.generate_both_embeddings(query)
        
        # Execute parallel searches using SearchService
        max_results = current_app.config.get('MAX_RESULTS', 10)
        
        nova_results = search_service.search_nova_vectors(nova_embedding, max_results)
        titan_results = search_service.search_titan_vectors(titan_embedding, max_results)
        
        # Add thumbnail URLs to results
        for result in nova_results:
            result.thumbnail_url = search_service.get_image_url(result.s3_path)
            
        for result in titan_results:
            result.thumbnail_url = search_service.get_image_url(result.s3_path)
        
        # Calculate processing time
        processing_time = round((time.time() - start_time) * 1000)  # Convert to milliseconds
        
        # Format results for JSON response
        formatted_nova_results = [
            {
                's3_path': result.s3_path,
                'image_name': result.image_name,
                'similarity_score': result.similarity_score,
                'thumbnail_url': result.thumbnail_url,
                'model': result.model
            }
            for result in nova_results
        ]
        
        formatted_titan_results = [
            {
                's3_path': result.s3_path,
                'image_name': result.image_name,
                'similarity_score': result.similarity_score,
                'thumbnail_url': result.thumbnail_url,
                'model': result.model
            }
            for result in titan_results
        ]
        
        # Return JSON response with nova_results and titan_results
        response_data = {
            'nova_results': formatted_nova_results,
            'titan_results': formatted_titan_results,
            'query': query,
            'processing_time_ms': processing_time
        }
        
        logger.info(f"Search completed for query '{query}' in {processing_time}ms")
        return jsonify(response_data)
        
    except ValueError as ve:
        # Handle validation errors
        logger.warning(f"Validation error for query: {str(ve)}")
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        # Handle service errors
        logger.error(f"Search failed: {str(e)}")
        return jsonify({'error': 'Search failed. Please try again.'}), 500

@bp.route('/image/<path:s3_path>')
def get_image(s3_path):
    """
    5.3 Implement image proxy route
    Create /image/<path:s3_path> route to proxy S3 images
    Fetch image from S3 and return as response
    Handle missing images with placeholder
    _Requirements: 3.5_
    """
    try:
        # Initialize S3 client
        s3_client = boto3.client('s3', region_name=current_app.config['AWS_REGION'])
        
        # Reconstruct full S3 path
        full_s3_path = f"s3://{s3_path}"
        
        # Parse bucket and key from S3 path
        if not full_s3_path.startswith('s3://'):
            logger.warning(f"Invalid S3 path format: {full_s3_path}")
            return send_file('static/images/placeholder.png', mimetype='image/png')
        
        # Extract bucket and key from S3 path
        s3_path_parts = full_s3_path[5:].split('/', 1)  # Remove 's3://' prefix
        bucket = s3_path_parts[0]
        key = s3_path_parts[1] if len(s3_path_parts) > 1 else ''
        
        if not bucket or not key:
            logger.warning(f"Invalid S3 path components: bucket={bucket}, key={key}")
            return send_file('static/images/placeholder.png', mimetype='image/png')
        
        # Fetch image from S3
        response = s3_client.get_object(Bucket=bucket, Key=key)
        image_data = response['Body'].read()
        
        # Determine content type
        content_type = response.get('ContentType', 'image/jpeg')
        
        # Return image as response
        return send_file(BytesIO(image_data), mimetype=content_type)
        
    except Exception as e:
        # Handle missing images with placeholder
        logger.warning(f"Failed to fetch image from S3: {str(e)}")
        return send_file('static/images/placeholder.png', mimetype='image/png')