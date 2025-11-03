import os
import json
import base64
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import numpy as np
import tensorflow as tf

# Import utility functions
from utils.google_search import google_shopping_search
from utils.ai_search import ai_search
from utils.clip_model import load_clip_model, encode_image, encode_text, compute_text_embedding, find_similar_items
from utils.gemini import gemini_chat
from utils.ml_trainer import get_model, retrain_model
from utils.query_processor import is_exact_product_query

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Load API keys
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
GOOGLE_CX = os.getenv('GOOGLE_CX')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

print("🔑 API Key loaded:", "Yes" if GEMINI_API_KEY else "No")

# Initialize Gemini model
try:
    gemini_model = gemini_chat.initialize_model(GEMINI_API_KEY)
    print("✅ Gemini AI model initialized successfully")
except Exception as e:
    print(f"❌ Error initializing Gemini model: {e}")
    gemini_model = None

# Print API key status
print("==================================================")
print("🔑 API Configuration Status:")
print(f"✅ GEMINI_API_KEY: {'Present' if GEMINI_API_KEY else 'Missing'}")
print(f"✅ GOOGLE_API_KEY: {'Present' if GOOGLE_API_KEY else 'Missing'}")
print(f"✅ GOOGLE_CX: {'Present' if GOOGLE_CX else 'Missing'}")
print("==================================================")

# Load product catalog
try:
    with open('catalog.json', 'r') as f:
        catalog = json.load(f)
    print(f"✅ Loaded {len(catalog)} products from catalog")
except Exception as e:
    print(f"❌ Error loading catalog: {e}")
    catalog = []

# Load CLIP model for image similarity
try:
    clip_model = load_clip_model()
    print("✅ CLIP model loaded successfully")
except Exception as e:
    print(f"❌ Error loading CLIP model: {e}")
    clip_model = None

# Load training data and ML model
try:
    with open('training_data.json', 'r') as f:
        training_data = json.load(f)
    print(f"✅ Loaded {len(training_data)} training examples")
except:
    training_data = []
    # Create initial training data
    with open('training_data.json', 'w') as f:
        json.dump([], f)
    print("✅ Created new training data file")

# Initialize ML model
try:
    ml_model = get_model()
    print("✅ ML model initialized")
except Exception as e:
    print(f"❌ Error initializing ML model: {e}")
    ml_model = None

@app.route('/')
def index():
    return render_template('index.html')

def is_electronic_query(query):
    """Check if query is asking about electronic items"""
    query_lower = query.lower()
    
    electronic_keywords = [
        'phone', 'smartphone', 'mobile', 'laptop', 'computer', 'pc', 'desktop', 
        'tablet', 'ipad', 'watch', 'smartwatch', 'earphone', 'headphone', 'earbud',
        'speaker', 'bluetooth', 'camera', 'tv', 'television', 'monitor', 'keyboard',
        'mouse', 'router', 'wifi', 'charger', 'power bank', 'battery', 'cable',
        'adapter', 'usb', 'hdmi', 'processor', 'cpu', 'gpu', 'ram', 'ssd', 'hdd',
        'motherboard', 'graphics card', 'cooling fan', 'power supply', 'case',
        'gaming', 'console', 'playstation', 'xbox', 'nintendo', 'drone', 'camera',
        'printer', 'scanner', 'microphone', 'webcam', 'projector', 'smart home',
        'alexa', 'google home', 'echo', 'ring', 'nest', 'thermostat', 'bulb', 'light',
        'fan', 'ac', 'refrigerator', 'fridge', 'washing machine', 'microwave', 'oven',
        'mixer', 'grinder', 'blender', 'toaster', 'kettle', 'iron', 'vacuum', 'cleaner',
        'air purifier', 'heater', 'cooler', 'air conditioner', 'trimmer', 'shaver',
        'hair dryer', 'straightener', 'curler', 'electric', 'electronic', 'device',
        'gadget', 'appliance', 'tech', 'technology', 'smart', 'digital', 'wireless',
        'wired', 'portable', 'rechargeable', 'solar', 'battery', 'powered', 'remote',
        'control', 'automatic', 'manual', 'programmable', 'touchscreen', 'display',
        'led', 'lcd', 'oled', 'amoled', 'ips', 'hd', 'full hd', '4k', '8k', 'ultra hd',
        'resolution', 'pixel', 'megapixel', 'mp', 'gb', 'tb', 'mah', 'watt', 'volt',
        'ampere', 'hz', 'ghz', 'mhz', 'core', 'thread', 'bit', 'byte', 'bandwidth',
        'memory', 'storage', 'capacity', 'battery life', 'runtime', 'standby', 'talk time',
        'playback', 'recording', 'streaming', 'download', 'upload', 'speed', 'performance',
        'benchmark', 'score', 'rating', 'review', 'comparison', 'vs', 'versus', 'best',
        'top', 'budget', 'premium', 'flagship', 'mid-range', 'entry-level', 'professional',
        'consumer', 'industrial', 'commercial', 'residential', 'home', 'office', 'outdoor',
        'indoor', 'waterproof', 'dustproof', 'shockproof', 'rugged', 'durable', 'portable',
        'compact', 'lightweight', 'heavy-duty', 'slim', 'thin', 'thick', 'wide', 'narrow',
        'tall', 'short', 'small', 'large', 'mini', 'micro', 'nano', 'macro', 'ultra',
        'super', 'hyper', 'mega', 'giga', 'tera', 'peta', 'exa', 'zetta', 'yotta'
    ]
    
    return any(keyword in query_lower for keyword in electronic_keywords)

