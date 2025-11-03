"""
ML Trainer - Trains a simple neural network on user feedback
"""
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os

class ProductMatcher:
    """Simple ML model for product matching based on user feedback"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=500, ngram_range=(1, 3))
        self.trained_queries = []
        self.trained_results = []
        self.trained_scores = []
        self.is_trained = False
        
    def load_training_data(self, filepath='training_data.json'):
        """Load training data from JSON file"""
        try:
            if not os.path.exists(filepath):
                print("⚠️  No training data file found")
                return []
            
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            print(f"✅ Loaded {len(data)} training examples")
            return data
        except Exception as e:
            print(f"❌ Error loading training data: {e}")
            return []
    
    def train(self, training_data=None):
        """Train the model on feedback data"""
        if training_data is None:
            training_data = self.load_training_data()
        
        if not training_data or len(training_data) < 3:
            print("⚠️  Not enough training data (need at least 3 examples)")
            return False
        
        try:
            # Extract queries, results, and scores
            self.trained_queries = [item['query'].lower() for item in training_data]
            self.trained_results = [item['result'].lower() for item in training_data]
            self.trained_scores = [item['score'] for item in training_data]
            
            # Fit vectorizer on all text
            all_text = self.trained_queries + self.trained_results
            self.vectorizer.fit(all_text)
            
            self.is_trained = True
            print(f"✅ Model trained on {len(training_data)} examples")
            return True
            
        except Exception as e:
            print(f"❌ Error training model: {e}")
            return False
    
    def predict_match_score(self, query, result_name):
        """Predict how well a result matches a query based on learned patterns"""
        if not self.is_trained:
            return 0.5  # Default neutral score
        
        try:
            query_lower = query.lower()
            result_lower = result_name.lower()
            
            # Vectorize the new query and result
            query_vec = self.vectorizer.transform([query_lower])
            result_vec = self.vectorizer.transform([result_lower])
            
            # Find similar training examples
            trained_query_vecs = self.vectorizer.transform(self.trained_queries)
            
            # Calculate similarity to training queries
            similarities = cosine_similarity(query_vec, trained_query_vecs)[0]
            
            # Get top 3 most similar training examples
            top_indices = np.argsort(similarities)[-3:][::-1]
            
            # Weight scores by similarity
            weighted_score = 0
            total_weight = 0
            
            for idx in top_indices:
                if similarities[idx] > 0.3:  # Only use reasonably similar examples
                    weight = similarities[idx]
                    
                    # Check if result is similar to trained result
                    trained_result_vec = self.vectorizer.transform([self.trained_results[idx]])
                    result_similarity = cosine_similarity(result_vec, trained_result_vec)[0][0]
                    
                    # If result is similar to a trained result, use its score
                    if result_similarity > 0.5:
                        weighted_score += self.trained_scores[idx] * weight
                        total_weight += weight
            
            if total_weight > 0:
                predicted_score = weighted_score / total_weight
                return predicted_score
            
            return 0.5  # Default if no similar examples found
            
        except Exception as e:
            print(f"❌ Error predicting score: {e}")
            return 0.5
    
    def save_model(self, filepath='model.pkl'):
        """Save trained model to file"""
        try:
            model_data = {
                'vectorizer': self.vectorizer,
                'trained_queries': self.trained_queries,
                'trained_results': self.trained_results,
                'trained_scores': self.trained_scores,
                'is_trained': self.is_trained
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
            
            print(f"✅ Model saved to {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error saving model: {e}")
            return False
    
    def load_model(self, filepath='model.pkl'):
        """Load trained model from file"""
        try:
            if not os.path.exists(filepath):
                print("⚠️  No saved model found")
                return False
            
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data['vectorizer']
            self.trained_queries = model_data['trained_queries']
            self.trained_results = model_data['trained_results']
            self.trained_scores = model_data['trained_scores']
            self.is_trained = model_data['is_trained']
            
            print(f"✅ Model loaded from {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False

# Global model instance
_global_model = None

def get_model():
    """Get or create global model instance"""
    global _global_model
    if _global_model is None:
        _global_model = ProductMatcher()
        # Try to load existing model
        if not _global_model.load_model():
            # Train on existing data
            _global_model.train()
    return _global_model

def retrain_model():
    """Retrain model with latest data"""
    model = get_model()
    success = model.train()
    if success:
        model.save_model()
    return success
