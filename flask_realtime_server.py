"""
Flask Real-time Server Backend
Provides live system metrics via REST API
"""

from flask import Flask, jsonify, render_template_string
from realtime_pc_monitor import RealtimePCMonitor
from hybrid_workload_system import HybridWorkloadSystem
import threading
import time

app = Flask(__name__)

# Global instances
pc_monitor = RealtimePCMonitor()
workload_system = HybridWorkloadSystem()

@app.route('/')
def home():
    """Home page with system status"""
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Real-time Workload Balancing System</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .status { background: #f0f0f0; padding: 15px; border-radius: 5px; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin: 20px 0; }
        .metric { background: white; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        .refresh-btn { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
    </style>
</head>
<body>
    <h1>Real-time Workload Balancing System</h1>
    <div class="status">
        <h2>System Status: <span id="system-status">Loading...</span></h2>
        <p>Monitoring your PC's actual system resources</p>
        <button class="refresh-btn" onclick="refreshData()">Refresh Data</button>
    </div>
    
    <div class="metrics">
        <div class="metric">
            <h3>PC CPU Usage</h3>
            <p id="cpu-usage">Loading...</p>
        </div>
        <div class="metric">
            <h3>PC Memory Usage</h3>
            <p id="memory-usage">Loading...</p>
        </div>
        <div class="metric">
            <h3>Network I/O</h3>
            <p id="network-usage">Loading...</p>
        </div>
        <div class="metric">
            <h3>Disk I/O</h3>
            <p id="disk-usage">Loading...</p>
        </div>
    </div>
    
    <h2>Server Workload Analysis</h2>
    <div id="workload-results">
        <p>Loading workload analysis...</p>
    </div>
    
    <script>
        function refreshData() {
            fetch('/metrics')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('cpu-usage').textContent = (data.pc_metrics.cpu_utilization * 100).toFixed(1) + '%';
                    document.getElementById('memory-usage').textContent = (data.pc_metrics.memory_utilization * 100).toFixed(1) + '%';
                    document.getElementById('network-usage').textContent = (data.pc_metrics.network_io * 100).toFixed(1) + '%';
                    document.getElementById('disk-usage').textContent = (data.pc_metrics.disk_io * 100).toFixed(1) + '%';
                });
            
            fetch('/workload-analysis')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('system-status').textContent = data.system_status;
                    
                    let resultsHtml = '<h3>Server Health Classifications:</h3>';
                    for (const [server, health] of Object.entries(data.health_classification)) {
                        const load = data.predicted_load[server];
                        const traffic = data.optimized_request_distribution[server];
                        resultsHtml += `<p><strong>${server}:</strong> ${health} (Load: ${load.toFixed(2)}, Traffic: ${traffic})</p>`;
                    }
                    
                    resultsHtml += `<h3>Performance Metrics:</h3>`;
                    resultsHtml += `<p>Response Time: ${data.performance_metrics.response_time}</p>`;
                    resultsHtml += `<p>Throughput: ${data.performance_metrics.throughput}</p>`;
                    resultsHtml += `<p>Efficiency: ${data.performance_metrics.load_balance_efficiency}</p>`;
                    
                    document.getElementById('workload-results').innerHTML = resultsHtml;
                });
        }
        
        // Auto-refresh every 3 seconds
        setInterval(refreshData, 3000);
        refreshData(); // Initial load
    </script>
</body>
</html>
    """)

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
        
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": pc_monitor.get_system_metrics()["timestamp"],
        "monitoring_active": pc_monitor.monitoring_active
    })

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
    print("=" * 60)
    print("FLASK REAL-TIME SERVER BACKEND")
    print("Live System Resource Monitoring")
    print("=" * 60)
    
    # Show initial PC status
    print("\nYOUR PC CURRENT STATUS:")
    current = pc_monitor.get_system_metrics()
    print(f"  CPU: {current['cpu_utilization']:.2%}")
    print(f"  Memory: {current['memory_utilization']:.2%}")
    print(f"  Network: {current['network_io']:.2%}")
    print(f"  Disk: {current['disk_io']:.2%}")
    print(f"  Load: {current['load_average']:.2%}")
    
    print("\nStarting Flask server...")
    print("Access the dashboard at: http://127.0.0.1:5000")
    print("API endpoints:")
    print("  GET /metrics - Raw system metrics")
    print("  GET /workload-analysis - Workload balancing analysis")
    print("  GET /health - Health check")
    
    # Start background monitoring
    start_background_monitoring()
    
    # Start Flask app
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
