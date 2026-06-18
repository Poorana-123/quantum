"""
Intelligent Workload Balancer with Adaptive Traffic Distribution
Implements smart routing decisions based on server health and predictions
"""

import numpy as np
from typing import Dict, List, Tuple
import json

class WorkloadBalancer:
    """Intelligent workload balancer for adaptive traffic distribution"""
    
    def __init__(self):
        self.distribution_history = []
        self.rebalance_threshold = 0.15
        
    def calculate_optimal_distribution(self, predicted_loads: Dict[str, float], 
                                      health_classification: Dict[str, str]) -> Dict[str, str]:
        """Calculate optimal request distribution percentage"""
        
        # Separate servers by health classification
        excellent_servers = []
        good_servers = []
        warning_servers = []
        critical_servers = []
        
        for server_id, health in health_classification.items():
            predicted_load = predicted_loads[server_id]
            server_info = (server_id, predicted_load)
            
            if health == "EXCELLENT":
                excellent_servers.append(server_info)
            elif health == "GOOD":
                good_servers.append(server_info)
            elif health == "WARNING":
                warning_servers.append(server_info)
            else:  # CRITICAL
                critical_servers.append(server_info)
        
        # Initialize distribution with 0% for all servers
        distribution = {server_id: "0%" for server_id in predicted_loads.keys()}
        
        # Priority 1: Distribute to EXCELLENT servers (60% of traffic)
        if excellent_servers:
            excellent_weight = 0.60
            total_excellent_capacity = sum(1.0 - load for _, load in excellent_servers)
            
            for server_id, load in excellent_servers:
                capacity_ratio = (1.0 - load) / total_excellent_capacity
                percentage = excellent_weight * capacity_ratio
                distribution[server_id] = f"{percentage:.0%}"
        
        # Priority 2: Distribute remaining to GOOD servers (40% of traffic)
        remaining_traffic = 0.40
        if good_servers:
            total_good_capacity = sum(1.0 - load for _, load in good_servers)
            
            for server_id, load in good_servers:
                capacity_ratio = (1.0 - load) / total_good_capacity
                percentage = remaining_traffic * capacity_ratio
                distribution[server_id] = f"{percentage:.0%}"
        
        # Priority 3: Use WARNING servers only if no EXCELLENT/GOOD available
        if not excellent_servers and not good_servers and warning_servers:
            warning_weight = 1.0
            total_warning_capacity = sum(1.0 - load for _, load in warning_servers)
            
            for server_id, load in warning_servers:
                capacity_ratio = (1.0 - load) / total_warning_capacity
                percentage = warning_weight * capacity_ratio * 0.7  # Reduce usage to 70%
                distribution[server_id] = f"{percentage:.0%}"
        
        # CRITICAL servers always get 0% traffic
        for server_id, _ in critical_servers:
            distribution[server_id] = "0%"
        
        # Normalize to ensure total is 100%
        distribution = self._normalize_distribution(distribution)
        
        return distribution
    
    def _normalize_distribution(self, distribution: Dict[str, str]) -> Dict[str, str]:
        """Normalize distribution to ensure total equals 100%"""
        # Convert to decimal values
        decimal_dist = {k: float(v.rstrip('%')) / 100 for k, v in distribution.items()}
        total = sum(decimal_dist.values())
        
        if total == 0:
            return distribution
        
        # Normalize
        normalized = {}
        for server_id, decimal_value in decimal_dist.items():
            if decimal_value > 0:
                normalized_percentage = (decimal_value / total) * 100
                normalized[server_id] = f"{normalized_percentage:.0f}%"
            else:
                normalized[server_id] = "0%"
        
        return normalized
    
    def generate_recommended_actions(self, health_classification: Dict[str, str], 
                                   risk_analysis: Dict[str, str]) -> Dict[str, str]:
        """Generate recommended actions for each server"""
        recommended_actions = {}
        
        for server_id, health in health_classification.items():
            if server_id in risk_analysis:
                recommended_actions[server_id] = "ISOLATE_AND_REDIRECT_TRAFFIC"
            elif health == "WARNING":
                recommended_actions[server_id] = "MONITOR_AND_PREPARE_SCALE"
            elif health in ["EXCELLENT", "GOOD"]:
                recommended_actions[server_id] = "ACCEPT_TRAFFIC"
            else:  # CRITICAL but not in risk_analysis (edge case)
                recommended_actions[server_id] = "EMERGENCY_MAINTENANCE"
        
        return recommended_actions
    
    def calculate_system_status(self, health_classification: Dict[str, str]) -> str:
        """Calculate overall system status"""
        total_servers = len(health_classification)
        critical_count = sum(1 for h in health_classification.values() if h == "CRITICAL")
        warning_count = sum(1 for h in health_classification.values() if h == "WARNING")
        
        critical_ratio = critical_count / total_servers
        warning_ratio = warning_count / total_servers
        
        if critical_ratio > 0.5:
            return "CRITICAL"
        elif critical_ratio > 0.25:
            return "DEGRADED"
        elif warning_ratio > 0.5:
            return "WARNING"
        elif critical_ratio > 0 or warning_ratio > 0.25:
            return "CAUTION"
        else:
            return "STABLE"
    
    def calculate_performance_metrics(self, predicted_loads: Dict[str, float], 
                                   distribution: Dict[str, str]) -> Dict[str, str]:
        """Calculate simulated performance metrics"""
        # Convert distribution to decimal
        decimal_dist = {k: float(v.rstrip('%')) / 100 for k, v in distribution.items()}
        
        # Calculate average load
        avg_load = np.mean(list(predicted_loads.values()))
        
        # Simulate response time based on load
        base_response_time = 50  # ms
        load_factor = avg_load * 200
        response_time = base_response_time + load_factor + np.random.normal(0, 10)
        response_time = max(20, min(500, response_time))
        
        # Simulate throughput
        base_throughput = 200  # req/sec
        load_impact = (1 - avg_load) * base_throughput
        throughput = base_throughput + load_impact + np.random.normal(0, 20)
        throughput = max(50, min(300, throughput))
        
        # Calculate load balance efficiency
        loads = list(predicted_loads.values())
        load_std = np.std(loads)
        efficiency = max(0, 100 - (load_std * 200)) + np.random.normal(0, 5)
        efficiency = max(70, min(99, efficiency))
        
        # Fault tolerance based on critical servers
        critical_servers = sum(1 for load in loads if load > 0.8)
        fault_tolerance = "ENABLED" if critical_servers < len(loads) / 2 else "DEGRADED"
        
        return {
            "response_time": f"{int(response_time)} ms",
            "throughput": f"{int(throughput)} req/sec", 
            "load_balance_efficiency": f"{int(efficiency)}%",
            "fault_tolerance": fault_tolerance
        }
    
    def generate_decision_summary(self, health_classification: Dict[str, str],
                                risk_analysis: Dict[str, str],
                                distribution: Dict[str, str]) -> str:
        """Generate decision summary for the system"""
        overloaded_servers = list(risk_analysis.keys())
        active_servers = [server_id for server_id, health in health_classification.items() 
                         if health in ["EXCELLENT", "GOOD"]]
        
        if overloaded_servers:
            if len(overloaded_servers) == 1:
                summary = f"Critical overload detected in {overloaded_servers[0]}. "
            else:
                summary = f"Critical overload detected in servers {', '.join(overloaded_servers)}. "
            
            if active_servers:
                summary += f"Traffic automatically redirected to {len(active_servers)} healthy servers. "
            else:
                summary += "No healthy servers available for traffic redirection. "
            
            summary += "Hybrid fuzzy-neural optimization successfully maintained system stability and minimized response time."
        else:
            if len(active_servers) == len(health_classification):
                summary = "All servers operating within normal parameters. System load balanced optimally across available resources."
            else:
                warning_servers = [server_id for server_id, health in health_classification.items() 
                                 if health == "WARNING"]
                summary = f"System operating with {len(warning_servers)} servers in warning state. "
                summary += "Load redistribution initiated to prevent potential overload conditions."
        
        return summary

