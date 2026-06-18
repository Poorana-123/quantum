# Phase 2 Deployment Guide & Usage Examples

## Quick Start Guide

### 1. System Requirements
- Python 3.8+
- 4GB RAM minimum (8GB recommended)
- 2 CPU cores minimum (4+ recommended)

### 2. Installation
```bash
# Clone or navigate to your project directory
cd c:\Users\ELCOT\Desktop\Q

# Install dependencies
pip install -r requirements.txt

# Optional: Install TensorFlow for enhanced features
pip install tensorflow>=2.13.0
```

### 3. Start the System

#### Terminal 1: Backend Server
```bash
python backend\app.py
```
*Backend will start on http://127.0.0.1:5000*

#### Terminal 2: Advanced Dashboard
```bash
streamlit run dashboard\phase2_dashboard.py
```
*Dashboard will open in your web browser*

## Usage Examples

### Example 1: Basic Load Prediction
```python
import requests

# Prepare data
payload = {
    "server_loads": [0.22, 0.40, 0.85, 0.33, 0.67],
    "history": {
        "s0": [0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32, 0.34, 0.36],
        "s1": [0.35, 0.38, 0.40, 0.42, 0.44, 0.46, 0.48, 0.50, 0.52, 0.54],
        "s2": [0.70, 0.78, 0.85, 0.87, 0.89, 0.91, 0.93, 0.95, 0.97, 0.99],
        "s3": [0.25, 0.28, 0.33, 0.35, 0.38, 0.40, 0.42, 0.45, 0.47, 0.49],
        "s4": [0.55, 0.58, 0.62, 0.65, 0.67, 0.70, 0.72, 0.75, 0.77, 0.80]
    }
}

# Call LSTM prediction endpoint
response = requests.post("http://127.0.0.1:5000/predict/lstm", json=payload)
result = response.json()

print("LSTM Predictions:")
for server, pred in result["lstm_prediction"].items():
    print(f"  {server}: {pred:.3f}")
```

### Example 2: Advanced Health Classification
```python
import requests

# Multi-metric server data
payload = {
    "cpu_utilization": [0.85, 0.90, 0.88, 0.45, 0.72],
    "memory_utilization": [0.60, 0.65, 0.62, 0.35, 0.58],
    "network_io": [0.30, 0.35, 0.32, 0.25, 0.40],
    "disk_io": [0.20, 0.25, 0.22, 0.15, 0.28],
    "load_average": [0.75, 0.80, 0.77, 0.40, 0.67]
}

# Call advanced classification endpoint
response = requests.post("http://127.0.0.1:5000/classify/advanced", json=payload)
result = response.json()

print("Server Health Classification:")
for i, health in enumerate(result["health_classifications"]):
    score = result["health_scores"][i]
    print(f"  Server {i}: {health} (Score: {score:.3f})")
```

### Example 3: Comprehensive Analysis
```python
import requests

# Complete system analysis
payload = {
    "server_loads": [0.22, 0.40, 0.85, 0.33, 0.67],
    "history": {
        "s0": [0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32, 0.34, 0.36],
        "s1": [0.35, 0.38, 0.40, 0.42, 0.44, 0.46, 0.48, 0.50, 0.52, 0.54],
        "s2": [0.70, 0.78, 0.85, 0.87, 0.89, 0.91, 0.93, 0.95, 0.97, 0.99],
        "s3": [0.25, 0.28, 0.33, 0.35, 0.38, 0.40, 0.42, 0.45, 0.47, 0.49],
        "s4": [0.55, 0.58, 0.62, 0.65, 0.67, 0.70, 0.72, 0.75, 0.77, 0.80]
    },
    "multi_metrics": {
        "cpu_utilization": [0.22, 0.40, 0.85, 0.33, 0.67],
        "memory_utilization": [0.18, 0.32, 0.68, 0.28, 0.54],
        "network_io": [0.11, 0.20, 0.42, 0.18, 0.35],
        "disk_io": [0.09, 0.16, 0.34, 0.12, 0.27],
        "load_average": [0.22, 0.40, 0.85, 0.33, 0.67]
    },
    "objective": "imbalance",
    "solver": "sa"
}

# Call comprehensive analysis endpoint
response = requests.post("http://127.0.0.1:5000/analyze/comprehensive", json=payload)
result = response.json()

print("Comprehensive Analysis Results:")
print(f"  Best Server: {result['best_server']['index']}")
print(f"  LSTM Predictions: {[f'{x:.3f}' for x in result['lstm_prediction']]}")
print(f"  Health Classifications: {result['advanced_classification']['health_classifications']}")
```

