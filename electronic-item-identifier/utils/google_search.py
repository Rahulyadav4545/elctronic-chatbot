import os
import requests
import json
from dotenv import load_dotenv
from .query_processor import extract_product_identifiers, validate_search_result, enhance_query_for_search

load_dotenv()

# Google Custom Search API credentials
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
GOOGLE_CX = os.getenv('GOOGLE_CX')  # Custom Search Engine ID

def google_shopping_search(query, max_results=1):
    """
    Search for ANY electronic product using Google Custom Search API
    Returns real-time product data from Google Shopping
    """
    
    # Check API keys
    print(f"🔑 GOOGLE_API_KEY: {'✅ Present' if GOOGLE_API_KEY else '❌ Missing'}")
    print(f"🔑 GOOGLE_CX: {'✅ Present' if GOOGLE_CX else '❌ Missing'}")
    
    # If no Google API keys, return mock data for testing
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == 'your_google_api_key_here':
        print("⚠️  Google API key not configured. Using mock data.")
        return get_mock_electronic_data(query, max_results)
    
    if not GOOGLE_CX or GOOGLE_CX == 'your_custom_search_engine_id_here':
        print("⚠️  Google CX not configured. Using mock data.")
        return get_mock_electronic_data(query, max_results)
    
    try:
        # Google Custom Search API endpoint
        url = "https://www.googleapis.com/customsearch/v1"
        
        # Extract product identifiers for validation
        query_ids = extract_product_identifiers(query)
        print(f"🔍 Query Identifiers: {query_ids}")
        
        # Enhance query for better search results
        search_query = enhance_query_for_search(query)
        
        params = {
            'key': GOOGLE_API_KEY,
            'cx': GOOGLE_CX,
            'q': search_query,
            'num': max_results * 3,  # Get more results to filter
            'safe': 'active',
            'gl': 'in',  # India region
            'lr': 'lang_en',  # English language
            'fields': 'items(title,link,snippet,displayLink,pagemap)',
        }
        
        print(f"🔍 Original Query: {query}")
        print(f"🔍 Enhanced Query: {search_query}")
        print(f"📡 API URL: {url}")
        
        response = requests.get(url, params=params, timeout=10)
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"📦 Response Keys: {list(data.keys())}")
            
            if 'items' not in data:
                print("❌ No Google search results found")
                if 'error' in data:
                    print(f"❌ API Error: {data['error']}")
                return get_mock_electronic_data(query, max_results)
            
            results = []
            validated_count = 0
            
            for i, item in enumerate(data['items']):
                product_title = item.get('title', 'Unknown Product')
                
                # Validate if this result matches the query
                is_valid, confidence = validate_search_result(query, product_title)
                
                print(f"📋 Result {i+1}: {product_title}")
                print(f"   Validation: {'✅ Valid' if is_valid else '❌ Invalid'} (Confidence: {confidence:.2%})")
                
                if not is_valid:
                    print(f"   ⚠️  Skipping - doesn't match query")
                    continue
                
                # Extract comprehensive product info with proper image handling
                image_url = extract_image_url(item)
                
                # If no image found, use query-based Unsplash image
                if not image_url or 'placeholder' in image_url:
                    image_url = get_unsplash_image_for_query(query)
                
                # Generate real shopping link based on product name
                product_name = clean_product_name(product_title)
                shopping_link = generate_shopping_link(product_name, query)
                real_price = extract_price(item) or generate_estimated_price(query)
                
                product = {
                    'id': f'google_{validated_count+1}',
                    'name': product_name,
                    'description': item.get('snippet', 'No description available')[:200],
                    'link': shopping_link,  # Use generated shopping link
                    'source': 'Google Shopping',
                    'shop': 'Amazon India',  # Default to Amazon for shopping
                    'displayLink': 'amazon.in',
                    'image_url': image_url,
                    'image_path': image_url,
                    'price': real_price,
                    'score': confidence,  # Use actual confidence score
                    'match_percentage': int(confidence * 100),
                    'method': 'google_shopping',
                    'query': query
                }
                results.append(product)
                validated_count += 1
                
                # Stop when we have enough validated results
                if validated_count >= max_results:
                    break
            
            if results:
                print(f"✅ Found {len(results)} validated results for '{query}'")
                return results
            else:
                print(f"❌ No valid results found for '{query}' - all results filtered out")
                print(f"⚠️  Trying with relaxed validation...")
                
                # Try again with relaxed validation (accept results with lower confidence)
                for i, item in enumerate(data['items'][:max_results]):
                    product_title = item.get('title', 'Unknown Product')
                    
                    # Just check if query keywords are in result
                    query_words = set(query.lower().split())
                    result_words = set(product_title.lower().split())
                    common_words = query_words.intersection(result_words)
                    
                    if len(common_words) >= 2:  # At least 2 words match
                        image_url = extract_image_url(item)
                        if not image_url or 'placeholder' in image_url:
                            image_url = get_unsplash_image_for_query(query)
                        
                        product_name = clean_product_name(product_title)
                        shopping_link = generate_shopping_link(product_name, query)
                        real_price = extract_price(item) or generate_estimated_price(query)
                        
                        product = {
                            'id': f'google_relaxed_{i+1}',
                            'name': product_name,
                            'description': item.get('snippet', 'No description available')[:200],
                            'link': shopping_link,
                            'source': 'Google Shopping',
                            'shop': 'Amazon India',
                            'displayLink': 'amazon.in',
                            'image_url': image_url,
                            'image_path': image_url,
                            'price': real_price,
                            'score': 0.7,
                            'match_percentage': 70,
                            'method': 'google_shopping_relaxed',
                            'query': query
                        }
                        results.append(product)
                
                if results:
                    print(f"✅ Found {len(results)} results with relaxed validation")
                    return results
                else:
                    print(f"⚠️  Falling back to mock data")
                    return get_mock_electronic_data(query, max_results)
            
        else:
            print(f"❌ Google API error: {response.status_code}")
            print(f"❌ Error details: {response.text[:500]}")
            print(f"⚠️  Falling back to mock data")
            return get_mock_electronic_data(query, max_results)
            
    except Exception as e:
        print(f"❌ Google search error: {e}")
        return get_mock_electronic_data(query, max_results)

