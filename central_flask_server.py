"""
Central Flask Server for Distributed Workload Balancing System
Receives metrics from multiple server agents and provides API endpoints
"""

from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import threading
import time
from typing import Dict, List, Optional
import json

app = Flask(__name__)

class CentralServer:
    """Central server that manages distributed workload balancing"""
    
    def __init__(self):
        self.servers = {}  # server_id -> latest_metrics
        self.server_history = {}  # server_id -> metrics_history
        self.analysis_results = {}  # latest analysis results
        self.last_update = None
        self.lock = threading.Lock()
        
    def update_server_metrics(self, server_id: str, metrics: Dict) -> bool:
        """Update metrics for a specific server"""
        with self.lock:
            try:
                # Add timestamp if not present
                if 'timestamp' not in metrics:
                    metrics['timestamp'] = datetime.now().isoformat()
                
                # Store latest metrics
                self.servers[server_id] = metrics
                
                # Update history
                if server_id not in self.server_history:
                    self.server_history[server_id] = []
                
                self.server_history[server_id].append(metrics)
                
                # Keep only last 100 readings
                if len(self.server_history[server_id]) > 100:
                    self.server_history[server_id].pop(0)
                
                self.last_update = datetime.now()
                
                print(f"[Central] Updated metrics for {server_id}")
                return True
                
            except Exception as e:
                print(f"[Central] Error updating {server_id}: {e}")
                return False
    
    def get_all_servers(self) -> Dict:
        """Get all server metrics"""
        with self.lock:
            return {
                "servers": list(self.servers.values()),
                "count": len(self.servers),
                "last_update": self.last_update.isoformat() if self.last_update else None,
                "timestamp": datetime.now().isoformat()
            }
    
    def get_server_history(self, server_id: str, count: int = 10) -> List:
        """Get history for a specific server"""
        with self.lock:
            if server_id in self.server_history:
                return self.server_history[server_id][-count:]
            return []
    
    def get_server_status(self, server_id: str) -> Optional[Dict]:
        """Get status of a specific server"""
        with self.lock:
            if server_id in self.servers:
                server = self.servers[server_id]
                history_count = len(self.server_history.get(server_id, []))
                
                # Check if server is stale (no updates in 30 seconds)
                last_update = datetime.fromisoformat(server['timestamp'])
                is_stale = (datetime.now() - last_update) > timedelta(seconds=30)
                
                return {
                    **server,
                    "history_count": history_count,
                    "is_stale": is_stale,
                    "status": "offline" if is_stale else "online"
                }
            return None
    
    def remove_server(self, server_id: str) -> bool:
        """Remove a server from monitoring"""
        with self.lock:
            if server_id in self.servers:
                del self.servers[server_id]
                if server_id in self.server_history:
                    del self.server_history[server_id]
                print(f"[Central] Removed server {server_id}")
                return True
            return False
    
    def get_system_overview(self) -> Dict:
        """Get system overview statistics"""
        with self.lock:
            if not self.servers:
                return {
                    "total_servers": 0,
                    "online_servers": 0,
                    "offline_servers": 0,
                    "avg_cpu": 0,
                    "avg_memory": 0,
                    "avg_load": 0,
                    "timestamp": datetime.now().isoformat()
                }
            
            total_servers = len(self.servers)
            online_servers = 0
            offline_servers = 0
            total_cpu = 0
            total_memory = 0
            total_load = 0
            
            for server_id, metrics in self.servers.items():
                last_update = datetime.fromisoformat(metrics['timestamp'])
                is_stale = (datetime.now() - last_update) > timedelta(seconds=30)
                
                if is_stale:
                    offline_servers += 1
                else:
                    online_servers += 1
                    total_cpu += metrics.get('cpu_utilization', 0)
                    total_memory += metrics.get('memory_utilization', 0)
                    total_load += metrics.get('load_average', 0)
            
            return {
                "total_servers": total_servers,
                "online_servers": online_servers,
                "offline_servers": offline_servers,
                "avg_cpu": total_cpu / max(1, online_servers),
                "avg_memory": total_memory / max(1, online_servers),
                "avg_load": total_load / max(1, online_servers),
                "timestamp": datetime.now().isoformat()
            }

# Initialize central server
central_server = CentralServer()

