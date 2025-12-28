# Research: Content Ingestion Pipeline

## Decision: Chunk Size and Overlap Parameters
**Rationale**: For RAG systems, typical chunk sizes range from 256-512 tokens with 10-25% overlap to maintain context across chunks. For text content from documentation, 512 tokens (approximately 384-400 words) with 20% overlap (80 words) provides good balance between context preservation and retrieval efficiency.

**Alternatives considered**:
- Smaller chunks (128-256 tokens): Better precision but risk of context fragmentation
- Larger chunks (512+ tokens): More context but potential for irrelevant information in retrieval

## Decision: Cohere Embedding Model
**Rationale**: Cohere's embed-multilingual-v3.0 model offers good performance for technical documentation with 1024 dimensions. It handles various languages and technical content well. The v3 model is the latest generation with improved quality over previous versions.

**Alternatives considered**:
- embed-english-v3.0: Good for English-only content but less flexible
- embed-multilingual-light-v3.0: Faster/lighter but potentially lower quality for complex technical content

## Decision: Qdrant Similarity Metric
**Rationale**: Cosine similarity is the standard for embedding comparisons in RAG systems as it measures the angle between vectors rather than absolute distance, making it more suitable for high-dimensional embedding spaces.

**Alternatives considered**:
- Dot product: Similar to cosine but affected by vector magnitude
- Euclidean distance: Less suitable for high-dimensional spaces due to the curse of dimensionality

## Decision: Idempotent Upload Strategy
**Rationale**: Using content-based hashing (SHA256 of the text chunk) to generate deterministic IDs ensures that identical content always gets the same ID, preventing duplicates during re-runs. This approach is more reliable than timestamp-based IDs.

**Alternatives considered**:
- URL + chunk index combination: Could work but doesn't handle content changes
- UUID with metadata lookup: More complex and doesn't inherently prevent duplicates

## Decision: URL Discovery for Docusaurus
**Rationale**: Docusaurus sites typically have sitemaps at `/sitemap.xml` or can be crawled by starting from the homepage and following internal links. Using a sitemap approach is more reliable and efficient.

**Alternatives considered**:
- Manual URL list: Requires maintenance as content changes
- Recursive crawling: Could miss pages or hit rate limits

## Decision: HTML to Text Extraction
**Rationale**: Using BeautifulSoup with appropriate tag filtering (removing nav, scripts, styles) and text extraction preserves semantic structure while removing markup. Custom parsing can handle Docusaurus-specific elements.

**Alternatives considered**:
- Simple regex: Too fragile for complex HTML
- Readability library: More complex than needed for structured documentation