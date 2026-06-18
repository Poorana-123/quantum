"""
Real-time Workload Balancing System
Connects to real servers and provides live workload balancing
"""

import json
import time
import threading
from datetime import datetime
from hybrid_workload_system import HybridWorkloadSystem
from realtime_server_connector import RealtimeServerConnector

class RealtimeWorkloadSystem:
    """Real-time workload balancing system with live server connections"""
    
    def __init__(self):
        self.connector = RealtimeServerConnector()
        self.workload_system = HybridWorkloadSystem()
        self.monitoring_active = False
        self.auto_balancing_active = False
        self.monitoring_thread = None
        self.balancing_thread = None
        self.results_history = []
        
    def add_server(self, server_id: str, endpoint: str = None):
        """Add a server to monitor and balance"""
        self.connector.add_server(server_id, endpoint)
        print(f"Added server {server_id} to monitoring")
    
    def start_realtime_monitoring(self, interval: int = 5):
        """Start real-time monitoring and workload balancing"""
        if not self.monitoring_active:
            self.monitoring_active = True
            self.auto_balancing_active = True
            
            # Start monitoring thread
            self.monitoring_thread = threading.Thread(
                target=self._realtime_monitoring_loop,
                args=(interval,)
            )
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            
            # Start balancing thread
            self.balancing_thread = threading.Thread(
                target=self._auto_balancing_loop,
                args=(interval,)
            )
            self.balancing_thread.daemon = True
            self.balancing_thread.start()
            
            print(f"Started real-time workload balancing (interval: {interval}s)")
    
    def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring_active = False
        self.auto_balancing_active = False
        
        if self.monitoring_thread:
            self.monitoring_thread.join()
        if self.balancing_thread:
            self.balancing_thread.join()
        
        print("Stopped real-time monitoring")
    
    def _realtime_monitoring_loop(self, interval: int):
        """Real-time monitoring loop"""
        while self.monitoring_active:
            try:
                # Get current server metrics
                metrics_data = self.connector.get_metrics_as_dict()
                
                if metrics_data["servers"]:
                    # Process through workload system
                    result = self.workload_system.process_server_metrics(metrics_data)
                    
                    # Store result
                    result["timestamp"] = datetime.now().isoformat()
                    self.results_history.append(result)
                    
                    # Keep only last 100 results
                    if len(self.results_history) > 100:
                        self.results_history.pop(0)
                    
                    # Display real-time results
                    self._display_realtime_results(result)
                
                time.sleep(interval)
                
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                time.sleep(interval)
    
    def _auto_balancing_loop(self, interval: int):
        """Auto-balancing loop for continuous optimization"""
        while self.auto_balancing_active:
            try:
                if self.results_history:
                    latest_result = self.results_history[-1]
                    
                    # Check if rebalancing is needed
                    if self._should_rebalance(latest_result):
                        print(f"[AUTO-BALANCE] Rebalancing detected...")
                        # The rebalancing is already done in the monitoring loop
                        
                time.sleep(interval * 2)  # Less frequent than monitoring
                
            except Exception as e:
                print(f"Error in balancing loop: {e}")
                time.sleep(interval * 2)
    
    def _should_rebalance(self, result: dict) -> bool:
        """Check if rebalancing is needed"""
        # Check for critical servers
        critical_servers = len(result.get("risk_analysis", {}))
        if critical_servers > 0:
            return True
        
        # Check system status
        status = result.get("system_status", "")
        if status in ["CRITICAL", "DEGRADED"]:
            return True
        
        # Check load balance efficiency
        efficiency = result.get("performance_metrics", {}).get("load_balance_efficiency", "100%")
        efficiency_value = int(efficiency.rstrip('%'))
        if efficiency_value < 80:
            return True
        
        return False
    
    def _display_realtime_results(self, result: dict):
        """Display real-time results in a clean format"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{timestamp}] REAL-TIME WORKLOAD BALANCING RESULTS")
        print("-" * 60)
        
        # Server status summary
        print("SERVER STATUS:")
        for server_id, health in result["health_classification"].items():
            load = result["predicted_load"][server_id]
            distribution = result["optimized_request_distribution"][server_id]
            risk = "OVERLOADED" if server_id in result["risk_analysis"] else "OK"
            print(f"  {server_id}: {health} | Load={load:.2f} | Traffic={distribution} | Risk={risk}")
        
        # System overview
        print(f"\nSYSTEM OVERVIEW:")
        print(f"  Status: {result['system_status']}")
        print(f"  Response Time: {result['performance_metrics']['response_time']}")
        print(f"  Throughput: {result['performance_metrics']['throughput']}")
        print(f"  Efficiency: {result['performance_metrics']['load_balance_efficiency']}")
        
        # Actions taken
        print(f"\nACTIONS:")
        for server_id, action in result["recommended_action"].items():
            if action != "ACCEPT_TRAFFIC":
                print(f"  {server_id}: {action}")
        
        print("-" * 60)
    
    def get_current_status(self) -> dict:
        """Get current system status"""
        if self.results_history:
            return self.results_history[-1]
        else:
            # Get current metrics and process
            metrics_data = self.connector.get_metrics_as_dict()
            if metrics_data["servers"]:
                return self.workload_system.process_server_metrics(metrics_data)
            else:
                return {"error": "No servers connected"}
    
    def get_historical_data(self, count: int = 10) -> list:
        """Get historical results"""
        return self.results_history[-count:] if self.results_history else []
    
    def force_balance(self):
        """Force immediate workload balancing"""
        metrics_data = self.connector.get_metrics_as_dict()
        if metrics_data["servers"]:
            result = self.workload_system.process_server_metrics(metrics_data)
            result["timestamp"] = datetime.now().isoformat()
            self.results_history.append(result)
            
            print("FORCED BALANCING RESULTS:")
            print(json.dumps(result, indent=2))
            return result
        else:
            print("No servers available for balancing")
            return None

# Demo usage
if __name__ == "__main__":
    print("REAL-TIME WORKLOAD BALANCING SYSTEM DEMO")
    print("=" * 60)
    
    # Create real-time system
    realtime_system = RealtimeWorkloadSystem()
    
    # Add servers
    realtime_system.add_server("Web_Server_1")
    realtime_system.add_server("Web_Server_2")
    realtime_system.add_server("API_Server_1")
    realtime_system.add_server("API_Server_2")
    realtime_system.add_server("DB_Server_1")
    
    print(f"Connected {len(realtime_system.connector.connected_servers)} servers")
    
    # Get initial status
    print("\nINITIAL SYSTEM STATUS:")
    initial_status = realtime_system.get_current_status()
    if "error" not in initial_status:
        print(json.dumps(initial_status, indent=2))
    
    # Start real-time monitoring
    print("\nStarting real-time monitoring (10 seconds demo)...")
    realtime_system.start_realtime_monitoring(interval=2)
    
    # Let it run for 10 seconds
    time.sleep(10)
    
    # Stop monitoring
    realtime_system.stop_monitoring()
    
    # Show historical data
    print("\nHISTORICAL DATA (last 5 readings):")
    history = realtime_system.get_historical_data(5)
    for i, result in enumerate(history):
        timestamp = result.get("timestamp", "Unknown")
        status = result.get("system_status", "Unknown")
        print(f"  {i+1}. {timestamp}: {status}")
    
    print("\nDEMO COMPLETE")
