# Phishing URL Detection Web Application

A web-based application for detecting phishing URLs using a Hybrid Graph Neural Network (GNN) + RandomForest model.

## Features

- **Advanced AI Detection**: Uses Hybrid GNN + RandomForest for accurate phishing detection
- **Real-time Analysis**: Instant URL safety checks
- **Beautiful UI**: Modern, responsive design with gradient backgrounds
- **Feature Analysis**: Examines URL length, domain structure, suspicious keywords, IP patterns
- **Graph Neural Networks**: Leverages GNN embeddings for enhanced detection

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python app.py
   ```

3. **Open in Browser**:
   Navigate to `http://localhost:5000`

## Usage

1. Enter a URL in the input field
2. Click "Check URL Safety"
3. View the prediction result

## Model Architecture

- **Feature Extraction**: URL length, domain analysis, suspicious keywords, IP patterns
- **Graph Neural Network**: Extracts embeddings from URL features
- **Random Forest**: Final classification using GNN embeddings

## API Endpoints

- `GET /` - Main web interface
- `POST /predict` - URL prediction API
  ```json
  {
    "url": "https://example.com"
  }
  ```
- `GET /health` - Health check

## Note

This application currently uses dummy models for demonstration. To use your trained models:

1. Save your trained GNN model: `torch.save(gnn_model, "gnn_model.pth")`
2. Save your Random Forest model: `joblib.dump(rf_model, "rf_model.pkl")`
3. Save your scaler: `joblib.dump(scaler, "scaler.pkl")`
4. Update the `load_models()` function in `app.py` to load these files

## Technologies Used

- Flask (Web Framework)
- PyTorch (Deep Learning)
- PyTorch Geometric (Graph Neural Networks)
- Scikit-learn (Machine Learning)
- HTML/CSS/JavaScript (Frontend)

## Security Note

This is a demonstration application. For production use:
- Add proper input validation and sanitization
- Implement rate limiting
- Use HTTPS
- Add authentication if needed
- Deploy with proper security measures