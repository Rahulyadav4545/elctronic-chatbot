"""
Test script for query processor
"""
from utils.query_processor import extract_product_identifiers, validate_search_result, enhance_query_for_search

# Test cases
test_queries = [
    "redmi note 10 lite",
    "redmi note 10 pro",
    "samsung galaxy s21",
    "iphone 13 pro max",
    "sony wh-1000xm5",
    "laptop",
    "gaming laptop"
]

print("=" * 80)
print("TESTING QUERY PROCESSOR")
print("=" * 80)

for query in test_queries:
    print(f"\n📱 Query: {query}")
    print("-" * 80)
    
    # Extract identifiers
    ids = extract_product_identifiers(query)
    print(f"   Brand: {ids['brand']}")
    print(f"   Model: {ids['model']}")
    print(f"   Variant: {ids['variant']}")
    print(f"   Type: {ids['type']}")
    
    # Enhanced query
    enhanced = enhance_query_for_search(query)
    print(f"   Enhanced: {enhanced}")

print("\n" + "=" * 80)
print("TESTING RESULT VALIDATION")
print("=" * 80)

# Test validation
test_cases = [
    ("redmi note 10 lite", "Redmi Note 10 Lite (6GB RAM, 128GB Storage)"),
    ("redmi note 10 lite", "Redmi Note 10 Pro (8GB RAM, 128GB Storage)"),  # Should fail
    ("redmi note 10 pro", "Redmi Note 10 Pro Max Edition"),
    ("iphone 13 pro", "Apple iPhone 13 Pro 256GB"),
    ("iphone 13 pro", "Apple iPhone 13 128GB"),  # Should fail (missing "pro")
]

for query, result in test_cases:
    is_valid, confidence = validate_search_result(query, result)
    status = "✅ VALID" if is_valid else "❌ INVALID"
    print(f"\n{status} ({confidence:.0%})")
    print(f"   Query: {query}")
    print(f"   Result: {result}")

print("\n" + "=" * 80)
