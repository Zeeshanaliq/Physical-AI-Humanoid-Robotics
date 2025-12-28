# Configuration Contract: Content Ingestion Pipeline

## Environment Variables Contract

### Required Variables
- `COHERE_API_KEY`: API key for Cohere embedding service
  - Type: string
  - Format: Valid API key format
  - Purpose: Authentication for Cohere embedding API
  - Security: Must be kept secret

- `QDRANT_URL`: URL for Qdrant Cloud instance
  - Type: string
  - Format: Valid URL with protocol (https://)
  - Purpose: Connection endpoint for vector database
  - Validation: Must be reachable

- `QDRANT_API_KEY`: API key for Qdrant Cloud
  - Type: string
  - Format: Valid API key format
  - Purpose: Authentication for Qdrant database
  - Security: Must be kept secret

- `BOOK_SITE_URL`: URL of the book website to crawl
  - Type: string
  - Format: Valid URL with protocol (https://)
  - Purpose: Base URL for content extraction
  - Default: https://physical-ai-humanoid-robotics-by-ze.vercel.app/

### Optional Variables
- `CHUNK_SIZE`: Size of text chunks in tokens
  - Type: integer
  - Default: 512
  - Range: 128-1024
  - Purpose: Defines maximum size of text chunks

- `CHUNK_OVERLAP`: Overlap between chunks in tokens
  - Type: integer
  - Default: 80 (20% of chunk size)
  - Range: 0-200
  - Purpose: Ensures context continuity between chunks

- `EMBEDDING_MODEL`: Cohere embedding model to use
  - Type: string
  - Default: embed-multilingual-v3.0
  - Purpose: Specifies which embedding model to use