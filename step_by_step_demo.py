"""
Step-by-Step Demonstration of Hybrid Workload Balancing System
Shows each component working individually
"""

import json
from neural_network_predictor import NeuralNetworkPredictor
from fuzzy_logic_classifier import FuzzyLogicClassifier
from workload_balancer import WorkloadBalancer
from realtime_monitor import RealtimeMonitor

def step_by_step_demo():
    """Run system step by step"""
    
    print("=" * 80)
    print("STEP-BY-STEP HYBRID WORKLOAD BALANCING SYSTEM DEMONSTRATION")
    print("=" * 80)
    
    # Test data
    test_servers = [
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
    
    # Convert to dict format
    server_metrics = {}
    for server in test_servers:
        server_id = server['id']
        server_metrics[server_id] = {
            'cpu_utilization': server.get('cpu_utilization', 0),
            'memory_utilization': server.get('memory_utilization', 0),
            'network_io': server.get('network_io', 0),
            'disk_io': server.get('disk_io', 0),
            'load_average': server.get('load_average', 0)
        }
    
    print("\nSTEP 1: INPUT DATA")
    print("-" * 40)
    print(json.dumps(test_servers, indent=2))
    
    print("\nSTEP 2: NEURAL NETWORK PREDICTION")
    print("-" * 40)
    predictor = NeuralNetworkPredictor()
    predicted_load = predictor.predict_server_load(server_metrics)
    print("Predicted Future Load:")
    for server_id, load in predicted_load.items():
        current = server_metrics[server_id]['load_average']
        print(f"  {server_id}: {current:.2f} -> {load:.2f}")
    
    print("\nSTEP 3: FUZZY LOGIC CLASSIFICATION")
    print("-" * 40)
    classifier = FuzzyLogicClassifier()
    health_classification = classifier.classify_server_health(predicted_load)
    print("Health Classifications:")
    for server_id, health in health_classification.items():
        load = predicted_load[server_id]
        print(f"  {server_id}: Load={load:.2f} -> {health}")
    
    print("\nSTEP 4: RISK ANALYSIS")
    print("-" * 40)
    risk_analysis = classifier.detect_overloaded_servers(health_classification)
    print("Risk Analysis:")
    for server_id, risk in risk_analysis.items():
        print(f"  {server_id}: {risk}")
    
    print("\nSTEP 5: WORKLOAD BALANCING")
    print("-" * 40)
    balancer = WorkloadBalancer()
    distribution = balancer.calculate_optimal_distribution(predicted_load, health_classification)
    print("Optimal Traffic Distribution:")
    for server_id, percentage in distribution.items():
        print(f"  {server_id}: {percentage}")
    
    print("\nSTEP 6: RECOMMENDED ACTIONS")
    print("-" * 40)
    actions = balancer.generate_recommended_actions(health_classification, risk_analysis)
    print("Recommended Actions:")
    for server_id, action in actions.items():
        print(f"  {server_id}: {action}")
    
    print("\nSTEP 7: SYSTEM STATUS")
    print("-" * 40)
    system_status = balancer.calculate_system_status(health_classification)
    print(f"Overall System Status: {system_status}")
    
    print("\nSTEP 8: PERFORMANCE METRICS")
    print("-" * 40)
    performance = balancer.calculate_performance_metrics(predicted_load, distribution)
    print("Performance Metrics:")
    for metric, value in performance.items():
        print(f"  {metric.replace('_', ' ').title()}: {value}")
    
    print("\nSTEP 9: FINAL JSON OUTPUT")
    print("-" * 40)
    final_result = {
        "predicted_load": predicted_load,
        "health_classification": health_classification,
        "risk_analysis": risk_analysis,
        "optimized_request_distribution": distribution,
        "recommended_action": actions,
        "system_status": system_status,
        "performance_metrics": performance,
        "decision_summary": balancer.generate_decision_summary(health_classification, risk_analysis, distribution)
    }
    print(json.dumps(final_result, indent=2))
    
    print("\n" + "=" * 80)
    print("STEP-BY-STEP DEMONSTRATION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    step_by_step_demo()