def clean_product_name(title):
    """Clean product title for better display"""
    # Remove common unwanted words
    unwanted = ['Buy', 'Online', 'Price', 'India', 'Amazon', 'Flipkart', 'Best', 'Deal']
    
    for word in unwanted:
        title = title.replace(f"{word} ", "")
        title = title.replace(f" {word}", "")
    
    # Remove anything after pipe or dash if too long
    if len(title) > 40 and ('|' in title or '-' in title or ':' in title):
        if '|' in title:
            title = title.split('|')[0].strip()
        elif '-' in title:
            title = title.split('-')[0].strip()
        elif ':' in title:
            title = title.split(':')[0].strip()
    
    return title.strip()

def extract_price(item):
    """Extract price from snippet or title"""
    text = item.get('snippet', '') + ' ' + item.get('title', '')
    
    # Look for price patterns
    import re
    
    # Pattern for Indian Rupees with commas (₹1,234 or Rs. 1,234)
    inr_pattern = r'(₹|Rs\.?)\s?([0-9,]+)'
    inr_match = re.search(inr_pattern, text)
    
    if inr_match:
        return f"₹{inr_match.group(2)}"
    
    # Pattern for dollars ($123)
    usd_pattern = r'\$\s?([0-9,]+)'
    usd_match = re.search(usd_pattern, text)
    
    if usd_match:
        # Convert to INR (approximate)
        try:
            usd = float(usd_match.group(1).replace(',', ''))
            inr = int(usd * 83)  # Approximate conversion rate
            return f"₹{inr:,}"
        except:
            return f"${usd_match.group(1)}"
    
    return None

