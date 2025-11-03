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
from utils.ai_search import ai_search, compute_text_embedding, find_similar_items
from utils.clip_model import load_clip_model, encode_image, encode_text
from utils.gemini import gemini_chat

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

# Load training data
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
