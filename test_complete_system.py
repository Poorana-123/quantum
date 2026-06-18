"""
Test script for the complete Hybrid Workload Balancing System
Tests with the exact scenario from your final output example
"""

import json
from hybrid_workload_system import HybridWorkloadSystem

def test_system_with_5_servers():
    """Test the system with 5 servers to match your final output"""
    
    system = HybridWorkloadSystem()
    
    # Test data that should produce output similar to your final example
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
    
    print("=" * 80)
    print("TESTING HYBRID WORKLOAD BALANCING SYSTEM")
    print("5-Server Scenario - Real-time Production Simulation")
    print("=" * 80)
    
    print("\nINPUT SERVER METRICS:")
    for server in test_input["servers"]:
        print(f"  {server['id']}: CPU={server['cpu_utilization']:.2f}, "
              f"Memory={server['memory_utilization']:.2f}, "
              f"Load={server['load_average']:.2f}")
    
    # Process through the system
    result = system.process_server_metrics(test_input)
    
    print("\n" + "=" * 80)
    print("FINAL SYSTEM OUTPUT")
    print("=" * 80)
    
    # Display the complete JSON output
    print(json.dumps(result, indent=2))
    
    print("\n" + "=" * 80)
    print("SYSTEM ANALYSIS SUMMARY")
    print("=" * 80)
    
    # Analysis of results
    print(f"Total Servers Processed: {len(test_input['servers'])}")
    print(f"Predicted Load Range: {min(result['predicted_load'].values()):.2f} - "
          f"{max(result['predicted_load'].values()):.2f}")
    
    health_counts = {}
    for health in result['health_classification'].values():
        health_counts[health] = health_counts.get(health, 0) + 1
    
    print(f"Health Classification: {health_counts}")
    print(f"Overloaded Servers: {len(result['risk_analysis'])}")
    print(f"System Status: {result['system_status']}")
    print(f"Total Traffic Distributed: {sum(int(v.rstrip('%')) for v in result['optimized_request_distribution'].values())}%")
    
    print(f"\nPerformance Metrics:")
    for metric, value in result['performance_metrics'].items():
        print(f"  {metric.replace('_', ' ').title()}: {value}")
    
    print(f"\nDecision Summary:")
    print(f"  {result['decision_summary']}")
    
    return result

if __name__ == "__main__":
    test_system_with_5_servers()
