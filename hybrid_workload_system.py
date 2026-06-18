"""
Hybrid Fuzzy Logic and Neural Network-based Adaptive Workload Balancing System
Main integration module that combines all components and produces the exact JSON output
"""

import json
import numpy as np
from typing import Dict, List, Any
from datetime import datetime

from neural_network_predictor import NeuralNetworkPredictor
from fuzzy_logic_classifier import FuzzyLogicClassifier
from workload_balancer import WorkloadBalancer
from realtime_monitor import RealtimeMonitor

class HybridWorkloadSystem:
    """
    Advanced real-time Hybrid Fuzzy Logic and Neural Network-based 
    Adaptive Workload Balancing System
    """
    
    def __init__(self):
        self.neural_predictor = NeuralNetworkPredictor()
        self.fuzzy_classifier = FuzzyLogicClassifier()
        self.workload_balancer = WorkloadBalancer()
        self.realtime_monitor = RealtimeMonitor()
        
    def process_server_metrics(self, input_data: Dict) -> Dict:
        """
        Main processing pipeline that takes server metrics and returns
        the exact JSON output format specified in requirements
        """
        # Extract server data
        servers = input_data.get('servers', [])
        
        # Convert to dict format for internal processing
        server_metrics = {}
        for server in servers:
            server_id = server['id']
            server_metrics[server_id] = {
                'cpu_utilization': server.get('cpu_utilization', 0),
                'memory_utilization': server.get('memory_utilization', 0),
                'network_io': server.get('network_io', 0),
                'disk_io': server.get('disk_io', 0),
                'load_average': server.get('load_average', 0)
            }
        
        # Step 1: Neural Network Prediction
        predicted_load = self.neural_predictor.predict_server_load(server_metrics)
        
        # Step 2: Fuzzy Logic Classification
        health_classification = self.fuzzy_classifier.classify_server_health(predicted_load)
        
        # Step 3: Risk Analysis
        risk_analysis = self.fuzzy_classifier.detect_overloaded_servers(health_classification)
        
        # Step 4: Workload Balancing and Distribution
        optimized_request_distribution = self.workload_balancer.calculate_optimal_distribution(
            predicted_load, health_classification
        )
        
        # Step 5: Recommended Actions
        recommended_action = self.workload_balancer.generate_recommended_actions(
            health_classification, risk_analysis
        )
        
        # Step 6: System Status
        system_status = self.workload_balancer.calculate_system_status(health_classification)
        
        # Step 7: Performance Metrics
        performance_metrics = self.workload_balancer.calculate_performance_metrics(
            predicted_load, optimized_request_distribution
        )
        
        # Step 8: Decision Summary
        decision_summary = self.workload_balancer.generate_decision_summary(
            health_classification, risk_analysis, optimized_request_distribution
        )
        
        # Construct final output in exact format
        final_output = {
            "predicted_load": predicted_load,
            "health_classification": health_classification,
            "risk_analysis": risk_analysis,
            "optimized_request_distribution": optimized_request_distribution,
            "recommended_action": recommended_action,
            "system_status": system_status,
            "performance_metrics": performance_metrics,
            "decision_summary": decision_summary
        }
        
        return final_output
    
    def process_real_time_data(self, servers_data: List[Dict]) -> Dict:
        """Process real-time server data with monitoring"""
        # Real-time monitoring
        monitoring_analysis = self.realtime_monitor.analyze_server_metrics(servers_data)
        
        # Convert to input format for main processing
        input_data = {"servers": servers_data}
        
        # Process through main pipeline
        result = self.process_server_metrics(input_data)
        
        # Add monitoring data
        result['monitoring_data'] = {
            'anomalies': monitoring_analysis['anomalies'],
            'risk_scores': self.realtime_monitor.calculate_risk_scores(
                monitoring_analysis['server_metrics']
            ),
            'system_health': self.realtime_monitor.get_system_health_indicators(
                monitoring_analysis['server_metrics']
            ),
            'timestamp': monitoring_analysis['timestamp']
        }
        
        return result
    
    def get_system_info(self) -> Dict:
        """Get system information and capabilities"""
        return {
            "system_name": "Hybrid Fuzzy Logic and Neural Network-based Adaptive Workload Balancing System",
            "version": "1.0.0",
            "capabilities": [
                "Real-time server monitoring",
                "Neural network prediction",
                "Fuzzy logic classification", 
                "Adaptive workload balancing",
                "Overload prevention",
                "Fault tolerance",
                "Intelligent traffic routing",
                "Optimized response time"
            ],
            "classification_rules": {
                "EXCELLENT": "load < 0.40",
                "GOOD": "0.40 to 0.60",
                "WARNING": "0.60 to 0.80",
                "CRITICAL": "> 0.80"
            }
        }

def main():
    """Main function to demonstrate the system"""
    system = HybridWorkloadSystem()
    
    print("=" * 80)
    print("HYBRID FUZZY LOGIC AND NEURAL NETWORK-BASED ADAPTIVE WORKLOAD BALANCING SYSTEM")
    print("=" * 80)
    
    # Example input from requirements
    example_input = {
        "servers": [
            {
                "id": "Server_1",
                "cpu_utilization": 0.45,
                "memory_utilization": 0.38,
                "network_io": 0.22,
                "disk_io": 0.15,
                "load_average": 0.42
            },
            {
                "id": "Server_2",
                "cpu_utilization": 0.82,
                "memory_utilization": 0.74,
                "network_io": 0.58,
                "disk_io": 0.44,
                "load_average": 0.80
            },
            {
                "id": "Server_3",
                "cpu_utilization": 0.28,
                "memory_utilization": 0.25,
                "network_io": 0.14,
                "disk_io": 0.10,
                "load_average": 0.30
            }
        ]
    }
    
    print("\nINPUT DATA:")
    print(json.dumps(example_input, indent=2))
    
    # Process the input
    result = system.process_server_metrics(example_input)
    
    print("\n" + "=" * 80)
    print("FINAL OUTPUT (Exact JSON Format)")
    print("=" * 80)
    
    # Output in exact JSON format as required
    print(json.dumps(result, indent=2))
    
    print("\n" + "=" * 80)
    print("SYSTEM DEMONSTRATION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()
