# Multimodal Embedding Comparison Demo

A web-based application that compares Amazon Nova Multimodal and Amazon Titan Multimodal G1 embedding models side-by-side using semantic image search.

<img width="1169" height="878" alt="Screenshot 2025-11-09 at 21 47 24" src="https://github.com/user-attachments/assets/0a764cd9-bfbf-4099-91b8-1457478d5105" />


## Features

- 🔍 **Semantic Image Search** - Search images using natural language text queries
- 🎯 **Side-by-Side Comparison** - Compare results from Nova and Titan models simultaneously
- 📊 **Similarity Scoring** - View similarity scores for each result
- 🎨 **Modern UI** - Beautiful gradient design with smooth animations
- ⚡ **Fast Search** - Powered by AWS S3 Vector Store for efficient similarity search
- 🖼️ **Image Preview** - Click any result to view full-size images

## Architecture

- **Backend**: Flask (Python 3.13)
- **Embedding Models**: 
  - Amazon Nova Multimodal (`amazon.nova-2-multimodal-embeddings-v1:0`)
  - Amazon Titan Multimodal G1 (`amazon.titan-embed-image-v1`)
- **Vector Store**: AWS S3 Vector Store
- **Frontend**: Vanilla JavaScript with modern CSS

## Prerequisites

- Python 3.13+
- AWS Account with access to:
  - Amazon Bedrock (Nova and Titan models)
  - S3 Vector Store
  - S3 bucket for images
- AWS credentials configured

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd multimodal-search-demo
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r flask_app/requirements.txt
   ```

4. **Configure environment variables**
   
   Create a `.env` file in the root directory:
   ```env
   AWS_REGION=us-east-1
   VECTOR_INDEX_ARN=arn:aws:s3vectors:us-east-1:YOUR_ACCOUNT:bucket/YOUR_BUCKET
   S3_IMAGE_BUCKET=your-image-bucket
   S3_IMAGE_PREFIX=image/
   NOVA_MODEL_ID=amazon.nova-2-multimodal-embeddings-v1:0
   TITAN_MODEL_ID=amazon.titan-embed-image-v1
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   ```

## Setup

### 1. Generate Embeddings

Before running the application, generate embeddings for your images:

```bash
# Generate embeddings for all images
python3 generate_embeddings.py

# Or limit to specific number of images
python3 generate_embeddings.py 100
```

This script will:
- Read images from your S3 bucket
- Generate embeddings using both Nova and Titan models
- Store embeddings in S3 Vector Store with metadata

### 2. Run the Application

```bash
python3 run.py
```

The application will be available at `http://localhost:5002`

## Usage

1. **Enter a search query** - Type a natural language description (e.g., "dog playing in park", "sunset over mountains")
2. **Click Search** - Results will appear in both panels
3. **Compare results** - See how Nova and Titan models rank images differently
4. **View images** - Click any thumbnail to see the full-size image

## Project Structure

```
.
├── flask_app/
│   ├── __init__.py
│   ├── app.py                 # Flask application factory
│   ├── routes.py              # API routes
│   ├── services/
│   │   ├── embedding_service.py   # Bedrock embedding generation
│   │   └── search_service.py      # S3 Vector Store queries
│   ├── templates/
│   │   └── index.html         # Main UI template
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css     # Modern styling
│   │   └── js/
│   │       └── search.js      # Client-side logic
│   └── requirements.txt       # Python dependencies
├── generate_embeddings.py     # Offline embedding generation
├── run.py                     # Application entry point
├── .env                       # Environment configuration
└── README.md
```

## API Endpoints

### `GET /`
Renders the main search interface

### `POST /search`
Performs semantic search across both models

**Request:**
```json
{
  "query": "dog playing in park"
}
```

**Response:**
```json
{
  "nova_results": [...],
  "titan_results": [...],
  "query": "dog playing in park",
  "processing_time_ms": 1234
}
```

### `GET /image/<path>`
Proxies S3 images to avoid CORS issues

## AWS Permissions Required

Your IAM role/user needs the following permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": [
        "arn:aws:bedrock:*::foundation-model/amazon.nova-2-multimodal-embeddings-v1:0",
        "arn:aws:bedrock:*::foundation-model/amazon.titan-embed-image-v1"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::your-image-bucket/*",
        "arn:aws:s3:::your-image-bucket"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3vectors:QueryVectors",
        "s3vectors:PutVectors",
        "s3vectors:GetVectors",
        "s3vectors:ListVectors",
        "s3vectors:CreateIndex",
        "s3vectors:ListIndexes"
      ],
      "Resource": "arn:aws:s3vectors:*:*:bucket/your-vector-bucket"
    }
  ]
}
```

## Configuration

### Embedding Generation
- Modify `generate_embeddings.py` to customize:
  - Batch size
  - Error handling
  - Metadata fields

### Search Parameters
- Adjust `MAX_RESULTS` in Flask config to change number of results
- Modify `topK` parameter in search service for different result counts

## Troubleshooting

### No search results
- Ensure embeddings have been generated (`python3 generate_embeddings.py`)
- Wait a few minutes for S3 Vector Store to index new vectors
- Check AWS credentials and permissions

### Images not loading
- Verify S3 bucket permissions
- Check CORS configuration on S3 bucket
- Ensure image paths in metadata are correct

### Slow searches
- Reduce `topK` parameter
- Optimize S3 Vector Store index configuration
- Consider caching frequently searched queries

## Performance

- **Embedding Generation**: ~2-3 seconds per image (both models)
- **Search Latency**: ~1-2 seconds for 10 results
- **Concurrent Users**: Supports multiple simultaneous searches

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Amazon Bedrock for embedding models
- AWS S3 Vector Store for efficient similarity search
- Flask framework for the web application

## Support

For issues and questions:
- Open an issue on GitHub
- Check AWS Bedrock documentation
- Review S3 Vector Store documentation

---

Built with ❤️ using Amazon Bedrock and AWS S3 Vector Store
