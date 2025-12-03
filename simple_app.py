from flask import Flask, render_template, request, jsonify
import numpy as np
import re
import tldextract

app = Flask(__name__)

# Simple phishing detection logic (placeholder for your actual model)
def extract_features(url):
    """Extract basic features from URL for phishing detection"""
    features = []
    
    # Length-based features
    features.append(len(url))
    features.append(url.count('.'))
    features.append(url.count('/'))
    features.append(url.count('-'))
    features.append(url.count('@'))
    
    # Domain-based features
    ext = tldextract.extract(url)
    domain = ext.domain
    suffix = ext.suffix
    subdomain = ext.subdomain
    
    features.append(len(domain))
    features.append(len(suffix))
    features.append(len(subdomain))
    
    # Suspicious keywords
    suspicious_keywords = ['login', 'verify', 'update', 'secure', 'account', 'bank', 'password']
    features.append(int(any(word in url.lower() for word in suspicious_keywords)))
    
    # IP address pattern
    ip_pattern = re.compile(r'(\d{1,3}\.){3}\d{1,3}')
    features.append(int(bool(ip_pattern.search(url))))
    
    # HTTPS check
    features.append(int(url.startswith('https://')))
    
    # Suspicious TLDs
    suspicious_tlds = ['.tk', '.ml', '.cf', '.ga', '.top', '.work', '.date']
    features.append(int(any(tld in url.lower() for tld in suspicious_tlds)))
    
    return features

def predict_phishing(url):
    """Simple prediction logic (placeholder for your actual model)"""
    features = extract_features(url)
    
    # Simple scoring system (replace with your actual model)
    score = 0
    
    # High risk indicators
    if features[4] > 0:  # @ symbol
        score += 2
    if features[9] > 0:  # IP address
        score += 3
    if features[10] == 0:  # No HTTPS
        score += 1
    if features[11] > 0:  # Suspicious TLD
        score += 2
    if features[8] > 0:  # Suspicious keywords
        score += 1
    if features[0] > 100:  # Very long URL
        score += 1
    if features[1] > 5:  # Many dots
        score += 1
    
    # Simple threshold (replace with your actual model prediction)
    if score >= 3:
        return "Phishing Website 🚨", score
    else:
        return "Legitimate Website ✅", score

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
        prediction, confidence = predict_phishing(url)
        
        return jsonify({
            'url': url,
            'prediction': prediction,
            'confidence_score': confidence,
            'status': 'success'
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'model': 'simple_placeholder'})

if __name__ == '__main__':
    print("Starting Phishing Detection Web Server...")
    print("Server starting on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)