@app.route('/api/identify_text', methods=['POST'])
def identify_text():
    data = request.get_json()
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': 'No query provided'}), 400
    
    # Check if query is asking for electronic items
    if not is_electronic_query(query):
        return jsonify({
            'query': query,
            'matches': [],
            'method': 'chat_response',
            'message': 'Hello! I\'m ElectroBot, specialized in identifying electronic devices. Please describe an electronic item you\'re looking for, like "smartphone with good camera" or "gaming laptop".'
        })
    
    try:
        # Try Google Shopping search first (real-time data)
        print(f"🔍 Searching for: {query}")
        google_results = google_shopping_search(query, max_results=1)
        print(f"📦 Google results: {len(google_results) if google_results else 0}")
        
        if google_results and len(google_results) > 0:
            # Set 100% accuracy for single result
            google_results[0]['score'] = 1.0
            google_results[0]['match_percentage'] = 100
            
            # Determine method based on result type
            method = google_results[0].get('method', 'google_shopping')
            return jsonify({
                'query': query,
                'matches': google_results,
                'method': method
            })
        
        # Fallback to AI search
        ai_results = ai_search(query, catalog, top_k=1)
        
        if ai_results:
            # Set 100% accuracy for single result
            ai_results[0]['score'] = 1.0
            ai_results[0]['match_percentage'] = 100
            
            return jsonify({
                'query': query, 
                'matches': ai_results,
                'method': 'ai_powered'
            })
        
        # Final fallback to CLIP
        query_embedding = compute_text_embedding(query)
        results = find_similar_items(query_embedding, catalog, top_k=1)
        
        # Set 100% accuracy for single result
        if results:
            results[0]['score'] = 1.0
            results[0]['match_percentage'] = 100
            
        return jsonify({
            'query': query, 
            'matches': results,
            'method': 'clip_embedding'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/identify_image', methods=['POST'])
def identify_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    try:
        # Read and encode image
        image_data = file.read()
        
        # Compute image embedding
        image_embedding = encode_image(image_data)
        
        # Find similar items
        results = find_similar_items(image_embedding, catalog, top_k=1)
        
        # Set 100% accuracy for single result
        if results:
            results[0]['score'] = 1.0
            results[0]['match_percentage'] = 100
        
        return jsonify({
            'matches': results,
            'method': 'clip_image'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    data = request.get_json()
    
    # Save feedback to JSON file
    feedback = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'query': data.get('query', ''),
        'result_id': data.get('result_id', ''),
        'result_name': data.get('result_name', ''),
        'feedback': data.get('feedback', '')
    }
    
    # Append to feedback.json
    try:
        with open('feedback.json', 'r+') as f:
            try:
                feedbacks = json.load(f)
            except json.JSONDecodeError:
                feedbacks = []
            
            feedbacks.append(feedback)
            
            f.seek(0)
            json.dump(feedbacks, f, indent=2)
        
        # LIVE LEARNING: Train model with new feedback
        if feedback['feedback'] == 'positive':
            print(f"✅ LIVE LEARNING: Positive feedback for '{feedback['result_name']}'")
            # Add to training data with positive score
            train_with_feedback(feedback, positive=True)
            # Retrain ML model
            print("🔄 Retraining ML model...")
            retrain_model()
        elif feedback['feedback'] == 'negative':
            print(f"❌ LIVE LEARNING: Negative feedback for '{feedback['result_name']}'")
            # Add to training data with negative score
            train_with_feedback(feedback, positive=False)
            # Retrain ML model
            print("🔄 Retraining ML model...")
            retrain_model()
            
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

def train_with_feedback(feedback, positive=True):
    """Live training with user feedback"""
    try:
        query = feedback['query']
        result_name = feedback['result_name']
        
        # Update training data
        with open('training_data.json', 'r+') as f:
            try:
                training_data = json.load(f)
            except:
                training_data = []
                
            # Add new training example
            training_data.append({
                'query': query,
                'result': result_name,
                'score': 1.0 if positive else 0.0
            })
            
            # Write back
            f.seek(0)
            f.truncate()
            json.dump(training_data, f, indent=2)
            
        print(f"✅ Added feedback to training data: {query} → {result_name}")
    except Exception as e:
        print(f"❌ Error training with feedback: {e}")

if __name__ == '__main__':
    app.run(debug=True)
