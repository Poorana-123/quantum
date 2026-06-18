"""
Test Dashboard Data Generation
Shows the exact data that will be displayed in the dashboard
"""

import json
from realtime_pc_monitor import RealtimePCMonitor
from hybrid_workload_system import HybridWorkloadSystem

def test_dashboard_data():
    """Generate and display dashboard data"""
    
    print("=" * 80)
    print("DASHBOARD DATA TEST")
    print("Real-time Workload Balancing Dashboard")
    print("=" * 80)
    
    # Initialize systems
    pc_monitor = RealtimePCMonitor()
    workload_system = HybridWorkloadSystem()
    
    # Get current metrics
    print("\n1. YOUR PC CURRENT METRICS:")
    pc_metrics = pc_monitor.get_system_metrics()
    print(f"   CPU: {pc_metrics['cpu_utilization']:.2%}")
    print(f"   Memory: {pc_metrics['memory_utilization']:.2%}")
    print(f"   Network: {pc_metrics['network_io']:.2%}")
    print(f"   Disk: {pc_metrics['disk_io']:.2%}")
    print(f"   Load: {pc_metrics['load_average']:.2%}")
    
    # Get server metrics
    print("\n2. SERVER WORKLOAD ANALYSIS:")
    server_metrics_data = pc_monitor.get_multiple_server_metrics()
    workload_result = workload_system.process_server_metrics(server_metrics_data)
    
    print(f"   System Status: {workload_result['system_status']}")
    print(f"   Response Time: {workload_result['performance_metrics']['response_time']}")
    print(f"   Throughput: {workload_result['performance_metrics']['throughput']}")
    print(f"   Efficiency: {workload_result['performance_metrics']['load_balance_efficiency']}")
    
    print("\n3. SERVER HEALTH CLASSIFICATIONS:")
    for server_id, health in workload_result["health_classification"].items():
        load = workload_result["predicted_load"][server_id]
        traffic = workload_result["optimized_request_distribution"][server_id]
        risk = workload_result["risk_analysis"].get(server_id, "OK")
        
        status_symbol = {
            "EXCELLENT": "+",
            "GOOD": "*",
            "WARNING": "!",
            "CRITICAL": "!"
        }.get(health, "?")
        
        print(f"   {status_symbol} {server_id}:")
        print(f"      Health: {health}")
        print(f"      Load: {load:.3f}")
        print(f"      Traffic: {traffic}")
        print(f"      Risk: {risk}")
    
    print("\n4. ACTIONS TAKEN:")
    critical_actions = {k: v for k, v in workload_result["recommended_action"].items() 
                       if v != "ACCEPT_TRAFFIC"}
    if critical_actions:
        for server_id, action in critical_actions.items():
            print(f"   {server_id}: {action}")
    else:
        print("   All servers operating normally")
    
    print(f"\n5. DECISION SUMMARY:")
    print(f"   {workload_result['decision_summary']}")
    
    # Format complete dashboard data
    dashboard_data = {
        "pc_metrics": pc_metrics,
        "system_status": workload_result["system_status"],
        "servers": [],
        "performance_metrics": workload_result["performance_metrics"],
        "traffic_distribution": workload_result["optimized_request_distribution"],
        "recommended_actions": workload_result["recommended_action"],
        "decision_summary": workload_result["decision_summary"],
        "timestamp": workload_result.get("timestamp", "2026-05-07T12:44:00")
    }
    
    # Format server data for dashboard
    for server_id, health in workload_result["health_classification"].items():
        dashboard_data["servers"].append({
            "id": server_id,
            "health": health,
            "load": workload_result["predicted_load"][server_id],
            "traffic": workload_result["optimized_request_distribution"][server_id],
            "risk": workload_result["risk_analysis"].get(server_id, "OK")
        })
    
    print("\n" + "=" * 80)
    print("COMPLETE DASHBOARD DATA (JSON Format)")
    print("=" * 80)
    print(json.dumps(dashboard_data, indent=2))
    
    print("\n" + "=" * 80)
    print("DASHBOARD FEATURES:")
    print("=" * 80)
    print("+ Real-time PC monitoring (CPU, Memory, Network, Disk)")
    print("+ Live server workload analysis")
    print("+ Interactive charts and visualizations")
    print("+ Auto-refresh every 3 seconds")
    print("+ Beautiful responsive design")
    print("+ Color-coded server health indicators")
    print("+ Traffic distribution visualization")
    print("+ Performance metrics charts")
    print("+ Actions and decisions display")
    
    print("\n" + "=" * 80)
    print("HOW TO RUN DASHBOARD:")
    print("=" * 80)
    print("1. Start the server:")
    print("   python dashboard_server.py")
    print("\n2. Open browser:")
    print("   http://127.0.0.1:5000")
    print("\n3. Dashboard will show:")
    print("   - Your PC's actual resource usage")
    print("   - Real-time workload balancing")
    print("   - Interactive charts")
    print("   - Live updates every 3 seconds")
    
    return dashboard_data

if __name__ == "__main__":
    test_dashboard_data()