def extract_shop_name(url):
    """Extract shop name from URL"""
    try:
        # Extract domain
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        # Map common domains to shop names
        shop_mapping = {
            'amazon': 'Amazon India',
            'flipkart': 'Flipkart',
            'myntra': 'Myntra',
            'snapdeal': 'Snapdeal',
            'tatacliq': 'Tata CLiQ',
            'nykaa': 'Nykaa',
            'ajio': 'AJIO',
            'shopclues': 'ShopClues',
            'paytmmall': 'Paytm Mall',
            'reliancedigital': 'Reliance Digital',
            'croma': 'Croma',
            'vijaysales': 'Vijay Sales'
        }
        
        for site, name in shop_mapping.items():
            if site in domain:
                return name
        
        # Extract domain name
        return domain.replace('www.', '').split('.')[0].title()
        
    except:
        return 'Online Store'

def generate_shopping_link(product_name, query):
    """Generate Amazon search link for product"""
    # Clean product name for URL
    search_term = product_name.replace(' ', '+')
    # Use query if product name is too generic
    if len(product_name.split()) < 2:
        search_term = query.replace(' ', '+')
    
    # Generate Amazon India search link
    return f"https://www.amazon.in/s?k={search_term}"

def generate_estimated_price(query):
    """Generate estimated price based on product type"""
    query_lower = query.lower()
    
    # Price ranges for common electronics
    if 'laptop' in query_lower or 'computer' in query_lower:
        return '₹35,000 - ₹1,50,000'
    elif 'phone' in query_lower or 'mobile' in query_lower or 'smartphone' in query_lower:
        return '₹8,000 - ₹80,000'
    elif 'tablet' in query_lower or 'ipad' in query_lower:
        return '₹15,000 - ₹60,000'
    elif 'watch' in query_lower or 'smartwatch' in query_lower:
        return '₹2,000 - ₹40,000'
    elif 'headphone' in query_lower or 'earphone' in query_lower or 'earbuds' in query_lower:
        return '₹500 - ₹20,000'
    elif 'tv' in query_lower or 'television' in query_lower:
        return '₹15,000 - ₹2,00,000'
    elif 'camera' in query_lower:
        return '₹10,000 - ₹1,50,000'
    elif 'speaker' in query_lower:
        return '₹1,000 - ₹30,000'
    elif 'fan' in query_lower or 'cooler' in query_lower:
        return '₹1,500 - ₹8,000'
    elif 'light' in query_lower or 'bulb' in query_lower:
        return '₹100 - ₹2,000'
    elif 'charger' in query_lower or 'adapter' in query_lower:
        return '₹300 - ₹3,000'
    elif 'switch' in query_lower:
        return '₹50 - ₹500'
    else:
        return 'Check on Amazon'

def get_unsplash_image_for_query(query):
    """Get relevant Unsplash image based on query"""
    query_lower = query.lower()
    
    # Map common electronics to Unsplash images
    if 'phone' in query_lower or 'mobile' in query_lower or 'smartphone' in query_lower:
        return 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&h=300&fit=crop'
    elif 'laptop' in query_lower or 'computer' in query_lower or 'notebook' in query_lower:
        return 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&h=300&fit=crop'
    elif 'fan' in query_lower or 'cooler' in query_lower:
        return 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&h=300&fit=crop'
    elif 'light' in query_lower or 'bulb' in query_lower or 'lamp' in query_lower:
        return 'https://images.unsplash.com/photo-1550985616-10810253b84d?w=400&h=300&fit=crop'
    elif 'charger' in query_lower or 'adapter' in query_lower:
        return 'https://images.unsplash.com/photo-1591290619762-c588f5e8e1f5?w=400&h=300&fit=crop'
    elif 'switch' in query_lower:
        return 'https://images.unsplash.com/photo-1621905251918-48416bd8575a?w=400&h=300&fit=crop'
    elif 'watch' in query_lower or 'smartwatch' in query_lower:
        return 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=300&fit=crop'
    elif 'headphone' in query_lower or 'earphone' in query_lower or 'earbuds' in query_lower:
        return 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop'
    elif 'camera' in query_lower:
        return 'https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=400&h=300&fit=crop'
    elif 'tablet' in query_lower or 'ipad' in query_lower:
        return 'https://images.unsplash.com/photo-1561154464-82e9adf32764?w=400&h=300&fit=crop'
    elif 'tv' in query_lower or 'television' in query_lower:
        return 'https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=400&h=300&fit=crop'
    elif 'speaker' in query_lower:
        return 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&h=300&fit=crop'
    else:
        # Default electronics image
        return 'https://images.unsplash.com/photo-1550009158-9ebf69173e03?w=400&h=300&fit=crop'