@app.route('/update', methods=['POST'])
def update_metrics():
    """Receive metrics update from server agents"""
    try:
        metrics = request.get_json()
        
        if not metrics or 'server_id' not in metrics:
            return jsonify({"error": "Invalid metrics data"}), 400
        
        server_id = metrics['server_id']
        success = central_server.update_server_metrics(server_id, metrics)
        
        if success:
            return jsonify({
                "status": "success",
                "server_id": server_id,
                "timestamp": datetime.now().isoformat(),
                "total_servers": len(central_server.servers)
            })
        else:
            return jsonify({"error": "Failed to update metrics"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/servers', methods=['GET'])
def get_servers():
    """Get all server metrics"""
    return jsonify(central_server.get_all_servers())

@app.route('/server/<server_id>', methods=['GET'])
def get_server(server_id):
    """Get specific server status"""
    server_status = central_server.get_server_status(server_id)
    if server_status:
        return jsonify(server_status)
    else:
        return jsonify({"error": "Server not found"}), 404

@app.route('/server/<server_id>/history', methods=['GET'])
def get_server_history(server_id):
    """Get server history"""
    count = request.args.get('count', 10, type=int)
    history = central_server.get_server_history(server_id, count)
    return jsonify({
        "server_id": server_id,
        "history": history,
        "count": len(history)
    })

@app.route('/overview', methods=['GET'])
def get_overview():
    """Get system overview"""
    return jsonify(central_server.get_system_overview())

@app.route('/analyze', methods=['GET'])
def analyze_system():
    """Trigger system analysis (placeholder for now)"""
    try:
        # Get current system state
        system_data = central_server.get_all_servers()
        
        if not system_data['servers']:
            return jsonify({
                "error": "No servers available for analysis",
                "timestamp": datetime.now().isoformat()
            }), 404
        
        # This will be enhanced with neural network, fuzzy logic, and QUBO
        analysis = {
            "server_count": system_data['count'],
            "system_status": "ANALYZING",
            "timestamp": datetime.now().isoformat(),
            "servers": system_data['servers']
        }
        
        # Store analysis results
        central_server.analysis_results = analysis
        
        return jsonify(analysis)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    overview = central_server.get_system_overview()
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "servers": overview["total_servers"],
        "online": overview["online_servers"],
        "offline": overview["offline_servers"]
    })

@app.route('/remove/<server_id>', methods=['DELETE'])
def remove_server(server_id):
    """Remove a server from monitoring"""
    success = central_server.remove_server(server_id)
    if success:
        return jsonify({
            "status": "success",
            "server_id": server_id,
            "timestamp": datetime.now().isoformat()
        })
    else:
        return jsonify({"error": "Server not found"}), 404

def start_background_tasks():
    """Start background monitoring tasks"""
    def monitor_loop():
        while True:
            try:
                # Check for stale servers
                current_time = datetime.now()
                stale_servers = []
                
                with central_server.lock:
                    for server_id, metrics in central_server.servers.items():
                        last_update = datetime.fromisoformat(metrics['timestamp'])
                        if (current_time - last_update) > timedelta(seconds=60):
                            stale_servers.append(server_id)
                
                if stale_servers:
                    print(f"[Central] Stale servers detected: {stale_servers}")
                
                time.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                print(f"[Central] Background task error: {e}")
                time.sleep(30)
    
    monitor_thread = threading.Thread(target=monitor_loop)
    monitor_thread.daemon = True
    monitor_thread.start()
    print("[Central] Background monitoring started")

if __name__ == '__main__':
    print("=" * 80)
    print("CENTRAL FLASK SERVER FOR DISTRIBUTED WORKLOAD BALANCING")
    print("=" * 80)
    
    print("\nAPI Endpoints:")
    print("  POST /update - Receive server metrics")
    print("  GET /servers - Get all server metrics")
    print("  GET /server/<id> - Get specific server")
    print("  GET /server/<id>/history - Get server history")
    print("  GET /overview - Get system overview")
    print("  GET /analyze - Trigger system analysis")
    print("  GET /health - Health check")
    print("  DELETE /remove/<id> - Remove server")
    
    print("\nStarting background tasks...")
    start_background_tasks()
    
    print("\nStarting Flask server...")
    print("Access at: http://127.0.0.1:5000")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\nCentral server stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")
