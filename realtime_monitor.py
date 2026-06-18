"""
Real-time Monitoring and Risk Analysis System
Provides continuous server monitoring and risk assessment
"""

import numpy as np
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import time

class RealtimeMonitor:
    """Real-time server monitoring and risk analysis system"""
    
    def __init__(self):
        self.monitoring_history = {}
        self.risk_thresholds = {
            'cpu_critical': 0.85,
            'memory_critical': 0.80,
            'network_critical': 0.75,
            'disk_critical': 0.70,
            'load_critical': 0.80
        }
        self.alert_history = []
        
    def analyze_server_metrics(self, servers_data: List[Dict]) -> Dict[str, Dict]:
        """Analyze real-time server metrics and detect anomalies"""
        server_metrics = {}
        anomalies = {}
        
        for server in servers_data:
            server_id = server['id']
            metrics = {
                'cpu_utilization': server.get('cpu_utilization', 0),
                'memory_utilization': server.get('memory_utilization', 0),
                'network_io': server.get('network_io', 0),
                'disk_io': server.get('disk_io', 0),
                'load_average': server.get('load_average', 0)
            }
            
            server_metrics[server_id] = metrics
            
            # Detect anomalies
            server_anomalies = self._detect_anomalies(server_id, metrics)
            if server_anomalies:
                anomalies[server_id] = server_anomalies
        
        return {
            'server_metrics': server_metrics,
            'anomalies': anomalies,
            'timestamp': datetime.now().isoformat()
        }
    
    def _detect_anomalies(self, server_id: str, metrics: Dict) -> List[str]:
        """Detect anomalies in server metrics"""
        anomalies = []
        
        # Check each metric against thresholds
        if metrics['cpu_utilization'] > self.risk_thresholds['cpu_critical']:
            anomalies.append(f"CPU overload: {metrics['cpu_utilization']:.2f}")
        
        if metrics['memory_utilization'] > self.risk_thresholds['memory_critical']:
            anomalies.append(f"Memory overload: {metrics['memory_utilization']:.2f}")
        
        if metrics['network_io'] > self.risk_thresholds['network_critical']:
            anomalies.append(f"Network congestion: {metrics['network_io']:.2f}")
        
        if metrics['disk_io'] > self.risk_thresholds['disk_critical']:
            anomalies.append(f"Disk I/O bottleneck: {metrics['disk_io']:.2f}")
        
        if metrics['load_average'] > self.risk_thresholds['load_critical']:
            anomalies.append(f"Load average critical: {metrics['load_average']:.2f}")
        
        # Check for sudden spikes (if we have history)
        if server_id in self.monitoring_history:
            history = self.monitoring_history[server_id]
            if len(history) > 1:
                prev_load = history[-1]['load_average']
                current_load = metrics['load_average']
                spike = current_load - prev_load
                
                if spike > 0.3:  # 30% sudden increase
                    anomalies.append(f"Sudden load spike: {spike:.2f}")
        
        return anomalies
    
    def calculate_risk_scores(self, server_metrics: Dict[str, Dict]) -> Dict[str, float]:
        """Calculate risk scores for each server"""
        risk_scores = {}
        
        for server_id, metrics in server_metrics.items():
            # Weighted risk calculation
            cpu_risk = metrics['cpu_utilization'] * 0.3
            memory_risk = metrics['memory_utilization'] * 0.25
            network_risk = metrics['network_io'] * 0.2
            disk_risk = metrics['disk_io'] * 0.15
            load_risk = metrics['load_average'] * 0.1
            
            total_risk = cpu_risk + memory_risk + network_risk + disk_risk + load_risk
            risk_scores[server_id] = round(total_risk, 3)
        
        return risk_scores
    
    def update_monitoring_history(self, server_metrics: Dict[str, Dict]):
        """Update monitoring history for trend analysis"""
        timestamp = datetime.now().isoformat()
        
        for server_id, metrics in server_metrics.items():
            if server_id not in self.monitoring_history:
                self.monitoring_history[server_id] = []
            
            self.monitoring_history[server_id].append({
                'timestamp': timestamp,
                'metrics': metrics.copy()
            })
            
            # Keep only last 100 entries per server
            if len(self.monitoring_history[server_id]) > 100:
                self.monitoring_history[server_id].pop(0)
    
    def detect_failure_patterns(self, server_metrics: Dict[str, Dict]) -> Dict[str, str]:
        """Detect potential failure patterns"""
        failure_patterns = {}
        
        for server_id, metrics in server_metrics.items():
            patterns = []
            
            # Check for cascading failures (multiple critical metrics)
            critical_metrics = 0
            if metrics['cpu_utilization'] > 0.9:
                critical_metrics += 1
            if metrics['memory_utilization'] > 0.85:
                critical_metrics += 1
            if metrics['load_average'] > 0.85:
                critical_metrics += 1
            
            if critical_metrics >= 2:
                patterns.append("CASCADING_FAILURE_RISK")
            
            # Check for resource exhaustion
            if (metrics['cpu_utilization'] > 0.95 and 
                metrics['memory_utilization'] > 0.9):
                patterns.append("RESOURCE_EXHAUSTION")
            
            # Check for I/O bottleneck
            if (metrics['disk_io'] > 0.8 and 
                metrics['network_io'] > 0.8):
                patterns.append("IO_BOTTLENECK")
            
            if patterns:
                failure_patterns[server_id] = patterns[0]  # Take the most critical
        
        return failure_patterns
    
    def generate_alerts(self, anomalies: Dict, risk_scores: Dict, 
                       failure_patterns: Dict) -> List[Dict]:
        """Generate alerts for critical conditions"""
        alerts = []
        
        # High risk alerts
        for server_id, risk_score in risk_scores.items():
            if risk_score > 0.8:
                alerts.append({
                    'server_id': server_id,
                    'severity': 'HIGH',
                    'type': 'HIGH_RISK',
                    'message': f'Server {server_id} has high risk score: {risk_score:.3f}',
                    'timestamp': datetime.now().isoformat()
                })
        
        # Anomaly alerts
        for server_id, server_anomalies in anomalies.items():
            for anomaly in server_anomalies:
                alerts.append({
                    'server_id': server_id,
                    'severity': 'MEDIUM',
                    'type': 'ANOMALY',
                    'message': f'Server {server_id}: {anomaly}',
                    'timestamp': datetime.now().isoformat()
                })
        
        # Failure pattern alerts
        for server_id, pattern in failure_patterns.items():
            alerts.append({
                'server_id': server_id,
                'severity': 'CRITICAL',
                'type': 'FAILURE_PATTERN',
                'message': f'Server {server_id}: {pattern}',
                'timestamp': datetime.now().isoformat()
            })
        
        # Store alerts in history
        self.alert_history.extend(alerts)
        if len(self.alert_history) > 1000:
            self.alert_history = self.alert_history[-1000:]
        
        return alerts
    
    def get_system_health_indicators(self, server_metrics: Dict[str, Dict]) -> Dict[str, float]:
        """Calculate overall system health indicators"""
        if not server_metrics:
            return {'overall_health': 0.0, 'avg_load': 0.0, 'resource_utilization': 0.0}
        
        # Calculate averages
        avg_cpu = np.mean([m['cpu_utilization'] for m in server_metrics.values()])
        avg_memory = np.mean([m['memory_utilization'] for m in server_metrics.values()])
        avg_network = np.mean([m['network_io'] for m in server_metrics.values()])
        avg_disk = np.mean([m['disk_io'] for m in server_metrics.values()])
        avg_load = np.mean([m['load_average'] for m in server_metrics.values()])
        
        # Overall health (inverse of average utilization)
        overall_health = max(0, 1 - (avg_cpu + avg_memory + avg_load) / 3)
        
        # Resource utilization (weighted average)
        resource_utilization = (avg_cpu * 0.4 + avg_memory * 0.3 + 
                               avg_network * 0.2 + avg_disk * 0.1)
        
        return {
            'overall_health': round(overall_health, 3),
            'avg_load': round(avg_load, 3),
            'resource_utilization': round(resource_utilization, 3)
        }