## Configuration Examples

### LSTM Predictor Configuration
```python
from ai.lstm_predictor import LSTMLoadPredictor, LSTMConfig

# High-performance configuration
config = LSTMConfig(
    window=15,                    # Larger window for more context
    model_type="lstm",            # Use LSTM (can be "gru", "ensemble", "mlp")
    lstm_units=(128, 64, 32),     # Deeper network
    dropout_rate=0.3,             # Higher dropout for regularization
    epochs=200,                   # More training epochs
    batch_size=64,                # Larger batch size
    learning_rate=0.001,          # Learning rate
    prediction_steps=5,           # Predict 5 steps ahead
    ensemble_models=5             # Use 5 ensemble models
)

predictor = LSTMLoadPredictor(config)
```

### Advanced Fuzzy Configuration
```python
from ai.advanced_fuzzy import AdvancedFuzzyClassifier, AdvancedFuzzyConfig

# Custom weight configuration
config = AdvancedFuzzyConfig(
    cpu_weight=0.35,              # Emphasize CPU more
    memory_weight=0.30,           # Emphasize memory
    network_weight=0.15,          # Reduce network importance
    disk_weight=0.10,             # Reduce disk importance
    load_weight=0.10,             # Keep load importance
    adaptive_learning=True,       # Enable adaptive learning
    learning_rate=0.02,           # Faster adaptation
    optimization_iterations=150    # More optimization iterations
)

classifier = AdvancedFuzzyClassifier(config)
```

### Enhanced RL Configuration
```python
from ai.enhanced_rl import EnhancedRLAgent, EnhancedRLConfig

# Performance-focused configuration
config = EnhancedRLConfig(
    use_dqn=True,                 # Enable Deep Q-Network
    experience_replay_size=20000, # Larger replay buffer
    double_dqn=True,              # Use Double DQN
    response_time_weight=0.5,     # Emphasize response time
    load_balance_weight=0.3,      # Balance load importance
    energy_efficiency_weight=0.15, # Reduce energy weight
    availability_weight=0.05,     # Reduce availability weight
    dqn_hidden_layers=(256, 128, 64), # Larger DQN
    dqn_learning_rate=0.0005      # Lower learning rate for stability
)

agent = EnhancedRLAgent(n_actions=5, config=config)
```

## Real-World Usage Scenarios

### Scenario 1: Web Server Load Balancing
```python
# Real-time web server monitoring
def monitor_web_servers():
    while True:
        # Collect current metrics
        server_metrics = collect_server_metrics()
        
        # Get comprehensive analysis
        payload = {
            "server_loads": server_metrics["loads"],
            "multi_metrics": server_metrics["detailed"],
            "objective": "imbalance"
        }
        
        response = requests.post("http://127.0.0.1:5000/analyze/comprehensive", json=payload)
        result = response.json()
        
        best_server = result["best_server"]["index"]
        health_status = result["advanced_classification"]["health_classifications"][best_server]
        
        # Route traffic to best server
        if health_status in ["GOOD", "EXCELLENT"]:
            route_traffic(best_server)
        else:
            # Find alternative healthy server
            for i, health in enumerate(result["advanced_classification"]["health_classifications"]):
                if health in ["GOOD", "EXCELLENT"]:
                    route_traffic(i)
                    break
        
        time.sleep(10)  # Monitor every 10 seconds
```

