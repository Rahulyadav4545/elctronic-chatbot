import os
import json
import torch
import clip
import numpy as np
from PIL import Image
from sklearn.preprocessing import normalize
import pickle

# Global variables
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = None, None
catalog_embeddings = None
catalog_items = []

def load_clip_model():
    """Load CLIP model and preprocessing function"""
    global model, preprocess
    if model is None or preprocess is None:
        print(f"Loading CLIP model on {device}...")
        model, preprocess = clip.load("ViT-B/32", device=device)
        model.eval()
    return model, preprocess

def compute_text_embedding(text):
    """Compute CLIP text embedding for the given text"""
    model, _ = load_clip_model()
    with torch.no_grad():
        text_input = clip.tokenize([text]).to(device)
        text_features = model.encode_text(text_input)
        return text_features.cpu().numpy().astype('float32')[0]

def compute_image_embedding(image):
    """Compute CLIP image embedding for the given PIL image"""
    model, preprocess = load_clip_model()
    with torch.no_grad():
        image_input = preprocess(image).unsqueeze(0).to(device)
        image_features = model.encode_image(image_input)
        return image_features.cpu().numpy().astype('float32')[0]

def load_catalog(catalog_path):
    """Load catalog from JSON file"""
    global catalog_items
    with open(catalog_path, 'r') as f:
        catalog_items = json.load(f)
    return catalog_items

def find_similar_items(query_embedding, catalog, top_k=3, threshold=0.15):
    """Find most similar items to the query embedding"""
    global catalog_embeddings
    
    cache_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'embeddings_cache.pkl')
    catalog_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'catalog.json')

    # Load embeddings if not already loaded
    if catalog_embeddings is None:
        load_embeddings(cache_path, catalog_path)
    
    if catalog_embeddings is None or len(catalog_embeddings) != len(catalog):
        refresh_embeddings(catalog_path, cache_path)
    
    # Normalize query embedding
    query_embedding = normalize([query_embedding])[0]
    
    # Compute similarities
    similarities = np.dot(catalog_embeddings, query_embedding)
    
    # Get top-k matches
    top_indices = np.argsort(similarities)[::-1][:top_k]
    
    print(f"Top {top_k} similarities: {[float(similarities[idx]) for idx in top_indices]}")
    
    results = []
    for idx in top_indices:
        item = catalog[idx].copy()
        # Normalize score to 0-1 range (cosine similarity is between -1 and 1)
        raw_score = float(similarities[idx])
        item['score'] = max(0.0, min(1.0, (raw_score + 1) / 2))
        results.append(item)
        print(f"Added item: {item['name']} with raw score {raw_score:.3f}, normalized {item['score']:.3f}")
    
    return results

def add_item_to_catalog(item, catalog_path):
    """Add a new item to the catalog"""
    catalog = load_catalog(catalog_path)
    catalog.append(item)
    with open(catalog_path, 'w') as f:
        json.dump(catalog, f, indent=2)

def refresh_embeddings(catalog_path, cache_path):
    """Refresh the embeddings cache"""
    global catalog_embeddings, catalog_items
    
    print("Refreshing embeddings cache...")
    catalog = load_catalog(catalog_path)
    catalog_embeddings = []
    
    for item in catalog:
        # Use both name and description for better text representation
        text = f"{item['name']}. {item.get('description', '')}"
        embedding = compute_text_embedding(text)
        catalog_embeddings.append(embedding)
    
    # Save to cache
    with open(cache_path, 'wb') as f:
        pickle.dump({
            'embeddings': catalog_embeddings,
            'catalog': catalog
        }, f)
    
    return catalog_embeddings

def load_embeddings(cache_path, catalog_path):
    """Load precomputed embeddings from cache"""
    global catalog_embeddings, catalog_items
    
    if os.path.exists(cache_path):
        try:
            with open(cache_path, 'rb') as f:
                data = pickle.load(f)
                catalog_embeddings = data['embeddings']
                catalog_items = data.get('catalog', [])
                print(f"Loaded {len(catalog_embeddings)} embeddings from cache")
                return catalog_embeddings, catalog_items
        except Exception as e:
            print(f"Error loading embeddings cache: {e}")
    
    # If cache doesn't exist or is corrupted, refresh it
    return refresh_embeddings(catalog_path, cache_path), catalog_items