# Test the realtime monitor
if __name__ == "__main__":
    monitor = RealtimeMonitor()
    
    # Test data
    test_servers = [
        {
            "id": "Server_1",
            "cpu_utilization": 0.45,
            "memory_utilization": 0.38,
            "network_io": 0.22,
            "disk_io": 0.15,
            "load_average": 0.42
        },
        {
            "id": "Server_2",
            "cpu_utilization": 0.92,
            "memory_utilization": 0.88,
            "network_io": 0.65,
            "disk_io": 0.55,
            "load_average": 0.91
        },
        {
            "id": "Server_3",
            "cpu_utilization": 0.28,
            "memory_utilization": 0.25,
            "network_io": 0.14,
            "disk_io": 0.10,
            "load_average": 0.30
        }
    ]
    
    # Analyze metrics
    analysis = monitor.analyze_server_metrics(test_servers)
    print("Server Metrics Analysis:")
    for server_id, metrics in analysis['server_metrics'].items():
        print(f"  {server_id}: {metrics}")
    
    # Risk scores
    risk_scores = monitor.calculate_risk_scores(analysis['server_metrics'])
    print(f"\nRisk Scores: {risk_scores}")
    
    # Failure patterns
    failure_patterns = monitor.detect_failure_patterns(analysis['server_metrics'])
    print(f"\nFailure Patterns: {failure_patterns}")
    
    # Alerts
    alerts = monitor.generate_alerts(analysis['anomalies'], risk_scores, failure_patterns)
    print(f"\nGenerated {len(alerts)} alerts:")
    for alert in alerts[:3]:  # Show first 3
        print(f"  {alert['severity']}: {alert['message']}")
    
    # System health
    health_indicators = monitor.get_system_health_indicators(analysis['server_metrics'])
    print(f"\nSystem Health: {health_indicators}")
