"""
Query Processor - Extracts key product identifiers and validates search results
"""
import re
from difflib import SequenceMatcher

def extract_product_identifiers(query):
    """
    Extract key product identifiers from query
    Returns: dict with brand, model, variant, type
    """
    query_lower = query.lower().strip()
    
    identifiers = {
        'brand': None,
        'model': None,
        'variant': None,
        'type': None,
        'original_query': query
    }
    
    # Common brands
    brands = [
        'samsung', 'apple', 'iphone', 'xiaomi', 'redmi', 'realme', 'oppo', 'vivo',
        'oneplus', 'nokia', 'motorola', 'asus', 'lenovo', 'hp', 'dell', 'acer',
        'sony', 'lg', 'panasonic', 'philips', 'boat', 'jbl', 'bose', 'mi',
        'poco', 'iqoo', 'nothing', 'google', 'pixel', 'huawei', 'honor'
    ]
    
    # Product types
    types = [
        'phone', 'smartphone', 'mobile', 'laptop', 'tablet', 'watch', 'smartwatch',
        'earbuds', 'earphones', 'headphones', 'speaker', 'tv', 'television',
        'camera', 'charger', 'powerbank', 'fan', 'cooler', 'light', 'bulb'
    ]
    
    # Variants (important for exact matching)
    variants = [
        'pro', 'max', 'plus', 'lite', 'ultra', 'mini', 'air', 'se', 'prime',
        'turbo', 'neo', 'edge', 'note', 'fold', 'flip', 'zoom', 's', 'x', 'z'
    ]
    
    words = query_lower.split()
    
    # Extract brand
    for brand in brands:
        if brand in query_lower:
            identifiers['brand'] = brand
            break
    
    # Extract type
    for ptype in types:
        if ptype in query_lower:
            identifiers['type'] = ptype
            break
    
    # Extract model number (e.g., "note 10", "12 pro", "1000xm5")
    # Pattern: word + number or number + word
    model_pattern = r'(?:^|\s)([a-z]+\s*\d+[a-z]*|\d+[a-z]*\s*[a-z]+)(?:\s|$)'
    model_matches = re.findall(model_pattern, query_lower)
    if model_matches:
        identifiers['model'] = model_matches[0].strip()
    
    # Extract variant (must be exact)
    for variant in variants:
        # Check if variant appears as a separate word
        if re.search(rf'\b{variant}\b', query_lower):
            identifiers['variant'] = variant
            break
    
    return identifiers

def validate_search_result(query, result_title):
    """
    Validate if search result matches the query
    Returns: (is_valid, confidence_score)
    """
    query_ids = extract_product_identifiers(query)
    result_ids = extract_product_identifiers(result_title)
    
    # Calculate match score
    score = 0.0
    max_score = 0.0
    
    # Brand match (weight: 30%)
    max_score += 30
    if query_ids['brand'] and result_ids['brand']:
        # Handle brand aliases (e.g., "iphone" = "apple")
        brand_aliases = {
            'iphone': 'apple',
            'apple': 'iphone',
            'mi': 'xiaomi',
            'xiaomi': 'mi',
            'redmi': 'xiaomi',
            'poco': 'xiaomi'
        }
        
        query_brand = query_ids['brand']
        result_brand = result_ids['brand']
        
        # Check direct match or alias match
        if query_brand == result_brand:
            score += 30
        elif brand_aliases.get(query_brand) == result_brand or brand_aliases.get(result_brand) == query_brand:
            score += 30
        else:
            # Different brand = invalid
            return False, 0.0
    
    # Model match (weight: 40%)
    max_score += 40
    if query_ids['model'] and result_ids['model']:
        # Exact model match
        if query_ids['model'] == result_ids['model']:
            score += 40
        else:
            # Check similarity
            similarity = SequenceMatcher(None, query_ids['model'], result_ids['model']).ratio()
            if similarity > 0.7:
                score += 40 * similarity
            else:
                # Different model = likely invalid
                return False, 0.0
    
    # Variant match (weight: 20%) - CRITICAL for exact matching
    max_score += 20
    if query_ids['variant']:
        if result_ids['variant'] == query_ids['variant']:
            score += 20
        elif not result_ids['variant']:
            # Result has no variant but query does - check if variant is in result title
            if query_ids['variant'] in result_title.lower():
                score += 20
            else:
                # Query has variant but result doesn't mention it = INVALID
                print(f"❌ Variant missing: Query has '{query_ids['variant']}' but result doesn't")
                return False, 0.0
        else:
            # Wrong variant (e.g., "pro" instead of "lite") = INVALID
            print(f"❌ Variant mismatch: Query has '{query_ids['variant']}' but result has '{result_ids['variant']}'")
            return False, 0.0
    
    # Type match (weight: 10%)
    max_score += 10
    if query_ids['type'] and result_ids['type']:
        if query_ids['type'] == result_ids['type']:
            score += 10
    
    # Calculate final confidence
    if max_score > 0:
        confidence = score / max_score
    else:
        # Fallback to string similarity
        confidence = SequenceMatcher(None, query.lower(), result_title.lower()).ratio()
    
    # Valid if confidence > 60%
    is_valid = confidence >= 0.6
    
    return is_valid, confidence

def enhance_query_for_search(query):
    """
    Enhance query for better Google search results
    Preserves exact product identifiers
    """
    identifiers = extract_product_identifiers(query)
    
    # Build enhanced query
    parts = []
    
    if identifiers['brand']:
        parts.append(identifiers['brand'])
    
    if identifiers['model']:
        parts.append(identifiers['model'])
    
    if identifiers['variant']:
        parts.append(identifiers['variant'])
    
    if identifiers['type']:
        parts.append(identifiers['type'])
    
    # If we extracted identifiers, use them
    if parts:
        enhanced = ' '.join(parts)
        # Add "buy" to get shopping results
        return f"{enhanced} buy online"
    
    # Otherwise return original query
    return query + " buy online"

def is_exact_product_query(query):
    """
    Check if query is asking for a specific product (not generic)
    """
    identifiers = extract_product_identifiers(query)
    
    # Exact product if it has brand + model or brand + variant
    has_brand = identifiers['brand'] is not None
    has_model = identifiers['model'] is not None
    has_variant = identifiers['variant'] is not None
    
    return has_brand and (has_model or has_variant)
