"""
Neural Network Prediction Module for Workload Forecasting
Predicts future server loads using LSTM-like neural network
"""

import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import random

class NeuralNetworkPredictor:
    """Neural network for predicting server workloads"""
    
    def __init__(self, sequence_length: int = 10, prediction_horizon: int = 5):
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.weights = self._initialize_weights()
        self.bias = self._initialize_bias()
        self.learning_rate = 0.01
        self.epochs = 100
        
    def _initialize_weights(self) -> Dict[str, np.ndarray]:
        """Initialize neural network weights"""
        return {
            'input_hidden': np.random.randn(5, 20) * 0.1,  # 5 metrics to 20 hidden
            'hidden_output': np.random.randn(20, 1) * 0.1,   # 20 hidden to 1 output
            'lstm_forget': np.random.randn(20, 20) * 0.1,   # LSTM gates
            'lstm_input': np.random.randn(20, 20) * 0.1,
            'lstm_output': np.random.randn(20, 20) * 0.1
        }
    
    def _initialize_bias(self) -> Dict[str, np.ndarray]:
        """Initialize neural network biases"""
        return {
            'hidden': np.zeros(20),
            'output': np.zeros(1),
            'lstm_forget': np.zeros(20),
            'lstm_input': np.zeros(20),
            'lstm_output': np.zeros(20)
        }
    
    def _sigmoid(self, x: np.ndarray) -> np.ndarray:
        """Sigmoid activation function"""
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def _tanh(self, x: np.ndarray) -> np.ndarray:
        """Tanh activation function"""
        return np.tanh(x)
    
    def _extract_features(self, metrics_history: List[Dict]) -> np.ndarray:
        """Extract features from metrics history"""
        if not metrics_history:
            return np.zeros((1, 5))
        
        # Get last sequence_length metrics
        recent_metrics = metrics_history[-self.sequence_length:]
        
        # Pad if not enough data
        while len(recent_metrics) < self.sequence_length:
            recent_metrics.insert(0, recent_metrics[0])
        
        features = []
        for metrics in recent_metrics:
            feature_vector = [
                metrics.get('cpu_utilization', 0.5),
                metrics.get('memory_utilization', 0.5),
                metrics.get('disk_usage', 0.5),
                metrics.get('network_io', 0.5),
                metrics.get('load_average', 0.5)
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def _lstm_forward(self, x: np.ndarray, h_prev: np.ndarray, c_prev: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """LSTM forward pass (simplified)"""
        # LSTM gate operations
        f_gate = self._sigmoid(np.dot(x, self.weights['lstm_forget']) + self.bias['lstm_forget'] + np.dot(h_prev, self.weights['lstm_forget']))
        i_gate = self._sigmoid(np.dot(x, self.weights['lstm_input']) + self.bias['lstm_input'] + np.dot(h_prev, self.weights['lstm_input']))
        o_gate = self._sigmoid(np.dot(x, self.weights['lstm_output']) + self.bias['lstm_output'] + np.dot(h_prev, self.weights['lstm_output']))
        
        # Candidate memory
        g = self._tanh(np.dot(x, self.weights['input_hidden']) + self.bias['hidden'] + np.dot(h_prev, self.weights['input_hidden']))
        
        # Update cell state and hidden state
        c = f_gate * c_prev + i_gate * g
        h = o_gate * self._tanh(c)
        
        return h, c
    
    def forward_pass(self, features: np.ndarray) -> np.ndarray:
        """Forward pass through neural network"""
        batch_size, seq_len, feature_dim = features.shape
        
        # Initialize LSTM states
        h = np.zeros(20)
        c = np.zeros(20)
        
        # Process sequence through LSTM
        for t in range(seq_len):
            x_t = features[:, t, :]  # Input at time t
            h, c = self._lstm_forward(x_t[0], h, c)
        
        # Final output layer
        output = np.dot(h, self.weights['hidden_output']) + self.bias['output']
        
        return self._sigmoid(output)
    
    def predict_future_load(self, metrics_history: List[Dict], steps_ahead: int = None) -> Dict:
        """Predict future server loads"""
        if steps_ahead is None:
            steps_ahead = self.prediction_horizon
        
        if len(metrics_history) < self.sequence_length:
            return {"error": "Insufficient data for prediction"}
        
        features = self._extract_features(metrics_history)
        predictions = []
        confidences = []
        
        # Make predictions for multiple time steps
        current_features = features.copy()
        
        for step in range(steps_ahead):
            prediction = self.forward_pass(current_features)
            predictions.append(float(prediction[0]))
            
            # Calculate confidence based on prediction stability
            if len(predictions) > 1:
                variance = np.var(predictions[-5:])
                confidence = max(0.1, 1.0 - variance)
            else:
                confidence = 0.5
            
            confidences.append(confidence)
            
            # Update features for next prediction (simplified)
            current_features = np.roll(current_features, -1, axis=1)
            current_features[:, -1, :] = [prediction[0]] * 5
        
        # Calculate trend
        if len(predictions) >= 2:
            trend = (predictions[-1] - predictions[0]) / len(predictions)
            trend_direction = "increasing" if trend > 0.01 else "decreasing" if trend < -0.01 else "stable"
        else:
            trend = 0
            trend_direction = "unknown"
        
        return {
            "predictions": predictions,
            "confidences": confidences,
            "trend": trend,
            "trend_direction": trend_direction,
            "prediction_horizon": steps_ahead,
            "timestamp": datetime.now().isoformat()
        }
    
    def predict_load_for_servers(self, servers_history: Dict[str, List[Dict]]) -> Dict[str, Dict]:
        """Predict loads for multiple servers"""
        predictions = {}
        
        for server_id, history in servers_history.items():
            if len(history) >= self.sequence_length:
                server_prediction = self.predict_future_load(history)
                predictions[server_id] = server_prediction
            else:
                predictions[server_id] = {
                    "error": f"Insufficient data for {server_id}",
                    "available_data": len(history),
                    "required": self.sequence_length
                }
        
        return predictions

# Demo
if __name__ == "__main__":
    print("=" * 80)
    print("NEURAL NETWORK PREDICTION MODULE")
    print("=" * 80)
    
    predictor = NeuralNetworkPredictor()
    
    # Generate sample data
    sample_history = []
    for i in range(20):
        metrics = {
            "cpu_utilization": 0.3 + 0.2 * np.sin(i * 0.1),
            "memory_utilization": 0.5 + 0.1 * np.cos(i * 0.15),
            "disk_usage": 0.4 + np.random.normal(0, 0.1),
            "network_io": 0.3 + np.random.normal(0, 0.08),
            "load_average": 0.35 + np.random.normal(0, 0.05),
            "timestamp": datetime.now().isoformat()
        }
        sample_history.append(metrics)
    
    print(f"Generated {len(sample_history)} samples")
    
    # Make predictions
    predictions = predictor.predict_future_load(sample_history)
    
    print(f"Predictions:")
    for i, pred in enumerate(predictions['predictions'][:3]):
        print(f"  Step {i+1}: {pred:.3f}")
    
    print(f"Trend: {predictions['trend_direction']}")
    print("\nNeural network module ready!")
