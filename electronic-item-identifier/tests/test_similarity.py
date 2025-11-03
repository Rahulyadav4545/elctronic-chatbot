import pytest
import numpy as np
from utils.embeddings import find_similar_items

# Mock catalog and embeddings for testing
@pytest.fixture
def mock_catalog():
    return [
        {"name": "Laptop", "description": "15 inch laptop with 8GB RAM", "shop": "Test Shop"},
        {"name": "Phone", "description": "Smartphone with 128GB storage", "shop": "Test Shop"},
        {"name": "Mouse", "description": "Wireless computer mouse", "shop": "Test Shop"}
    ]

@pytest.fixture
def mock_embeddings():
    # Simple mock embeddings (3 items with 5 dimensions)
    return np.array([
        [0.9, 0.1, 0.1, 0.1, 0.1],  # Item 1
        [0.1, 0.9, 0.1, 0.1, 0.1],  # Item 2
        [0.1, 0.1, 0.9, 0.1, 0.1]   # Item 3
    ], dtype='float32')

def test_find_similar_items(mock_catalog, mock_embeddings, monkeypatch):
    # Mock the global catalog_embeddings
    monkeypatch.setattr('utils.embeddings.catalog_embeddings', mock_embeddings)
    
    # Test query similar to first item
    query = np.array([0.8, 0.2, 0.1, 0.1, 0.1], dtype='float32')
    results = find_similar_items(query, mock_catalog, top_k=2)
    
    # Should return the first item as top result
    assert len(results) > 0
    assert results[0]['name'] == "Laptop"
    assert results[0]['score'] > 0.8  # High similarity expected
