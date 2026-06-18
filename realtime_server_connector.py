"""
Real-time Server Connector for Workload Balancing System
Connects to actual servers and provides live metrics
"""

import json
import time
import random
import threading
from datetime import datetime
from typing import Dict, List, Optional
import requests
from dataclasses import dataclass

@dataclass
class ServerMetrics:
    """Data class for server metrics"""
    id: str
    cpu_utilization: float
    memory_utilization: float
    network_io: float
    disk_io: float
    load_average: float
    timestamp: str

class RealtimeServerConnector:
    """Real-time server data connector"""
    
    def __init__(self):
        self.connected_servers = {}
        self.monitoring_active = False
        self.update_interval = 5  # seconds
        self.monitoring_thread = None
        
    def add_server(self, server_id: str, endpoint: str = None):
        """Add a server to monitor"""
        if endpoint is None:
            # Simulate server with realistic metrics
            self.connected_servers[server_id] = {
                'endpoint': None,
                'simulated': True,
                'base_cpu': random.uniform(0.2, 0.8),
                'base_memory': random.uniform(0.3, 0.7),
                'base_network': random.uniform(0.1, 0.6),
                'base_disk': random.uniform(0.1, 0.5),
                'base_load': random.uniform(0.2, 0.7)
            }
        else:
            self.connected_servers[server_id] = {
                'endpoint': endpoint,
                'simulated': False
            }
    
    def get_server_metrics(self, server_id: str) -> Optional[ServerMetrics]:
        """Get current metrics for a specific server"""
        if server_id not in self.connected_servers:
            return None
        
        server_info = self.connected_servers[server_id]
        
        if server_info['simulated']:
            # Generate realistic simulated metrics
            base_cpu = server_info['base_cpu']
            base_memory = server_info['base_memory']
            base_network = server_info['base_network']
            base_disk = server_info['base_disk']
            base_load = server_info['base_load']
            
            # Add realistic variations
            cpu = max(0.0, min(1.0, base_cpu + random.uniform(-0.1, 0.1)))
            memory = max(0.0, min(1.0, base_memory + random.uniform(-0.08, 0.08)))
            network = max(0.0, min(1.0, base_network + random.uniform(-0.15, 0.15)))
            disk = max(0.0, min(1.0, base_disk + random.uniform(-0.1, 0.1)))
            load = max(0.0, min(1.0, base_load + random.uniform(-0.12, 0.12)))
            
            # Occasionally create spike scenarios
            if random.random() < 0.1:  # 10% chance of spike
                cpu = min(1.0, cpu + random.uniform(0.2, 0.3))
                load = min(1.0, load + random.uniform(0.15, 0.25))
            
            return ServerMetrics(
                id=server_id,
                cpu_utilization=round(cpu, 3),
                memory_utilization=round(memory, 3),
                network_io=round(network, 3),
                disk_io=round(disk, 3),
                load_average=round(load, 3),
                timestamp=datetime.now().isoformat()
            )
        else:
            # Try to connect to real server endpoint
            try:
                response = requests.get(f"{server_info['endpoint']}/metrics", timeout=2)
                if response.status_code == 200:
                    data = response.json()
                    return ServerMetrics(
                        id=server_id,
                        cpu_utilization=data.get('cpu_utilization', 0),
                        memory_utilization=data.get('memory_utilization', 0),
                        network_io=data.get('network_io', 0),
                        disk_io=data.get('disk_io', 0),
                        load_average=data.get('load_average', 0),
                        timestamp=datetime.now().isoformat()
                    )
            except Exception as e:
                print(f"Failed to connect to {server_id}: {e}")
                return None
    
    def get_all_server_metrics(self) -> List[ServerMetrics]:
        """Get metrics for all connected servers"""
        metrics = []
        for server_id in self.connected_servers:
            metric = self.get_server_metrics(server_id)
            if metric:
                metrics.append(metric)
        return metrics
    
    def start_monitoring(self):
        """Start continuous monitoring"""
        if not self.monitoring_active:
            self.monitoring_active = True
            self.monitoring_thread = threading.Thread(target=self._monitor_loop)
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            print(f"Started real-time monitoring for {len(self.connected_servers)} servers")
    
    def stop_monitoring(self):
        """Stop continuous monitoring"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
        print("Stopped real-time monitoring")
    
    def _monitor_loop(self):
        """Monitoring loop for continuous updates"""
        while self.monitoring_active:
            metrics = self.get_all_server_metrics()
            if metrics:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Live Metrics:")
                for metric in metrics:
                    print(f"  {metric.id}: CPU={metric.cpu_utilization:.2f}, "
                          f"MEM={metric.memory_utilization:.2f}, "
                          f"LOAD={metric.load_average:.2f}")
            time.sleep(self.update_interval)
    
    def get_metrics_as_dict(self) -> Dict:
        """Get metrics in dictionary format for workload system"""
        metrics_list = self.get_all_server_metrics()
        return {
            "servers": [
                {
                    "id": metric.id,
                    "cpu_utilization": metric.cpu_utilization,
                    "memory_utilization": metric.memory_utilization,
                    "network_io": metric.network_io,
                    "disk_io": metric.disk_io,
                    "load_average": metric.load_average
                }
                for metric in metrics_list
            ],
            "timestamp": datetime.now().isoformat()
        }

# Demo usage
if __name__ == "__main__":
    connector = RealtimeServerConnector()
    
    # Add simulated servers
    connector.add_server("Server_1")
    connector.add_server("Server_2")
    connector.add_server("Server_3")
    connector.add_server("Server_4")
    connector.add_server("Server_5")
    
    print("Real-time Server Connector Demo")
    print("=" * 50)
    
    # Get current metrics
    metrics = connector.get_all_server_metrics()
    print("Current Server Metrics:")
    for metric in metrics:
        print(f"  {metric.id}: CPU={metric.cpu_utilization:.2f}, "
              f"Memory={metric.memory_utilization:.2f}, "
              f"Network={metric.network_io:.2f}, "
              f"Disk={metric.disk_io:.2f}, "
              f"Load={metric.load_average:.2f}")
    
    # Get metrics in workload system format
    workload_data = connector.get_metrics_as_dict()
    print(f"\nWorkload System Input Format:")
    print(json.dumps(workload_data, indent=2))
