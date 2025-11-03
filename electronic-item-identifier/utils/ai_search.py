"""
AI-Powered Search using Google Gemini
Provides intelligent matching between user queries and catalog items
"""

import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
print(f"🔑 API Key loaded: {'Yes' if GEMINI_API_KEY else 'No'}")
if GEMINI_API_KEY and GEMINI_API_KEY != 'your_api_key_here':
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-pro')
        print("✅ Gemini AI model initialized successfully")
    except Exception as e:
        print(f"❌ Gemini initialization error: {e}")
        model = None
else:
    print("⚠️  No valid Gemini API key found")
    model = None

def ai_search(query, catalog, top_k=3):
    """
    Use Gemini AI to intelligently match query with catalog items
    Falls back to CLIP if API key not available
    """
    
    if not model or not GEMINI_API_KEY:
        print("⚠️  Gemini API key not found. Using CLIP fallback.")
        return None
    
    try:
        # Create a prompt for Gemini
        catalog_text = "\n".join([
            f"{i+1}. {item['name']} - {item['description']} (ID: {item['id']})"
            for i, item in enumerate(catalog)
        ])
        
        prompt = f"""You are ElectroBot, an AI assistant that identifies and explains electronic items.

User Query: "{query}"

Available Products:
{catalog_text}

TASK:
1. Identify the most accurate product name or category that matches the user's query
2. Generate a short, clear explanation (2-3 lines) about it
3. Match EXACT product types (laptop→laptop, phone→phone, sensor→sensor, etc.)
4. Consider specifications like RAM, storage, screen size if mentioned
5. Return top {top_k} matching product IDs with descriptions

STRICT MATCHING RULES:
- "laptop" query → ONLY laptop IDs
- "phone" query → ONLY phone IDs  
- "sensor/microcontroller" → ONLY sensor/microcontroller IDs
- "fan/switch/light/charger" → ONLY matching electronic IDs
- NO substitutions between categories
- If NO match exists, return []

OUTPUT FORMAT (JSON array of objects):
[
  {{
    "id": "product_id",
    "product_name": "Full Product Name",
    "description": "2-3 line explanation of features and specs",
    "image_url": "https://placeholder.com/300x200/6366f1/ffffff?text=Product+Name"
  }}
]

IMPORTANT: Return ONLY valid JSON array, nothing else.
"""
        
        response = model.generate_content(prompt)
        result_text = response.text.strip()
        print(f"🤖 Gemini AI Response: {result_text}")
        
        # Parse the response - handle structured JSON format
        try:
            # Clean response - remove markdown code blocks if present
            if '```json' in result_text:
                result_text = result_text.split('```json')[1].split('```')[0].strip()
            elif '```' in result_text:
                result_text = result_text.split('```')[1].split('```')[0].strip()
            
            if result_text.startswith('[') and result_text.endswith(']'):
                import json
                ai_results = json.loads(result_text)
                
                # Build results from AI response
                results = []
                for i, ai_item in enumerate(ai_results[:top_k]):
                    item_id = ai_item.get('id', '')
                    # Find the item in catalog
                    catalog_item = next((x for x in catalog if x['id'] == item_id), None)
                    
                    if catalog_item:
                        item_copy = catalog_item.copy()
                        # Add AI-generated data
                        item_copy['ai_description'] = ai_item.get('description', item_copy.get('description', ''))
                        item_copy['image_url'] = ai_item.get('image_url', '')
                        item_copy['score'] = 1.0 - (i * 0.15)  # 1.0, 0.85, 0.70
                        item_copy['method'] = 'ai_gemini'
                        results.append(item_copy)
                
                print(f"✅ Gemini AI found {len(results)} matches with enhanced data")
                return results
            else:
                # Fallback: try to extract IDs from text
                import re
                matched_ids = re.findall(r'"([^"]*_\d+)"', result_text)
                if not matched_ids:
                    all_ids = [item['id'] for item in catalog]
                    matched_ids = [id for id in all_ids if id in result_text][:top_k]
                
                # Build results with scores
                results = []
                for i, item_id in enumerate(matched_ids[:top_k]):
                    item = next((x for x in catalog if x['id'] == item_id), None)
                    if item:
                        item_copy = item.copy()
                        item_copy['score'] = 1.0 - (i * 0.15)
                        item_copy['method'] = 'ai_gemini'
                        results.append(item_copy)
                
                print(f"✅ Gemini AI found {len(results)} matches")
                return results
            
        except Exception as e:
            print(f"⚠️  Error parsing Gemini response: {e}")
            print(f"⚠️  Raw response: {result_text}")
            return None
            
    except Exception as e:
        print(f"❌ Gemini API error: {e}")
        return None

def get_ai_explanation(query, result):
    """Get AI explanation for why a result was matched"""
    if not model or not GEMINI_API_KEY:
        return "Match based on semantic similarity"
    
    try:
        prompt = f"""Explain in 1-2 sentences why "{result['name']}" matches the query "{query}".
Focus on the key specifications that match."""
        
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "Match based on AI analysis"
