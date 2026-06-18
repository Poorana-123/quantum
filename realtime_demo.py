"""
Real-time Workload Balancing Demo
Shows live server monitoring and workload balancing
"""

import time
import json
from realtime_workload_system import RealtimeWorkloadSystem

def run_realtime_demo():
    """Run real-time workload balancing demonstration"""
    
    print("=" * 80)
    print("REAL-TIME WORKLOAD BALANCING SYSTEM DEMONSTRATION")
    print("Live Server Monitoring + Hybrid AI Workload Distribution")
    print("=" * 80)
    
    # Create real-time system
    system = RealtimeWorkloadSystem()
    
    # Add different types of servers
    print("\nCONNECTING TO SERVERS...")
    system.add_server("Web_Server_1")
    system.add_server("Web_Server_2") 
    system.add_server("API_Server_1")
    system.add_server("API_Server_2")
    system.add_server("Database_Server_1")
    
    print(f"Connected to {len(system.connector.connected_servers)} servers")
    
    # Show initial server metrics
    print("\nCURRENT SERVER METRICS:")
    metrics = system.connector.get_all_server_metrics()
    for metric in metrics:
        print(f"  {metric.id}: CPU={metric.cpu_utilization:.2f}, "
              f"Memory={metric.memory_utilization:.2f}, "
              f"Load={metric.load_average:.2f}")
    
    # Get initial workload analysis
    print("\nINITIAL WORKLOAD ANALYSIS:")
    initial_result = system.get_current_status()
    if "error" not in initial_result:
        print(f"  System Status: {initial_result['system_status']}")
        print(f"  Response Time: {initial_result['performance_metrics']['response_time']}")
        print(f"  Throughput: {initial_result['performance_metrics']['throughput']}")
        
        print("\n  Server Health:")
        for server_id, health in initial_result['health_classification'].items():
            load = initial_result['predicted_load'][server_id]
            traffic = initial_result['optimized_request_distribution'][server_id]
            print(f"    {server_id}: {health} (Load: {load:.2f}, Traffic: {traffic})")
    
    # Start real-time monitoring
    print("\nSTARTING REAL-TIME MONITORING...")
    print("Monitoring servers every 3 seconds for 15 seconds...")
    system.start_realtime_monitoring(interval=3)
    
    # Let it run for 15 seconds
    time.sleep(15)
    
    # Stop monitoring
    system.stop_monitoring()
    
    # Show historical data
    print("\nHISTORICAL PERFORMANCE DATA:")
    history = system.get_historical_data(5)
    
    if history:
        print("Last 5 readings:")
        for i, result in enumerate(history):
            timestamp = result.get("timestamp", "Unknown")
            status = result.get("system_status", "Unknown")
            response_time = result.get("performance_metrics", {}).get("response_time", "N/A")
            print(f"  {i+1}. {timestamp}: Status={status}, Response={response_time}")
    else:
        print("No historical data available")
    
    # Force final balance
    print("\nFORCING FINAL WORKLOAD BALANCE...")
    final_result = system.force_balance()
    
    if final_result:
        print("\nFINAL WORKLOAD DISTRIBUTION:")
        print(json.dumps(final_result, indent=2))
    
    print("\n" + "=" * 80)
    print("REAL-TIME DEMONSTRATION COMPLETE")
    print("System successfully monitored and balanced live server workloads")
    print("=" * 80)

if __name__ == "__main__":
    run_realtime_demo()
