import os
import sys

# Add the parent directory to the Python path so we can import from src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from qdrant_client import QdrantClient
from src.config.settings import settings

def debug_qdrant():
    """
    Debug script to check Qdrant client methods
    """
    print("Checking Qdrant client methods...")
    
    # Create a client instance
    client = QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
        https=True
    )
    
    # Get all methods and attributes
    all_attrs = dir(client)
    public_attrs = [attr for attr in all_attrs if not attr.startswith('_')]
    
    print("All public methods and attributes:")
    for attr in sorted(public_attrs):
        print(f"  {attr}")
    
    # Filter for search-related methods
    search_methods = [attr for attr in public_attrs if 'search' in attr.lower() or 'query' in attr.lower()]
    print(f"\nSearch/query related methods: {search_methods}")
    
    # Try to get the class definition to understand the version
    print(f"\nQdrantClient class: {client.__class__}")
    print(f"Module: {client.__class__.__module__}")
    
    # Check qdrant_client version
    try:
        import qdrant_client
        print(f"Qdrant client version: {qdrant_client.__version__}")
    except AttributeError:
        print("Could not determine qdrant client version")

if __name__ == "__main__":
    debug_qdrant()