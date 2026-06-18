"""
Real-time Workload Integration System
Connects actual PC monitoring to workload balancing system
"""

import json
import time
import threading
from datetime import datetime
from realtime_pc_monitor import RealtimePCMonitor
from hybrid_workload_system import HybridWorkloadSystem

class RealtimeWorkloadIntegration:
    """Integration of real PC monitoring with workload balancing"""
    
    def __init__(self):
        self.pc_monitor = RealtimePCMonitor()
        self.workload_system = HybridWorkloadSystem()
        self.monitoring_active = False
        self.results_history = []
        self.monitoring_thread = None
        
    def start_realtime_integration(self, interval: int = 3):
        """Start real-time integration monitoring"""
        if not self.monitoring_active:
            self.monitoring_active = True
            self.monitoring_thread = threading.Thread(
                target=self._integration_loop,
                args=(interval,)
            )
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            
            print("=" * 80)
            print("REAL-TIME WORKLOAD INTEGRATION SYSTEM")
            print("Using your PC's actual system resources")
            print("=" * 80)
            print(f"Monitoring interval: {interval} seconds")
            print("Open applications to see real workload changes!")
            print("-" * 80)
    
    def stop_integration(self):
        """Stop real-time integration"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
        print("Real-time integration stopped")
    
    def _integration_loop(self, interval: int):
        """Main integration loop"""
        while self.monitoring_active:
            try:
                # Get real PC metrics
                pc_metrics = self.pc_monitor.get_system_metrics()
                
                # Get simulated server metrics based on PC
                server_metrics_data = self.pc_monitor.get_multiple_server_metrics()
                
                # Process through workload system
                workload_result = self.workload_system.process_server_metrics(server_metrics_data)
                
                # Add PC metrics to result
                workload_result["pc_metrics"] = pc_metrics
                workload_result["timestamp"] = datetime.now().isoformat()
                
                # Store result
                self.results_history.append(workload_result)
                if len(self.results_history) > 100:
                    self.results_history.pop(0)
                
                # Display real-time results
                self._display_integration_results(workload_result)
                
                time.sleep(interval)
                
            except Exception as e:
                print(f"Integration error: {e}")
                time.sleep(interval)
    
    def _display_integration_results(self, result: dict):
        """Display integration results"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        pc_metrics = result["pc_metrics"]
        
        print(f"\n[{timestamp}] REAL-TIME WORKLOAD ANALYSIS")
        print("-" * 60)
        
        # Show PC metrics
        print(f"YOUR PC STATUS:")
        print(f"  CPU: {pc_metrics['cpu_utilization']:.2%} | "
              f"Memory: {pc_metrics['memory_utilization']:.2%} | "
              f"Network: {pc_metrics['network_io']:.2%} | "
              f"Disk: {pc_metrics['disk_io']:.2%}")
        
        # Show server analysis
        print(f"\nSERVER WORKLOAD DISTRIBUTION:")
        for server_id, health in result["health_classification"].items():
            load = result["predicted_load"][server_id]
            traffic = result["optimized_request_distribution"][server_id]
            risk = "OVERLOADED" if server_id in result["risk_analysis"] else "OK"
            
            status_symbol = "!" if health == "CRITICAL" else "+" if health == "EXCELLENT" else "*"
            print(f"  {status_symbol} {server_id}: {health} | Load={load:.2f} | Traffic={traffic} | Risk={risk}")
        
        # Show system overview
        print(f"\nSYSTEM PERFORMANCE:")
        print(f"  Status: {result['system_status']}")
        print(f"  Response Time: {result['performance_metrics']['response_time']}")
        print(f"  Throughput: {result['performance_metrics']['throughput']}")
        print(f"  Efficiency: {result['performance_metrics']['load_balance_efficiency']}")
        
        # Show actions taken
        critical_actions = {k: v for k, v in result["recommended_action"].items() 
                          if v != "ACCEPT_TRAFFIC"}
        if critical_actions:
            print(f"\nACTIONS TAKEN:")
            for server_id, action in critical_actions.items():
                print(f"  {server_id}: {action}")
        
        print("-" * 60)
    
    def get_current_analysis(self) -> dict:
        """Get current workload analysis"""
        server_metrics_data = self.pc_monitor.get_multiple_server_metrics()
        result = self.workload_system.process_server_metrics(server_metrics_data)
        result["pc_metrics"] = self.pc_monitor.get_system_metrics()
        result["timestamp"] = datetime.now().isoformat()
        return result
    
    def get_historical_data(self, count: int = 10) -> list:
        """Get historical analysis data"""
        return self.results_history[-count:] if self.results_history else []
    
    def force_analysis(self):
        """Force immediate analysis"""
        result = self.get_current_analysis()
        print("\nFORCED WORKLOAD ANALYSIS:")
        print(json.dumps(result, indent=2))
        return result

# Demo the integration
if __name__ == "__main__":
    print("Initializing Real-time Workload Integration...")
    
    integration = RealtimeWorkloadIntegration()
    
    # Show current status
    print("\nCURRENT SYSTEM STATUS:")
    current = integration.get_current_analysis()
    
    print(f"PC Metrics:")
    pc = current["pc_metrics"]
    print(f"  CPU: {pc['cpu_utilization']:.2%}")
    print(f"  Memory: {pc['memory_utilization']:.2%}")
    print(f"  Network: {pc['network_io']:.2%}")
    print(f"  Disk: {pc['disk_io']:.2%}")
    
    print(f"\nWorkload Analysis:")
    print(f"  System Status: {current['system_status']}")
    print(f"  Response Time: {current['performance_metrics']['response_time']}")
    print(f"  Throughput: {current['performance_metrics']['throughput']}")
    
    print(f"\nServer Health:")
    for server_id, health in current["health_classification"].items():
        load = current["predicted_load"][server_id]
        traffic = current["optimized_request_distribution"][server_id]
        print(f"  {server_id}: {health} (Load: {load:.2f}, Traffic: {traffic})")
    
    # Start real-time monitoring
    print(f"\nStarting 15-second real-time integration...")
    print("Try opening Chrome, VS Code, or other apps to see changes!")
    
    integration.start_realtime_integration(interval=3)
    
    # Run for 15 seconds
    time.sleep(15)
    
    # Stop monitoring
    integration.stop_integration()
    
    # Show summary
    print(f"\nINTEGRATION SUMMARY:")
    history = integration.get_historical_data(5)
    if history:
        print(f"Last 5 readings:")
        for i, result in enumerate(history):
            timestamp = result.get("timestamp", "Unknown")
            status = result.get("system_status", "Unknown")
            cpu = result.get("pc_metrics", {}).get("cpu_utilization", 0)
            print(f"  {i+1}. {timestamp}: Status={status}, CPU={cpu:.2%}")
    
    print(f"\n" + "=" * 80)
    print("REAL-TIME WORKLOAD INTEGRATION DEMO COMPLETE")
    print("Your PC's actual resources were monitored and analyzed!")
    print("=" * 80)