def extract_image_url(item):
    """Extract product image URL from Google search result"""
    try:
        print(f"🔍 Extracting image for: {item.get('title', 'Unknown')}")
        
        # Try to get image from pagemap
        if 'pagemap' in item:
            print(f"📦 Pagemap keys: {list(item['pagemap'].keys())}")
            
            # Priority 1: cse_image (high quality)
            if 'cse_image' in item['pagemap']:
                image_url = item['pagemap']['cse_image'][0]['src']
                print(f"✅ Found cse_image: {image_url}")
                return image_url
            
            # Priority 2: cse_thumbnail (lower quality but available)
            if 'cse_thumbnail' in item['pagemap']:
                image_url = item['pagemap']['cse_thumbnail'][0]['src']
                print(f"✅ Found cse_thumbnail: {image_url}")
                return image_url
            
            # Priority 3: metatags
            if 'metatags' in item['pagemap']:
                for meta in item['pagemap']['metatags']:
                    if 'og:image' in meta:
                        image_url = meta['og:image']
                        print(f"✅ Found og:image: {image_url}")
                        return image_url
            
            # Priority 4: imageobject
            if 'imageobject' in item['pagemap']:
                image_url = item['pagemap']['imageobject'][0].get('url', '')
                if image_url:
                    print(f"✅ Found imageobject: {image_url}")
                    return image_url
                    
            # Priority 5: product
            if 'product' in item['pagemap'] and 'image' in item['pagemap']['product'][0]:
                image_url = item['pagemap']['product'][0]['image']
                print(f"✅ Found product image: {image_url}")
                return image_url
        
        print("❌ No image found in pagemap")
        return None
        
    except Exception as e:
        print(f"❌ Error extracting image: {e}")
        return None

def get_mock_electronic_data(query, max_results=3):
    """Generate mock data for electronic items when API is not available"""
    print(f"⚠️  Using mock data for: {query}")
    
    query_lower = query.lower()
    results = []
    
    # Generate real Amazon search link
    search_term = query.replace(' ', '+')
    amazon_link = f"https://www.amazon.in/s?k={search_term}"
    
    # Generate estimated price
    estimated_price = generate_estimated_price(query)
    
    # Default mock items
    mock_items = [
        {
            'id': 'mock_default_1',
            'name': f'Premium {query.title()} Model',
            'description': f'High-quality {query} with advanced features. Includes warranty and free shipping.',
            'image_path': get_unsplash_image_for_query(query),
            'price': estimated_price,
            'shop': 'Amazon India',
            'link': amazon_link,
            'score': 0.95,
            'method': 'mock_data',
            'query': query
        },
        {
            'id': 'mock_default_2',
            'name': f'Standard {query.title()} Device',
            'description': f'Reliable {query} for everyday use. Good value for money with decent features.',
            'image_path': get_unsplash_image_for_query(query),
            'price': estimated_price,
            'shop': 'Amazon India',
            'link': amazon_link,
            'score': 0.85,
            'method': 'mock_data',
            'query': query
        },
        {
            'id': 'mock_default_3',
            'name': f'Budget {query.title()} Option',
            'description': f'Affordable {query} with basic features. Perfect for those on a budget.',
            'image_path': get_unsplash_image_for_query(query),
            'price': estimated_price,
            'shop': 'Amazon India',
            'link': amazon_link,
            'score': 0.75,
            'method': 'mock_data',
            'query': query
        }
    ]
    
    # Return only requested number of results
    return mock_items[:max_results]
