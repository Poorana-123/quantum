"""
Enhanced Flask Server with Dashboard Integration
Serves the HTML dashboard and provides real-time API endpoints
"""

from flask import Flask, render_template, send_from_directory, jsonify
from realtime_pc_monitor import RealtimePCMonitor
from hybrid_workload_system import HybridWorkloadSystem
import threading
import time
import os

app = Flask(__name__)

# Global instances
pc_monitor = RealtimePCMonitor()
workload_system = HybridWorkloadSystem()

@app.route('/')
def dashboard():
    """Serve the main dashboard page"""
    return send_from_directory('.', 'dashboard.html')

@app.route('/metrics')
def get_metrics():
    """Get real-time system metrics"""
    try:
        metrics = pc_monitor.get_multiple_server_metrics()
        return jsonify(metrics)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/workload-analysis')
def get_workload_analysis():
    """Get workload balancing analysis"""
    try:
        # Get current metrics
        metrics_data = pc_monitor.get_multiple_server_metrics()
        
        # Process through workload system
        result = workload_system.process_server_metrics(metrics_data)
        result["timestamp"] = metrics_data["timestamp"]
        result["pc_metrics"] = metrics_data["pc_metrics"]
        
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        current_metrics = pc_monitor.get_system_metrics()
        return jsonify({
            "status": "healthy",
            "timestamp": current_metrics["timestamp"],
            "monitoring_active": pc_monitor.monitoring_active,
            "pc_cpu": f"{current_metrics['cpu_utilization']:.2%}",
            "pc_memory": f"{current_metrics['memory_utilization']:.2%}"
        })
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

@app.route('/dashboard-data')
def get_dashboard_data():
    """Get all dashboard data in one call"""
    try:
        # Get metrics
        metrics_data = pc_monitor.get_multiple_server_metrics()
        
        # Process through workload system
        workload_result = workload_system.process_server_metrics(metrics_data)
        workload_result["timestamp"] = metrics_data["timestamp"]
        workload_result["pc_metrics"] = metrics_data["pc_metrics"]
        
        # Format for dashboard
        dashboard_data = {
            "pc_metrics": metrics_data["pc_metrics"],
            "system_status": workload_result["system_status"],
            "servers": [],
            "performance_metrics": workload_result["performance_metrics"],
            "traffic_distribution": workload_result["optimized_request_distribution"],
            "recommended_actions": workload_result["recommended_action"],
            "decision_summary": workload_result["decision_summary"],
            "timestamp": workload_result["timestamp"]
        }
        
        # Format server data
        for server_id, health in workload_result["health_classification"].items():
            dashboard_data["servers"].append({
                "id": server_id,
                "health": health,
                "load": workload_result["predicted_load"][server_id],
                "traffic": workload_result["optimized_request_distribution"][server_id],
                "risk": workload_result["risk_analysis"].get(server_id, "OK")
            })
        
        return jsonify(dashboard_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def start_background_monitoring():
    """Start background monitoring thread"""
    def monitor_loop():
        while True:
            try:
                # Get metrics every 2 seconds
                pc_monitor.get_system_metrics()
                time.sleep(2)
            except Exception as e:
                print(f"Background monitoring error: {e}")
                time.sleep(5)
    
    monitor_thread = threading.Thread(target=monitor_loop)
    monitor_thread.daemon = True
    monitor_thread.start()
    print("Background monitoring started")

if __name__ == '__main__':
    print("=" * 80)
    print("REAL-TIME WORKLOAD BALANCING DASHBOARD SERVER")
    print("=" * 80)
    
    # Check if dashboard.html exists
    if not os.path.exists('dashboard.html'):
        print("Error: dashboard.html not found!")
        print("Please ensure dashboard.html is in the same directory.")
    else:
        print("Dashboard file found: dashboard.html")
    
    # Show initial PC status
    print("\nYOUR PC CURRENT STATUS:")
    try:
        current = pc_monitor.get_system_metrics()
        print(f"  CPU: {current['cpu_utilization']:.2%}")
        print(f"  Memory: {current['memory_utilization']:.2%}")
        print(f"  Network: {current['network_io']:.2%}")
        print(f"  Disk: {current['disk_io']:.2%}")
        print(f"  Load: {current['load_average']:.2%}")
    except Exception as e:
        print(f"Error getting PC status: {e}")
    
    print("\nStarting Flask server...")
    print("Access the dashboard at: http://127.0.0.1:5000")
    print("API endpoints:")
    print("  GET / - Main dashboard")
    print("  GET /metrics - Raw system metrics")
    print("  GET /workload-analysis - Workload balancing analysis")
    print("  GET /dashboard-data - Complete dashboard data")
    print("  GET /health - Health check")
    
    print("\nFeatures:")
    print("  - Real-time PC monitoring")
    print("  - Live workload balancing")
    print("  - Interactive charts")
    print("  - Auto-refresh every 3 seconds")
    print("  - Beautiful visual interface")
    
    # Start background monitoring
    start_background_monitoring()
    
    print("\n" + "=" * 80)
    print("Dashboard Server Starting...")
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("=" * 80)
    
    # Start Flask app
    try:
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\nDashboard server stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")
