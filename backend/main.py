"""
Content Ingestion Pipeline for RAG Chatbot

This script implements a complete pipeline that:
1. Discovers all URLs from a Docusaurus book website
2. Extracts clean text content from each page
3. Chunks the content with consistent parameters
4. Generates embeddings using Cohere
5. Stores embeddings and metadata in Qdrant
"""

import os
import hashlib
import requests
from bs4 import BeautifulSoup
import cohere
from qdrant_client import QdrantClient
from qdrant_client.http import models
import logging
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Tuple
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
BOOK_SITE_URL = os.getenv("BOOK_SITE_URL", "https://physical-ai-humanoid-robotics-by-ze.vercel.app/")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "512"))  # tokens (approximate)
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "80"))  # tokens (approximate)
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "embed-multilingual-v3.0")

class ContentIngestionPipeline:
    def __init__(self):
        self.cohere_client = cohere.Client(COHERE_API_KEY)
        self.qdrant_client = QdrantClient(
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY,
            prefer_grpc=False
        )

    def get_all_urls(self, base_url: str) -> List[str]:
        """
        Discover all URLs from the book website.
        Uses sitemap if available, otherwise performs limited crawling.
        """
        logger.info(f"Discovering URLs from {base_url}")

        # First try to get URLs from sitemap
        sitemap_url = urljoin(base_url, "sitemap.xml")
        urls = self._get_urls_from_sitemap(sitemap_url)

        if not urls:
            # Fallback to basic crawling
            urls = self._crawl_urls(base_url)

        logger.info(f"Discovered {len(urls)} URLs")
        return urls

    def _get_urls_from_sitemap(self, sitemap_url: str) -> List[str]:
        """Extract URLs from sitemap.xml"""
        try:
            response = requests.get(sitemap_url)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'xml')
                urls = []
                for loc in soup.find_all('loc'):
                    url = loc.text.strip()
                    if url.startswith(BOOK_SITE_URL) and url.endswith('.html'):
                        urls.append(url)
                return urls
        except Exception as e:
            logger.warning(f"Could not fetch sitemap: {e}")

        return []

    def _crawl_urls(self, base_url: str) -> List[str]:
        """Basic crawling to discover URLs (limited depth)"""
        urls = set()
        try:
            response = requests.get(base_url)
            soup = BeautifulSoup(response.content, 'html.parser')

            # Find all internal links
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(base_url, href)

                # Only include URLs from the same domain
                if urlparse(full_url).netloc == urlparse(base_url).netloc:
                    if full_url.endswith(('.html', '/')) and '#' not in full_url:
                        urls.add(full_url)

        except Exception as e:
            logger.error(f"Error during crawling: {e}")

        return list(urls)

    def extract_text_from_url(self, url: str) -> Tuple[str, str, str]:
        """
        Extract clean text content from a URL.
        Returns (content, title, section_name)
        """
        try:
            response = requests.get(url)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                element.decompose()

            # Try to extract main content (Docusaurus specific selectors)
            main_content = soup.find('main') or soup.find('article') or soup.find('div', class_='main')
            if main_content:
                text = main_content.get_text(separator='\\n', strip=True)
            else:
                text = soup.get_text(separator='\\n', strip=True)

            # Extract title
            title = soup.find('title')
            title = title.text.strip() if title else "Untitled"

            # Extract section if available
            section = soup.find('h1')
            section = section.text.strip() if section else title

            logger.info(f"Extracted {len(text)} characters from {url}")
            return text, title, section

        except Exception as e:
            logger.error(f"Error extracting text from {url}: {e}")
            return "", "Error", "Error"

    def chunk_text(self, text: str, chunk_size: int = 384, overlap: int = 80) -> List[Dict]:
        """
        Chunk text into consistent sizes with overlap.
        Uses character-based chunking as approximation for token-based chunking.
        """
        chunks = []
        start = 0

        # Convert token estimates to character counts (rough approximation: 1 token ~ 4 chars)
        chunk_chars = chunk_size * 4
        overlap_chars = overlap * 4

        while start < len(text):
            end = start + chunk_chars

            # If this is the last chunk, include all remaining text
            if end >= len(text):
                chunk_text = text[start:]
            else:
                # Try to break at sentence boundary
                chunk_text = text[start:end]

                # Find the last sentence boundary within the chunk
                last_period = chunk_text.rfind('. ')
                last_exclamation = chunk_text.rfind('! ')
                last_question = chunk_text.rfind('? ')

                break_point = max(last_period, last_exclamation, last_question)

                if break_point > chunk_chars // 2:  # Only break if not too close to start
                    chunk_text = chunk_text[:break_point + 1]
                    end = start + len(chunk_text)

            chunk_data = {
                'content': chunk_text,
                'start_pos': start,
                'end_pos': end
            }

            chunks.append(chunk_data)

            # Move start position by chunk size minus overlap
            start = end - overlap_chars if end < len(text) else len(text)

        logger.info(f"Text chunked into {len(chunks)} chunks")
        return chunks

    def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts using Cohere.
        """
        try:
            response = self.cohere_client.embed(
                texts=texts,
                model=EMBEDDING_MODEL,
                input_type="search_document"
            )

            embeddings = [embedding for embedding in response.embeddings]
            logger.info(f"Generated embeddings for {len(texts)} text chunks")
            return embeddings

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return []

    def create_collection(self, collection_name: str = "rag_embedding"):
        """
        Create Qdrant collection with appropriate vector parameters.
        """
        try:
            # Check if collection already exists
            collections = self.qdrant_client.get_collections()
            collection_exists = any(col.name == collection_name for col in collections.collections)

            if collection_exists:
                logger.info(f"Collection {collection_name} already exists")
                return

            # Create new collection with cosine similarity
            self.qdrant_client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=1024,  # Cohere embed-multilingual-v3.0 produces 1024-dim vectors
                    distance=models.Distance.COSINE
                )
            )

            logger.info(f"Created collection {collection_name} with cosine distance")

        except Exception as e:
            logger.error(f"Error creating collection: {e}")

    def save_chunk_to_qdrant(self, chunk_data: Dict, embedding: List[float], collection_name: str = "rag_embedding"):
        """
        Save a single chunk with its embedding to Qdrant.
        Uses content hash as deterministic ID to ensure idempotency.
        """
        try:
            # Create deterministic ID using SHA256 of content
            content_hash = hashlib.sha256(chunk_data['content'].encode()).hexdigest()

            # Prepare payload with metadata
            payload = {
                'url': chunk_data['url'],
                'title': chunk_data['title'],
                'section': chunk_data['section'],
                'chunk_index': chunk_data['chunk_index'],
                'created_at': time.time()
            }

            # Upsert the point to Qdrant
            self.qdrant_client.upsert(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=content_hash,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )

            logger.debug(f"Saved chunk to Qdrant with ID: {content_hash[:8]}...")

        except Exception as e:
            logger.error(f"Error saving chunk to Qdrant: {e}")

    def run_pipeline(self):
        """
        Execute the full content ingestion pipeline.
        """
        logger.info("Starting content ingestion pipeline")

        # Step 1: Discover URLs
        urls = self.get_all_urls(BOOK_SITE_URL)
        if not urls:
            logger.error("No URLs discovered, stopping pipeline")
            return

        # Step 2: Create Qdrant collection
        self.create_collection("rag_embedding")

        total_chunks = 0
        processed_urls = 0

        # Step 3: Process each URL
        for i, url in enumerate(urls):
            logger.info(f"Processing URL {i+1}/{len(urls)}: {url}")

            # Extract content
            content, title, section = self.extract_text_from_url(url)
            if not content:
                logger.warning(f"No content extracted from {url}, skipping")
                continue

            # Chunk content
            chunks = self.chunk_text(content)

            # Process each chunk
            for j, chunk in enumerate(chunks):
                # Add metadata to chunk
                chunk_with_meta = {
                    'content': chunk['content'],
                    'url': url,
                    'title': title,
                    'section': section,
                    'chunk_index': j
                }

                # Generate embedding
                embedding = self.embed([chunk['content']])
                if not embedding or len(embedding) == 0:
                    logger.error(f"Failed to generate embedding for chunk {j} of {url}")
                    continue

                # Save to Qdrant
                self.save_chunk_to_qdrant(chunk_with_meta, embedding[0])
                total_chunks += 1

            processed_urls += 1

        logger.info(f"Pipeline completed. Processed {processed_urls}/{len(urls)} URLs, {total_chunks} chunks total")

        # Validation: Check vector count in Qdrant
        collection_info = self.qdrant_client.get_collection("rag_embedding")
        logger.info(f"Qdrant collection 'rag_embedding' now contains {collection_info.points_count} vectors")


def main():
    """
    Main function to execute the complete pipeline.
    """
    # Verify environment variables are set
    required_vars = ["COHERE_API_KEY", "QDRANT_URL", "QDRANT_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        logger.error(f"Missing required environment variables: {missing_vars}")
        logger.error("Please set them in your .env file")
        return

    # Initialize and run pipeline
    pipeline = ContentIngestionPipeline()
    pipeline.run_pipeline()


if __name__ == "__main__":
    main()