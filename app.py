from flask import Flask, render_template, request, jsonify
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.data import Data
from torch_geometric.nn import GCNConv, global_mean_pool
import numpy as np
import pandas as pd
import joblib
import tldextract
import re
from sklearn.preprocessing import StandardScaler

app = Flask(__name__)

# --------------------------
# GNN Model Definition (Same as in notebook)
# --------------------------
class GCN(nn.Module):
    def __init__(self, in_channels, hidden_channels, out_channels):
        super().__init__()
        self.conv1 = GCNConv(in_channels, hidden_channels)
        self.conv2 = GCNConv(hidden_channels, hidden_channels)
        self.lin = nn.Linear(hidden_channels, out_channels)

    def forward(self, x, edge_index, batch):
        x = F.relu(self.conv1(x, edge_index))
        x = F.relu(self.conv2(x, edge_index))
        x = global_mean_pool(x, batch)  # Graph-level pooling
        return x

# --------------------------
# Feature Extraction Function
# --------------------------
def extract_features(url):
    features = []

    # Length-based features
    features.append(len(url))                        # URL length
    features.append(url.count('.'))                  # number of dots
    features.append(url.count('/'))                  # number of slashes
    features.append(url.count('-'))                  # number of hyphens
    features.append(url.count('@'))                  # presence of '@'

    # Domain-based features
    ext = tldextract.extract(url)
    domain = ext.domain
    suffix = ext.suffix
    subdomain = ext.subdomain

    features.append(len(domain))                     # domain length
    features.append(len(suffix))                     # TLD length
    features.append(len(subdomain))                  # subdomain length

    # Presence of suspicious keywords
    suspicious_keywords = ['login', 'verify', 'update', 'secure', 'account', 'bank']
    features.append(int(any(word in url.lower() for word in suspicious_keywords)))

    # Check for IP address usage
    ip_pattern = re.compile(r'(\d{1,3}\.){3}\d{1,3}')
    features.append(int(bool(ip_pattern.search(url))))

    # Pad to 50 features (matching the training data)
    while len(features) < 50:
        features.append(0)
    features = features[:50]

    return np.array(features, dtype=np.float32)

# --------------------------
# Prediction Function
# --------------------------
def predict_url(url, gnn_model, rf_model, scaler, device):
    gnn_model.eval()

    # Extract features
    raw_features = extract_features(url)
    scaled_features = scaler.transform([raw_features])

    # Convert into graph data
    x = torch.tensor(scaled_features, dtype=torch.float).unsqueeze(0)
    edge_index = torch.tensor([[0,0],[0,0]], dtype=torch.long)
    graph = Data(x=x, edge_index=edge_index)

    # Move to device
    graph = graph.to(device)

    # Extract GNN embedding
    with torch.no_grad():
        emb = gnn_model(graph.x, graph.edge_index, batch=torch.zeros(graph.num_nodes, dtype=torch.long).to(device))

    # Convert to numpy
    emb = emb.cpu().numpy()
    if emb.ndim > 2:
        emb = emb.reshape(emb.shape[0], -1)

    # Predict with Random Forest
    pred = rf_model.predict(emb)[0]

    return "Phishing Website 🚨" if pred == 1 else "Legitimate Website ✅"

# --------------------------
# Load Models (Create dummy models for now)
# --------------------------
def load_models():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # For now, create a simple scaler
    scaler = StandardScaler()
    # Fit with dummy data (in production, load the actual scaler)
    dummy_data = np.random.randn(100, 50)
    scaler.fit(dummy_data)
    
    # Create dummy GNN model
    gnn_model = GCN(in_channels=50, hidden_channels=64, out_channels=2).to(device)
    
    # Create dummy Random Forest (in production, load the actual model)
    from sklearn.ensemble import RandomForestClassifier
    rf_model = RandomForestClassifier(n_estimators=10, random_state=42)
    dummy_embeddings = np.random.randn(100, 64)
    dummy_labels = np.random.randint(0, 2, 100)
    rf_model.fit(dummy_embeddings, dummy_labels)
    
    return gnn_model, rf_model, scaler, device

# Load models
print("Loading models...")
gnn_model, rf_model, scaler, device = load_models()
print("Models loaded successfully!")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        url = request.json.get('url', '')
        if not url:
            return jsonify({'error': 'No URL provided'}), 400
        
        # Make prediction
        result = predict_url(url, gnn_model, rf_model, scaler, device)
        
        return jsonify({
            'url': url,
            'prediction': result,
            'status': 'success'
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)