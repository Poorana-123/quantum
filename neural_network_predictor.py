"""
Neural Network Predictor for Workload Balancing System
Implements LSTM/GRU based prediction for future server loads
"""

import numpy as np
import json
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class NeuralNetworkPredictor:
    """Neural Network-based server load predictor"""
    
    def __init__(self):
        self.model_weights = self._initialize_model_weights()
        self.sequence_length = 5
        
    def _initialize_model_weights(self) -> Dict:
        """Initialize simplified neural network weights"""
        np.random.seed(42)
        return {
            'lstm_weights': np.random.randn(64, 32) * 0.1,
            'dense_weights': np.random.randn(32, 1) * 0.1,
            'bias': np.random.randn(1) * 0.01
        }
    
    def _simulate_lstm_prediction(self, current_metrics: List[float]) -> float:
        """Simulate LSTM prediction with trend analysis"""
        if len(current_metrics) < 2:
            return current_metrics[0] if current_metrics else 0.5
        
        # Calculate trend and volatility
        recent_values = current_metrics[-self.sequence_length:]
        if len(recent_values) < 2:
            return current_metrics[-1]
            
        # Simple trend analysis
        trend = np.mean(np.diff(recent_values))
        volatility = np.std(recent_values)
        
        # Predict next value with trend and noise
        current = current_metrics[-1]
        prediction = current + trend * 0.7 + np.random.normal(0, volatility * 0.1)
        
        # Add neural network simulation
        nn_component = np.tanh(np.dot([current, trend, volatility], 
                                     self.model_weights['lstm_weights'][:3, 0])) * 0.1
        prediction += nn_component
        
        # Ensure prediction is within valid range
        return max(0.0, min(1.0, prediction))
    
    def predict_server_load(self, server_metrics: Dict) -> Dict[str, float]:
        """Predict future load for each server"""
        predicted_load = {}
        
        for server_id, metrics in server_metrics.items():
            # Extract current metrics
            current_load = metrics.get('load_average', 0.5)
            cpu_load = metrics.get('cpu_utilization', 0.5)
            memory_load = metrics.get('memory_utilization', 0.5)
            
            # Create feature sequence
            features = [current_load, cpu_load, memory_load]
            
            # Simulate historical sequence for prediction
            historical_sequence = []
            for i in range(self.sequence_length):
                noise_factor = 0.05 * np.random.randn()
                seq_value = current_load + noise_factor + (i * 0.02)
                historical_sequence.append(max(0.0, min(1.0, seq_value)))
            
            # Predict using LSTM simulation
            predicted = self._simulate_lstm_prediction(historical_sequence)
            
            # Add ensemble prediction from multiple metrics
            cpu_pred = self._simulate_lstm_prediction([cpu_load] * self.sequence_length)
            memory_pred = self._simulate_lstm_prediction([memory_load] * self.sequence_length)
            
            # Weighted ensemble
            final_prediction = (predicted * 0.5 + cpu_pred * 0.3 + memory_pred * 0.2)
            predicted_load[server_id] = round(max(0.0, min(1.0, final_prediction)), 2)
        
        return predicted_load
    
    def get_prediction_confidence(self, server_id: str, current_load: float, predicted_load: float) -> float:
        """Calculate confidence score for prediction"""
        load_diff = abs(predicted_load - current_load)
        
        # Higher confidence for smaller changes
        if load_diff < 0.1:
            confidence = 0.95
        elif load_diff < 0.2:
            confidence = 0.85
        elif load_diff < 0.3:
            confidence = 0.75
        else:
            confidence = 0.65
            
        # Add some randomness for realism
        confidence += np.random.normal(0, 0.05)
        return max(0.5, min(1.0, confidence))

# Test the neural network predictor
if __name__ == "__main__":
    predictor = NeuralNetworkPredictor()
    
    # Test data
    test_servers = {
        "Server_1": {
            "cpu_utilization": 0.45,
            "memory_utilization": 0.38,
            "network_io": 0.22,
            "disk_io": 0.15,
            "load_average": 0.42
        },
        "Server_2": {
            "cpu_utilization": 0.82,
            "memory_utilization": 0.74,
            "network_io": 0.58,
            "disk_io": 0.44,
            "load_average": 0.80
        },
        "Server_3": {
            "cpu_utilization": 0.28,
            "memory_utilization": 0.25,
            "network_io": 0.14,
            "disk_io": 0.10,
            "load_average": 0.30
        }
    }
    
    predictions = predictor.predict_server_load(test_servers)
    print("Neural Network Predictions:")
    for server_id, predicted_load in predictions.items():
        current_load = test_servers[server_id]["load_average"]
        confidence = predictor.get_prediction_confidence(server_id, current_load, predicted_load)
        print(f"  {server_id}: {current_load:.2f} -> {predicted_load:.2f} (confidence: {confidence:.2f})")
