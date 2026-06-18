"""
Final Demonstration - Hybrid Fuzzy Logic and Neural Network-based 
Adaptive Workload Balancing System

This script demonstrates the complete system producing the exact JSON output
format specified in the requirements.
"""

import json
from hybrid_workload_system import HybridWorkloadSystem

def demonstrate_system():
    """Demonstrate the system with the exact output format"""
    
    system = HybridWorkloadSystem()
    
    print("=" * 80)
    print("HYBRID FUZZY LOGIC AND NEURAL NETWORK-BASED ADAPTIVE WORKLOAD BALANCING")
    print("FINAL DEMONSTRATION - EXACT JSON OUTPUT FORMAT")
    print("=" * 80)
    
    # Test with 5 servers for comprehensive demonstration
    test_input = {
        "servers": [
            {
                "id": "Server_1",
                "cpu_utilization": 0.48,
                "memory_utilization": 0.42,
                "network_io": 0.25,
                "disk_io": 0.18,
                "load_average": 0.45
            },
            {
                "id": "Server_2",
                "cpu_utilization": 0.95,
                "memory_utilization": 0.92,
                "network_io": 0.75,
                "disk_io": 0.68,
                "load_average": 0.93
            },
            {
                "id": "Server_3",
                "cpu_utilization": 0.32,
                "memory_utilization": 0.28,
                "network_io": 0.16,
                "disk_io": 0.12,
                "load_average": 0.30
            },
            {
                "id": "Server_4",
                "cpu_utilization": 0.58,
                "memory_utilization": 0.52,
                "network_io": 0.35,
                "disk_io": 0.28,
                "load_average": 0.55
            },
            {
                "id": "Server_5",
                "cpu_utilization": 0.25,
                "memory_utilization": 0.22,
                "network_io": 0.12,
                "disk_io": 0.08,
                "load_average": 0.23
            }
        ]
    }
    
    print("\nINPUT SERVER METRICS:")
    print(json.dumps(test_input, indent=2))
    
    # Process through the system
    result = system.process_server_metrics(test_input)
    
    print("\n" + "=" * 80)
    print("FINAL REAL-TIME OUTPUT")
    print("=" * 80)
    
    # Display the complete JSON output in exact format
    print(json.dumps(result, indent=2))
    
    print("\n" + "=" * 80)
    print("SYSTEM ANALYSIS")
    print("=" * 80)
    
    # Analysis of the results
    print(f"Total Servers: {len(test_input['servers'])}")
    print(f"System Status: {result['system_status']}")
    print(f"Overloaded Servers: {len(result['risk_analysis'])}")
    
    health_summary = {}
    for health in result['health_classification'].values():
        health_summary[health] = health_summary.get(health, 0) + 1
    
    print(f"Health Classification Summary: {health_summary}")
    
    total_traffic = sum(int(v.rstrip('%')) for v in result['optimized_request_distribution'].values())
    print(f"Total Traffic Distributed: {total_traffic}%")
    
    print(f"\nPerformance Metrics:")
    for metric, value in result['performance_metrics'].items():
        print(f"  {metric.replace('_', ' ').title()}: {value}")
    
    print(f"\nDecision Summary:")
    print(f"  {result['decision_summary']}")
    
    print("\n" + "=" * 80)
    print("SYSTEM CAPABILITIES DEMONSTRATED")
    print("=" * 80)
    
    capabilities = [
        "Real-time server monitoring",
        "Neural network prediction",
        "Fuzzy logic classification",
        "Adaptive workload balancing", 
        "Overload prevention",
        "Fault tolerance",
        "Intelligent traffic routing",
        "Optimized response time",
        "Production-style server management"
    ]
    
    for capability in capabilities:
        print(f"+ {capability}")
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)
    
    return result

if __name__ == "__main__":
    demonstrate_system()
