"""
Distributed Server Monitoring Agent
Runs on each server to collect and send metrics to central Flask server
"""

import psutil
import time
import requests
import json
import threading
import socket
from datetime import datetime
from typing import Dict, Optional

class ServerAgent:
    """Server monitoring agent that sends live metrics to central server"""
    
    def __init__(self, server_id: str, central_server_url: str = "http://127.0.0.1:5000"):
        self.server_id = server_id
        self.central_server_url = central_server_url
        self.monitoring_active = False
        self.monitoring_thread = None
        self.metrics_history = []
        
    def get_cpu_utilization(self) -> float:
        """Get current CPU utilization"""
        return psutil.cpu_percent(interval=1) / 100.0
    
    def get_memory_utilization(self) -> float:
        """Get current memory utilization"""
        memory = psutil.virtual_memory()
        return memory.percent / 100.0
    
    def get_disk_usage(self) -> float:
        """Get current disk usage"""
        try:
            disk = psutil.disk_usage('/')
            return disk.used / disk.total
        except:
            return 0.5
    
    def get_network_io(self) -> float:
        """Get current network I/O"""
        try:
            network = psutil.net_io_counters()
            if network:
                total_bytes = network.bytes_sent + network.bytes_recv
                # Normalize to 0-1 range
                return min(1.0, (total_bytes / (1024 * 1024 * 100)) % 1.0)
            return 0.1
        except:
            return 0.1
    
    def get_load_average(self) -> float:
        """Get system load average"""
        try:
            # Windows doesn't have loadavg, use CPU as approximation
            cpu_percent = self.get_cpu_utilization()
            # Add variation for realism
            load = cpu_percent + (time.time() % 100) / 1000
            return min(1.0, max(0.0, load))
        except:
            return 0.5
    
    def get_server_metrics(self) -> Dict:
        """Collect all current server metrics"""
        return {
            "server_id": self.server_id,
            "timestamp": datetime.now().isoformat(),
            "cpu_utilization": self.get_cpu_utilization(),
            "memory_utilization": self.get_memory_utilization(),
            "disk_usage": self.get_disk_usage(),
            "network_io": self.get_network_io(),
            "load_average": self.get_load_average(),
            "hostname": socket.gethostname(),
            "ip_address": self.get_local_ip()
        }
    
    def get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def send_metrics_to_central(self, metrics: Dict) -> bool:
        """Send metrics to central Flask server"""
        try:
            response = requests.post(
                f"{self.central_server_url}/update",
                json=metrics,
                timeout=5,
                headers={'Content-Type': 'application/json'}
            )
            return response.status_code == 200
        except Exception as e:
            print(f"[{self.server_id}] Error sending metrics: {e}")
            return False
    
    def start_monitoring(self, interval: int = 3):
        """Start continuous monitoring and reporting"""
        if not self.monitoring_active:
            self.monitoring_active = True
            self.monitoring_thread = threading.Thread(
                target=self._monitoring_loop,
                args=(interval,)
            )
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            
            print(f"[{self.server_id}] Server agent started")
            print(f"[{self.server_id}] Monitoring interval: {interval} seconds")
            print(f"[{self.server_id}] Central server: {self.central_server_url}")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
        print(f"[{self.server_id}] Server agent stopped")
    
    def _monitoring_loop(self, interval: int):
        """Main monitoring loop"""
        consecutive_failures = 0
        max_failures = 5
        
        while self.monitoring_active:
            try:
                # Collect metrics
                metrics = self.get_server_metrics()
                
                # Store in history
                self.metrics_history.append(metrics)
                if len(self.metrics_history) > 100:
                    self.metrics_history.pop(0)
                
                # Send to central server
                success = self.send_metrics_to_central(metrics)
                
                if success:
                    consecutive_failures = 0
                    print(f"[{self.server_id}] Metrics sent successfully")
                else:
                    consecutive_failures += 1
                    print(f"[{self.server_id}] Failed to send metrics ({consecutive_failures}/{max_failures})")
                
                # Stop if too many consecutive failures
                if consecutive_failures >= max_failures:
                    print(f"[{self.server_id}] Too many failures, stopping monitoring")
                    break
                
                time.sleep(interval)
                
            except Exception as e:
                print(f"[{self.server_id}] Monitoring error: {e}")
                time.sleep(interval)
    
    def get_status(self) -> Dict:
        """Get current agent status"""
        return {
            "server_id": self.server_id,
            "monitoring_active": self.monitoring_active,
            "metrics_count": len(self.metrics_history),
            "last_update": self.metrics_history[-1]["timestamp"] if self.metrics_history else None,
            "central_server": self.central_server_url
        }

def create_server_agent(server_id: str, port_offset: int = 0) -> ServerAgent:
    """Create a server agent with simulated different characteristics"""
    
    # Create agent with different central server URL for different servers
    central_url = f"http://127.0.0.1:{5000 + port_offset}"
    agent = ServerAgent(server_id, central_url)
    
    # Simulate different server characteristics by modifying metrics
    original_get_cpu = agent.get_cpu_utilization
    original_get_memory = agent.get_memory_utilization
    
    def modified_cpu():
        base_cpu = original_get_cpu()
        # Add server-specific characteristics
        if "Web" in server_id:
            return min(1.0, base_cpu * 1.2)  # Web servers use more CPU
        elif "Database" in server_id:
            return min(1.0, base_cpu * 0.8)  # Database servers use less CPU
        elif "API" in server_id:
            return min(1.0, base_cpu * 1.1)  # API servers moderate CPU
        else:
            return base_cpu
    
    def modified_memory():
        base_memory = original_get_memory()
        if "Database" in server_id:
            return min(1.0, base_memory * 1.3)  # Database servers use more memory
        elif "Cache" in server_id:
            return min(1.0, base_memory * 1.1)  # Cache servers use more memory
        else:
            return base_memory
    
    agent.get_cpu_utilization = modified_cpu
    agent.get_memory_utilization = modified_memory
    
    return agent

# Demo usage
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Start server monitoring agent')
    parser.add_argument('--server-id', required=True, help='Unique server identifier')
    parser.add_argument('--central-server', default='http://127.0.0.1:5000', 
                       help='Central Flask server URL')
    parser.add_argument('--interval', type=int, default=3, 
                       help='Monitoring interval in seconds')
    
    args = parser.parse_args()
    
    # Create and start agent
    agent = ServerAgent(args.server_id, args.central_server)
    
    print("=" * 60)
    print(f"SERVER AGENT: {args.server_id}")
    print("=" * 60)
    
    # Show initial status
    print(f"\nInitial server status:")
    metrics = agent.get_server_metrics()
    print(f"  CPU: {metrics['cpu_utilization']:.2%}")
    print(f"  Memory: {metrics['memory_utilization']:.2%}")
    print(f"  Disk: {metrics['disk_usage']:.2%}")
    print(f"  Network: {metrics['network_io']:.2%}")
    print(f"  Load: {metrics['load_average']:.2%}")
    print(f"  Hostname: {metrics['hostname']}")
    print(f"  IP: {metrics['ip_address']}")
    
    print(f"\nStarting monitoring agent...")
    print(f"Central server: {args.central_server}")
    print(f"Monitoring interval: {args.interval} seconds")
    
    try:
        agent.start_monitoring(args.interval)
        
        # Keep running
        while True:
            time.sleep(10)
            
    except KeyboardInterrupt:
        print(f"\nStopping {args.server_id} agent...")
        agent.stop_monitoring()
        print("Agent stopped")