### Scenario 2: Database Cluster Management
```python
# Database cluster load management
def manage_database_cluster():
    # Get database performance metrics
    db_metrics = collect_database_metrics()
    
    # Use advanced fuzzy classification for health assessment
    payload = {
        "cpu_utilization": db_metrics["cpu"],
        "memory_utilization": db_metrics["memory"],
        "network_io": db_metrics["network_io"],
        "disk_io": db_metrics["disk_io"],
        "load_average": db_metrics["load"]
    }
    
    response = requests.post("http://127.0.0.1:5000/classify/advanced", json=payload)
    result = response.json()
    
    # Make management decisions based on health
    for i, health in enumerate(result["health_classifications"]):
        score = result["health_scores"][i]
        
        if health == "CRITICAL" and score < 0.3:
            # Restart database server
            restart_database_server(i)
        elif health == "POOR" and score < 0.5:
            # Optimize database configuration
            optimize_database_config(i)
        elif health in ["GOOD", "EXCELLENT"]:
            # Normal operation
            continue
```

### Scenario 3: Microservices Orchestration
```python
# Microservices load prediction and scaling
def orchestrate_microservices():
    # Get current service metrics
    service_metrics = collect_service_metrics()
    
    # Predict future load using LSTM
    payload = {
        "server_loads": service_metrics["current_loads"],
        "history": service_metrics["historical_loads"]
    }
    
    response = requests.post("http://127.0.0.1:5000/predict/lstm", json=payload)
    result = response.json()
    
    # Make scaling decisions
    for service_id, predicted_load in result["lstm_prediction"].items():
        if predicted_load > 0.8:
            # Scale up service
            scale_up_service(service_id)
        elif predicted_load < 0.2:
            # Scale down service
            scale_down_service(service_id)
```

## Monitoring and Maintenance

### Health Check Script
```python
def system_health_check():
    endpoints = [
        "/predict/lstm",
        "/classify/advanced", 
        "/analyze/comprehensive"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"http://127.0.0.1:5000{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"  {endpoint}: OK")
            else:
                print(f"  {endpoint}: ERROR - Status {response.status_code}")
        except Exception as e:
            print(f"  {endpoint}: FAILED - {str(e)}")
```

### Performance Monitoring
```python
def monitor_performance():
    import time
    
    test_payload = {
        "server_loads": [0.22, 0.40, 0.85, 0.33, 0.67],
        "history": {"s0": [0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32, 0.34, 0.36]},
        "multi_metrics": {
            "cpu_utilization": [0.22, 0.40, 0.85, 0.33, 0.67],
            "memory_utilization": [0.18, 0.32, 0.68, 0.28, 0.54],
            "network_io": [0.11, 0.20, 0.42, 0.18, 0.35],
            "disk_io": [0.09, 0.16, 0.34, 0.12, 0.27],
            "load_average": [0.22, 0.40, 0.85, 0.33, 0.67]
        }
    }
    
    start_time = time.time()
    response = requests.post("http://127.0.0.1:5000/analyze/comprehensive", json=test_payload)
    end_time = time.time()
    
    print(f"Response time: {(end_time - start_time) * 1000:.2f} ms")
    print(f"Status: {response.status_code}")
```

## Troubleshooting

### Common Issues and Solutions

1. **Backend Not Starting**
   ```bash
   # Check Python version
   python --version
   
   # Install missing dependencies
   pip install -r requirements.txt
   
   # Check for port conflicts
   netstat -ano | findstr :5000
   ```

2. **TensorFlow Import Error**
   ```bash
   # System will automatically fallback to scikit-learn
   # Or install TensorFlow manually:
   pip install tensorflow>=2.13.0
   ```

3. **Memory Issues**
   ```python
   # Reduce model complexity
   config = LSTMConfig(
       window=5,                    # Smaller window
       lstm_units=(32, 16),         # Smaller network
       ensemble_models=1            # Single model
   )
   ```

4. **Slow Response Times**
   ```python
   # Use MLP instead of LSTM for faster inference
   config = LSTMConfig(model_type="mlp")
   
   # Or reduce prediction steps
   config = LSTMConfig(prediction_steps=1)
   ```

## Production Deployment

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "backend/app.py"]
```

### Environment Variables
```bash
# Set production environment
export FLASK_ENV=production
export PYTHONPATH=/app

# Optional: TensorFlow settings
export TF_CPP_MIN_LOG_LEVEL=2
```

### Load Balancer Configuration
```nginx
upstream backend {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Your Phase 2 system is now ready for production deployment with these comprehensive usage examples and deployment instructions!
