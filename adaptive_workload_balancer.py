"""
Adaptive Workload Balancer
Integrates neural network prediction, fuzzy logic, and QUBO optimization
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json
import threading
import time

from neural_predictor_v2 import NeuralNetworkPredictor
from fuzzy_logic_engine import FuzzyLogicEngine
from qubo_optimizer import QUBOOptimizer

class AdaptiveWorkloadBalancer:
    """Adaptive workload balancer with AI components"""
    
    def __init__(self):
        self.neural_predictor = NeuralNetworkPredictor()
        self.fuzzy_engine = FuzzyLogicEngine()
        self.qubo_optimizer = QUBOOptimizer()
        
        # System state
        self.servers_history = {}
        self.current_metrics = {}
        self.prediction_results = {}
        self.optimization_results = {}
        self.balancing_history = []
        
        # Configuration
        self.min_history_length = 10
        self.prediction_horizon = 5
        self.rebalance_threshold = 0.15
        self.lock = threading.Lock()
        
    def update_server_metrics(self, server_id: str, metrics: Dict) -> bool:
        """Update metrics for a server"""
        with self.lock:
            try:
                # Add timestamp if not present
                if 'timestamp' not in metrics:
                    metrics['timestamp'] = datetime.now().isoformat()
                
                # Update current metrics
                self.current_metrics[server_id] = metrics
                
                # Update history
                if server_id not in self.servers_history:
                    self.servers_history[server_id] = []
                
                self.servers_history[server_id].append(metrics)
                
                # Keep only last 100 readings
                if len(self.servers_history[server_id]) > 100:
                    self.servers_history[server_id].pop(0)
                
                print(f"[Balancer] Updated metrics for {server_id}")
                return True
                
            except Exception as e:
                print(f"[Balancer] Error updating {server_id}: {e}")
                return False
    
    def predict_workloads(self) -> Dict[str, Dict]:
        """Predict future workloads using neural network"""
        with self.lock:
            try:
                predictions = self.neural_predictor.predict_load_for_servers(
                    self.servers_history
                )
                
                self.prediction_results = predictions
                return predictions
                
            except Exception as e:
                print(f"[Balancer] Prediction error: {e}")
                return {"error": str(e)}
    
    def classify_server_health(self) -> Dict[str, Dict]:
        """Classify server health using fuzzy logic"""
        with self.lock:
            try:
                health_results = {}
                
                for server_id, metrics in self.current_metrics.items():
                    health_result = self.fuzzy_engine.classify_server_health(metrics)
                    health_results[server_id] = health_result
                
                return health_results
                
            except Exception as e:
                print(f"[Balancer] Health classification error: {e}")
                return {"error": str(e)}
    
    def optimize_workload_distribution(self, total_requests: int = 100) -> Dict:
        """Optimize workload distribution using QUBO"""
        with self.lock:
            try:
                # Prepare server data for optimization
                servers_for_optimization = []
                
                for server_id, metrics in self.current_metrics.items():
                    # Get predicted load if available
                    predicted_load = metrics.get('predicted_load', metrics.get('load_average', 0.5))
                    
                    # Get health classification if available
                    health_result = self.prediction_results.get(server_id, {})
                    health_score = health_result.get('health_score', 0.5)
                    health_classification = health_result.get('health_classification', 'GOOD')
                    
                    server_data = {
                        'server_id': server_id,
                        'predicted_load': predicted_load,
                        'health_score': health_score,
                        'health_classification': health_classification,
                        'load_average': metrics.get('load_average', 0.5),
                        'cpu_utilization': metrics.get('cpu_utilization', 0.5),
                        'memory_utilization': metrics.get('memory_utilization', 0.5)
                    }
                    
                    servers_for_optimization.append(server_data)
                
                if not servers_for_optimization:
                    return {"error": "No servers available for optimization"}
                
                # Optimize using QUBO
                optimization_result = self.qubo_optimizer.optimize_workload_allocation(
                    servers_for_optimization, total_requests
                )
                
                self.optimization_results = optimization_result
                return optimization_result
                
            except Exception as e:
                print(f"[Balancer] Optimization error: {e}")
                return {"error": str(e)}
    
    def should_rebalance(self) -> bool:
        """Determine if rebalancing is needed"""
        if not self.optimization_results:
            return False
        
        # Check if any server is overloaded
        overloaded_servers = 0
        total_servers = len(self.current_metrics)
        
        for server_id, metrics in self.current_metrics.items():
            load = metrics.get('load_average', 0.5)
            if load > 0.80:
                overloaded_servers += 1
        
        if overloaded_servers > 0:
            return True
        
        # Check optimization quality
        if 'optimization_metrics' in self.optimization_results:
            metrics = self.optimization_results['optimization_metrics']
            if metrics.get('optimization_quality', 1.0) < 0.7:
                return True
        
        # Check load imbalance
        if total_servers > 1:
            loads = [m.get('load_average', 0.5) for m in self.current_metrics.values()]
            load_std = np.std(loads)
            if load_std > self.rebalance_threshold:
                return True
        
        return False
    
    def get_recommended_actions(self) -> Dict[str, str]:
        """Get recommended actions for each server"""
        actions = {}
        
        if not self.current_metrics:
            return actions
        
        # Get health classifications
        health_results = self.classify_server_health()
        
        for server_id, metrics in self.current_metrics.items():
            health_result = health_results.get(server_id, {})
            health_class = health_result.get('health_classification', 'GOOD')
            load = metrics.get('load_average', 0.5)
            
            # Determine action based on health and load
            if health_class == 'CRITICAL':
                actions[server_id] = 'ISOLATE_AND_REDIRECT_TRAFFIC'
            elif health_class == 'WARNING' or load > 0.75:
                actions[server_id] = 'MONITOR_AND_PREPARE_SCALE'
            elif load > 0.90:
                actions[server_id] = 'REDUCE_LOAD_IMMEDIATELY'
            elif health_class == 'EXCELLENT' and load < 0.40:
                actions[server_id] = 'ACCEPT_MORE_TRAFFIC'
            else:
                actions[server_id] = 'ACCEPT_TRAFFIC'
        
        return actions
    
    def analyze_system(self, total_requests: int = 100) -> Dict:
        """Perform complete system analysis"""
        try:
            # Step 1: Predict workloads
            predictions = self.predict_workloads()
            
            # Step 2: Classify server health
            health_results = self.classify_server_health()
            
            # Step 3: Optimize workload distribution
            optimization_result = self.optimize_workload_distribution(total_requests)
            
            # Step 4: Get recommended actions
            actions = self.get_recommended_actions()
            
            # Step 5: Determine system status
            system_status = self.determine_system_status(health_results)
            
            # Step 6: Detect overloaded servers
            overloaded_servers = self.detect_overloaded_servers(health_results)
            
            # Step 7: Calculate performance metrics
            performance_metrics = self.calculate_performance_metrics(
                health_results, optimization_result
            )
            
            # Step 8: Generate decision summary
            decision_summary = self.generate_decision_summary(
                system_status, health_results, overloaded_servers, optimization_result
            )
            
            # Store in history
            analysis_result = {
                "predicted_load": {
                    server_id: pred.get('predictions', [0])[0] if pred.get('predictions') else 0
                    for server_id, pred in predictions.items()
                    if 'error' not in pred
                },
                "health_classification": {
                    server_id: result.get('health_classification', 'UNKNOWN')
                    for server_id, result in health_results.items()
                    if 'error' not in result
                },
                "optimized_request_distribution": {
                    server_id: f"{percentage:.0f}%"
                    for server_id, percentage in zip(
                        optimization_result.get('servers', []),
                        optimization_result.get('percentage_distribution', [])
                    )
                },
                "risk_analysis": overloaded_servers,
                "system_status": system_status,
                "recommended_action": actions,
                "performance_metrics": performance_metrics,
                "decision_summary": decision_summary,
                "timestamp": datetime.now().isoformat()
            }
            
            # Store in balancing history
            self.balancing_history.append(analysis_result)
            if len(self.balancing_history) > 50:
                self.balancing_history.pop(0)
            
            return analysis_result
            
        except Exception as e:
            print(f"[Balancer] Analysis error: {e}")
            return {"error": str(e)}
    
    def determine_system_status(self, health_results: Dict) -> str:
        """Determine overall system status"""
        if not health_results:
            return "UNKNOWN"
        
        # Count servers by health classification
        critical_count = sum(
            1 for result in health_results.values()
            if result.get('health_classification') == 'CRITICAL'
        )
        warning_count = sum(
            1 for result in health_results.values()
            if result.get('health_classification') == 'WARNING'
        )
        total_servers = len(health_results)
        
        # Determine status
        if critical_count > 0:
            if critical_count >= total_servers * 0.5:
                return "CRITICAL"
            else:
                return "DEGRADED"
        elif warning_count > total_servers * 0.3:
            return "CAUTION"
        else:
            return "STABLE"
    
    def detect_overloaded_servers(self, health_results: Dict) -> Dict:
        """Detect overloaded servers"""
        overloaded = {}
        
        for server_id, result in health_results.items():
            if 'error' not in result:
                health_class = result.get('health_classification')
                load = result.get('load', 0.5)
                
                if health_class in ['WARNING', 'CRITICAL'] or load > 0.80:
                    overloaded[server_id] = {
                        "reason": f"High load ({load:.2f}) and {health_class} health",
                        "severity": "HIGH" if health_class == 'CRITICAL' else "MEDIUM"
                    }
        
        return overloaded
    
    def calculate_performance_metrics(self, health_results: Dict, optimization_result: Dict) -> Dict:
        """Calculate system performance metrics"""
        if not health_results:
            return {
                "response_time": "N/A",
                "throughput": "N/A", 
                "load_balance_efficiency": "N/A",
                "fault_tolerance": "DISABLED"
            }
        
        # Calculate average response time (simplified model)
        avg_load = np.mean([
            result.get('load', 0.5) for result in health_results.values()
            if 'error' not in result
        ])
        
        if avg_load < 0.3:
            response_time = f"{int(50 + avg_load * 100)} ms"
        elif avg_load < 0.6:
            response_time = f"{int(100 + avg_load * 200)} ms"
        else:
            response_time = f"{int(200 + avg_load * 400)} ms"
        
        # Calculate throughput (simplified model)
        healthy_servers = sum(
            1 for result in health_results.values()
            if result.get('health_classification') in ['EXCELLENT', 'GOOD']
        )
        total_servers = len(health_results)
        
        if healthy_servers > 0:
            throughput = f"{int(100 * healthy_servers / total_servers)} req/sec"
        else:
            throughput = "0 req/sec"
        
        # Calculate load balance efficiency
        if 'optimization_metrics' in optimization_result:
            efficiency = optimization_result['optimization_metrics'].get('load_balance', 0.0)
            load_balance_efficiency = f"{int(efficiency * 100)}%"
        else:
            load_balance_efficiency = "75%"
        
        # Fault tolerance status
        critical_count = sum(
            1 for result in health_results.values()
            if result.get('health_classification') == 'CRITICAL'
        )
        fault_tolerance = "ENABLED" if critical_count < total_servers else "DISABLED"
        
        return {
            "response_time": response_time,
            "throughput": throughput,
            "load_balance_efficiency": load_balance_efficiency,
            "fault_tolerance": fault_tolerance
        }
    
    def generate_decision_summary(self, system_status: str, health_results: Dict, 
                            overloaded_servers: Dict, optimization_result: Dict) -> str:
        """Generate decision summary"""
        total_servers = len(health_results)
        critical_count = sum(
            1 for result in health_results.values()
            if result.get('health_classification') == 'CRITICAL'
        )
        warning_count = sum(
            1 for result in health_results.values()
            if result.get('health_classification') == 'WARNING'
        )
        
        if system_status == "CRITICAL":
            return f"System in CRITICAL state with {critical_count} servers failing. Immediate action required."
        elif system_status == "DEGRADED":
            return f"System DEGRADED with {critical_count} critical servers. Traffic redistribution initiated."
        elif system_status == "CAUTION":
            return f"System operating with CAUTION due to {warning_count} servers in warning state. Load balancing adjusted."
        elif overloaded_servers:
            return f"System STABLE but {len(overloaded_servers)} servers overloaded. Optimization applied to prevent failures."
        else:
            return f"All {total_servers} servers operating within normal parameters. System load balanced optimally."
    
    def get_system_status(self) -> Dict:
        """Get current system status"""
        with self.lock:
            return {
                "servers_count": len(self.current_metrics),
                "servers": list(self.current_metrics.keys()),
                "last_analysis": self.balancing_history[-1] if self.balancing_history else None,
                "prediction_available": len(self.prediction_results) > 0,
                "optimization_available": len(self.optimization_results) > 0,
                "balancing_history_count": len(self.balancing_history),
                "timestamp": datetime.now().isoformat()
            }

# Demo and testing
if __name__ == "__main__":
    print("=" * 80)
    print("ADAPTIVE WORKLOAD BALANCER")
    print("Integrated AI System for Dynamic Load Balancing")
    print("=" * 80)
    
    # Create balancer
    balancer = AdaptiveWorkloadBalancer()
    
    # Simulate server metrics
    sample_servers = [
        {
            "server_id": "Web_Server_1",
            "cpu_utilization": 0.25,
            "memory_utilization": 0.45,
            "load_average": 0.30,
            "disk_usage": 0.40,
            "network_io": 0.35,
            "timestamp": datetime.now().isoformat()
        },
        {
            "server_id": "Database_Server_1",
            "cpu_utilization": 0.65,
            "memory_utilization": 0.75,
            "load_average": 0.70,
            "disk_usage": 0.80,
            "network_io": 0.45,
            "timestamp": datetime.now().isoformat()
        },
        {
            "server_id": "API_Server_1",
            "cpu_utilization": 0.85,
            "memory_utilization": 0.90,
            "load_average": 0.88,
            "disk_usage": 0.60,
            "network_io": 0.75,
            "timestamp": datetime.now().isoformat()
        },
        {
            "server_id": "Cache_Server_1",
            "cpu_utilization": 0.35,
            "memory_utilization": 0.55,
            "load_average": 0.40,
            "disk_usage": 0.45,
            "network_io": 0.50,
            "timestamp": datetime.now().isoformat()
        }
    ]
    
    print(f"\nLoading {len(sample_servers)} servers...")
    
    # Update server metrics
    for server in sample_servers:
        balancer.update_server_metrics(server['server_id'], server)
    
    # Add some history (simulate)
    for server_id in balancer.current_metrics.keys():
        for i in range(15):
            historical_metrics = balancer.current_metrics[server_id].copy()
            historical_metrics['timestamp'] = (
                datetime.now() - timedelta(minutes=15-i)
            ).isoformat()
            
            # Add some variation
            historical_metrics['load_average'] += np.random.normal(0, 0.05)
            historical_metrics['cpu_utilization'] += np.random.normal(0, 0.03)
            historical_metrics['memory_utilization'] += np.random.normal(0, 0.02)
            
            balancer.servers_history[server_id].append(historical_metrics)
    
    print(f"Added historical data for servers")
    
    # Perform complete analysis
    print(f"\nPerforming complete system analysis...")
    analysis_result = balancer.analyze_system(total_requests=100)
    
    if 'error' not in analysis_result:
        print(f"\nANALYSIS RESULTS:")
        
        print(f"\nSystem Status: {analysis_result['system_status']}")
        
        print(f"\nPredicted Loads:")
        for server_id, load in analysis_result['predicted_load'].items():
            print(f"  {server_id}: {load:.3f}")
        
        print(f"\nHealth Classifications:")
        for server_id, health in analysis_result['health_classification'].items():
            print(f"  {server_id}: {health}")
        
        print(f"\nOptimized Distribution:")
        for server_id, traffic in analysis_result['optimized_request_distribution'].items():
            print(f"  {server_id}: {traffic}")
        
        print(f"\nRecommended Actions:")
        for server_id, action in analysis_result['recommended_action'].items():
            if action != 'ACCEPT_TRAFFIC':
                print(f"  {server_id}: {action}")
        
        print(f"\nRisk Analysis:")
        if analysis_result['risk_analysis']:
            for server_id, risk in analysis_result['risk_analysis'].items():
                print(f"  {server_id}: {risk['reason']}")
        else:
            print("  No overloaded servers detected")
        
        print(f"\nPerformance Metrics:")
        perf = analysis_result['performance_metrics']
        print(f"  Response Time: {perf['response_time']}")
        print(f"  Throughput: {perf['throughput']}")
        print(f"  Load Balance Efficiency: {perf['load_balance_efficiency']}")
        print(f"  Fault Tolerance: {perf['fault_tolerance']}")
        
        print(f"\nDecision Summary:")
        print(f"  {analysis_result['decision_summary']}")
        
    else:
        print(f"Analysis failed: {analysis_result['error']}")
    
    print(f"\n" + "=" * 80)
    print("Adaptive workload balancer ready!")
    print("=" * 80)