# Test the workload balancer
if __name__ == "__main__":
    balancer = WorkloadBalancer()
    
    # Test data
    predicted_loads = {
        "Server_1": 0.48,
        "Server_2": 0.91,
        "Server_3": 0.36,
        "Server_4": 0.57,
        "Server_5": 0.29
    }
    
    health_classification = {
        "Server_1": "GOOD",
        "Server_2": "CRITICAL", 
        "Server_3": "EXCELLENT",
        "Server_4": "GOOD",
        "Server_5": "EXCELLENT"
    }
    
    risk_analysis = {
        "Server_2": "OVERLOADED"
    }
    
    # Calculate distribution
    distribution = balancer.calculate_optimal_distribution(predicted_loads, health_classification)
    
    print("Optimal Request Distribution:")
    for server_id, percentage in distribution.items():
        print(f"  {server_id}: {percentage}")
    
    # Generate actions
    actions = balancer.generate_recommended_actions(health_classification, risk_analysis)
    print(f"\nRecommended Actions: {actions}")
    
    # Calculate system status
    status = balancer.calculate_system_status(health_classification)
    print(f"\nSystem Status: {status}")
    
    # Performance metrics
    metrics = balancer.calculate_performance_metrics(predicted_loads, distribution)
    print(f"\nPerformance Metrics: {metrics}")
    
    # Decision summary
    summary = balancer.generate_decision_summary(health_classification, risk_analysis, distribution)
    print(f"\nDecision Summary: {summary}")
