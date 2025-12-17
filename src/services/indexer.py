from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Any
from src.config.settings import settings
from src.services.embeddings import embedding_service
import logging


logger = logging.getLogger(__name__)


class IndexerService:
    def __init__(self):
        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
            https=True
        )
        self.collection_name = settings.vector_collection_name
    
    def create_collection(self):
        """
        Create the vector collection if it doesn't exist
        """
        try:
            # Check if collection exists
            self.client.get_collection(self.collection_name)
            logger.info(f"Collection {self.collection_name} already exists")
        except:
            # Create collection
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=384,  # Size for bge-small-en-v1.5 embeddings
                    distance=models.Distance.COSINE
                )
            )
            logger.info(f"Created collection {self.collection_name}")
    
    def index_textbook_content(self, chunks: List[Dict[str, Any]]):
        """
        Index textbook content chunks into Qdrant
        """
        self.create_collection()
        
        # Prepare points for insertion
        points = []
        for i, chunk in enumerate(chunks):
            text = chunk['text']
            metadata = {
                'chapter': chunk.get('chapter', ''),
                'lesson': chunk.get('lesson', ''),
                'section': chunk.get('section', ''),
                'url': chunk.get('url', ''),
                'original_text': text
            }
            
            # Generate embedding
            embedding = embedding_service.generate_embedding(text)
            
            # Create point
            point = models.PointStruct(
                id=i,
                vector=embedding,
                payload=metadata
            )
            points.append(point)
        
        # Upload points to Qdrant
        self.client.upload_points(
            collection_name=self.collection_name,
            points=points
        )
        
        logger.info(f"Indexed {len(points)} chunks into {self.collection_name}")
    
    def search_relevant_content(self, query: str, top_k: int = settings.num_relevant_chunks) -> List[Dict[str, Any]]:
        """
        Search for relevant content based on the query
        """
        query_embedding = embedding_service.generate_embedding(query)

        # Check which query methods are available based on the debug output
        # The newer Qdrant client uses query_points or query instead of search
        if hasattr(self.client, 'query_points'):
            # Use query_points which is the newer API
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,  # Note: query instead of query_vector in newer versions
                limit=top_k
            )
        elif hasattr(self.client, 'query'):
            # Use query which is also available
            results = self.client.query(
                collection_name=self.collection_name,
                query=query_embedding,
                limit=top_k
            )
        else:
            # If no search method exists, let's see what's available
            available_methods = [method for method in dir(self.client) if 'search' in method.lower() or 'query' in method.lower()]
            if not available_methods:
                # List all public methods to help with debugging
                all_methods = [method for method in dir(self.client) if not method.startswith('_')]
                raise AttributeError(f"QdrantClient has no search/query method. Available methods: {all_methods[:10]}... Please check the qdrant-client version.")
            else:
                raise AttributeError(f"QdrantClient has no 'query_points' or 'query' method. Available search/query methods: {available_methods}. Please check the qdrant-client version.")

        # Format results
        formatted_results = []
        for result in results:
            # Handle different result structures depending on Qdrant client version
            if hasattr(result, 'payload'):
                # Newer versions with query_points
                payload = result.payload
                score = getattr(result, 'score', getattr(result, 'distance', 0))
            elif hasattr(result, 'payload_data'):
                # Some versions use payload_data
                payload = result.payload_data
                score = getattr(result, 'score', getattr(result, 'distance', 0))
            elif isinstance(result, dict):
                # Dictionary-based results
                payload = result.get('payload', {})
                score = result.get('score', result.get('distance', 0))
            elif hasattr(result, '__dict__'):
                # Object with attributes
                payload = getattr(result, 'payload', {})
                score = getattr(result, 'score', getattr(result, 'distance', 0))
            else:
                # Fallback
                payload = {}
                score = 0

            formatted_results.append({
                'text': payload.get('original_text', payload.get('text', '')),
                'chapter': str(payload.get('chapter', '0')),
                'lesson': str(payload.get('lesson', '0')),
                'section': payload.get('section', ''),
                'url': payload.get('url', ''),
                'score': score
            })

        return formatted_results


# Global indexer service instance
indexer_service = IndexerService()