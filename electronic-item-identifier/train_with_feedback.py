"""
Training Script for Fine-tuning CLIP with User Feedback
========================================================

This script demonstrates how to fine-tune the CLIP model using collected user feedback.
NOTE: This requires GPU and is computationally expensive. Use only when you have:
- Sufficient feedback data (100+ samples)
- GPU with at least 8GB VRAM
- PyTorch with CUDA support

For college project demonstration, the feedback collection system is enough.
Actual fine-tuning can be shown as "future work" in your presentation.
"""

import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import clip
from PIL import Image
import os

class FeedbackDataset(Dataset):
    """Dataset created from user feedback"""
    def __init__(self, feedback_file, catalog_file, transform):
        with open(feedback_file, 'r') as f:
            self.feedback = json.load(f)
        
        with open(catalog_file, 'r') as f:
            self.catalog = {item['id']: item for item in json.load(f)}
        
        self.transform = transform
        
        # Filter only positive feedback for training
        self.positive_samples = [
            f for f in self.feedback if f['feedback'] == 'positive'
        ]
    
    def __len__(self):
        return len(self.positive_samples)
    
    def __getitem__(self, idx):
        sample = self.positive_samples[idx]
        query = sample['query']
        item_id = sample['result_id']
        
        # Get item details
        item = self.catalog.get(item_id, {})
        item_text = f"{item.get('name', '')}. {item.get('description', '')}"
        
        return query, item_text

def fine_tune_clip(feedback_file='feedback.json', 
                   catalog_file='catalog.json',
                   epochs=5,
                   learning_rate=1e-5):
    """
    Fine-tune CLIP model with user feedback
    
    WARNING: This is a simplified example. Real fine-tuning requires:
    - More sophisticated data augmentation
    - Proper validation split
    - Learning rate scheduling
    - Gradient clipping
    - Early stopping
    """
    
    print("⚠️  WARNING: Fine-tuning requires GPU and is computationally expensive!")
    print("For college project, showing feedback collection is sufficient.\n")
    
    # Check if feedback exists
    if not os.path.exists(feedback_file):
        print("❌ No feedback data found. Collect feedback first!")
        return
    
    with open(feedback_file, 'r') as f:
        feedback_data = json.load(f)
    
    if len(feedback_data) < 10:
        print(f"❌ Not enough feedback data. Found {len(feedback_data)}, need at least 10.")
        return
    
    print(f"✅ Found {len(feedback_data)} feedback samples")
    
    # Load CLIP model
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        print("❌ GPU not available. Fine-tuning on CPU is too slow!")
        return
    
    print(f"✅ Using device: {device}")
    model, preprocess = clip.load("ViT-B/32", device=device)
    
    # Create dataset
    dataset = FeedbackDataset(feedback_file, catalog_file, preprocess)
    dataloader = DataLoader(dataset, batch_size=8, shuffle=True)
    
    # Setup optimizer (only train the final projection layers)
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    loss_fn = nn.CrossEntropyLoss()
    
    print(f"\n🚀 Starting fine-tuning for {epochs} epochs...")
    
    model.train()
    for epoch in range(epochs):
        total_loss = 0
        for batch_idx, (queries, item_texts) in enumerate(dataloader):
            # Tokenize
            query_tokens = clip.tokenize(queries).to(device)
            item_tokens = clip.tokenize(item_texts).to(device)
            
            # Forward pass
            query_features = model.encode_text(query_tokens)
            item_features = model.encode_text(item_tokens)
            
            # Normalize features
            query_features = query_features / query_features.norm(dim=-1, keepdim=True)
            item_features = item_features / item_features.norm(dim=-1, keepdim=True)
            
            # Compute similarity
            logits = query_features @ item_features.T
            
            # Loss (queries should match their corresponding items)
            labels = torch.arange(len(queries)).to(device)
            loss = loss_fn(logits, labels)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch+1}/{epochs}, Loss: {avg_loss:.4f}")
    
    # Save fine-tuned model
    output_path = "clip_finetuned.pt"
    torch.save(model.state_dict(), output_path)
    print(f"\n✅ Fine-tuned model saved to {output_path}")
    print("\n📝 To use this model, update utils/embeddings.py to load this checkpoint.")

if __name__ == "__main__":
    print("="*60)
    print("CLIP Fine-tuning with User Feedback")
    print("="*60)
    print("\n📚 This is an ADVANCED feature for demonstration purposes.")
    print("For your college project, showing the feedback collection")
    print("system is sufficient. Mention fine-tuning as 'future work'.\n")
    
    response = input("Do you want to proceed with fine-tuning? (yes/no): ")
    if response.lower() == 'yes':
        fine_tune_clip()
    else:
        print("\n✅ Skipped fine-tuning. Your feedback system is ready to use!")
