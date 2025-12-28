# Quickstart: Content Ingestion Pipeline

## Prerequisites
- Python 3.11+
- pip package manager
- Access to Cohere API
- Access to Qdrant Cloud instance

## Setup

1. **Create backend directory and initialize Python project:**
   ```bash
   mkdir backend
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install requests beautifulsoup4 cohere qdrant-client python-dotenv
   ```

3. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

4. **Configure environment variables:**
   ```env
   COHERE_API_KEY=your_cohere_api_key_here
   QDRANT_URL=your_qdrant_cloud_url
   QDRANT_API_KEY=your_qdrant_api_key
   BOOK_SITE_URL=https://physical-ai-humanoid-robotics-by-ze.vercel.app/
   ```

## Usage

1. **Run the ingestion pipeline:**
   ```bash
   python main.py
   ```

2. **The pipeline will:**
   - Discover all URLs from the book website
   - Extract clean text content from each page
   - Chunk the content with consistent parameters
   - Generate embeddings using Cohere
   - Store embeddings and metadata in Qdrant

## Configuration

- **Chunk size**: 512 tokens (approximately 384-400 words)
- **Overlap**: 20% (approximately 80 words)
- **Embedding model**: Cohere embed-multilingual-v3.0 (1024 dimensions)
- **Similarity metric**: Cosine
- **Collection name**: rag_embedding

## Verification

After running the pipeline:
- Check Qdrant for the `rag_embedding` collection
- Verify vector count matches expected number of chunks
- Test similarity search with a sample query