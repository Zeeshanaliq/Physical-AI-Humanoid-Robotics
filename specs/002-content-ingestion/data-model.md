# Data Model: Content Ingestion Pipeline

## Text Chunk Entity
- **id**: string (SHA256 hash of content for deterministic ID)
- **content**: string (the actual text content of the chunk)
- **url**: string (source URL of the content)
- **title**: string (page title from HTML)
- **section**: string (section name if applicable)
- **chunk_index**: integer (position of this chunk within the original document)
- **created_at**: timestamp (when the chunk was created)
- **embedding**: array<float> (the vector representation of the content)

## Validation Rules
- **content**: Must not be empty, maximum length appropriate for embedding model
- **url**: Must be a valid URL format
- **chunk_index**: Must be non-negative integer
- **embedding**: Must have consistent dimensions based on the embedding model used (1024 for Cohere embed-multilingual-v3.0)

## Relationships
- Each Text Chunk maps to exactly one embedding vector in Qdrant
- Multiple chunks can originate from the same URL but have different chunk_index values

## State Transitions
- **PENDING**: Chunk extracted but not yet embedded
- **EMBEDDED**: Chunk has embedding generated but not yet stored
- **STORED**: Chunk and embedding successfully stored in Qdrant
- **FAILED**: Chunk processing failed at some stage with error details