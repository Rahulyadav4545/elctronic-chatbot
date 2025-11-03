from utils.query_processor import extract_product_identifiers

query = "iphone 13 pro"
result = "Apple iPhone 13 Pro 256GB"

print("Query:", query)
print("Result:", result)
print()

query_ids = extract_product_identifiers(query)
result_ids = extract_product_identifiers(result)

print("Query IDs:", query_ids)
print("Result IDs:", result_ids)
