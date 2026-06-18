"""
Fuzzy Logic Decision Engine for Server Health Classification
Classifies server health using fuzzy logic rules
"""

import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime

class FuzzyLogicEngine:
    """Fuzzy logic system for server health classification"""
    
    def __init__(self):
        # Define fuzzy membership functions
        self.excellent_threshold = 0.40
        self.good_threshold = 0.60
        self.warning_threshold = 0.80
        
        # Fuzzy membership parameters
        self.setup_membership_functions()
        
    def setup_membership_functions(self):
        """Setup fuzzy membership functions for load classification"""
        # Load membership functions
        self.load_low = lambda x: max(0, min(1, (0.40 - x) / 0.40))
        self.load_medium = lambda x: max(0, min(1, 
            min((x - 0.20) / 0.20, (0.80 - x) / 0.20)))
        self.load_high = lambda x: max(0, min(1, 
            min((x - 0.50) / 0.20, (1.0 - x) / 0.20)))
        self.load_critical = lambda x: max(0, min(1, (x - 0.70) / 0.30))
        
        # CPU membership functions
        self.cpu_low = lambda x: max(0, min(1, (0.30 - x) / 0.30))
        self.cpu_medium = lambda x: max(0, min(1, 
            min((x - 0.10) / 0.20, (0.70 - x) / 0.20)))
        self.cpu_high = lambda x: max(0, min(1, 
            min((x - 0.50) / 0.30, (1.0 - x) / 0.30)))
        self.cpu_critical = lambda x: max(0, min(1, (x - 0.80) / 0.20))
        
        # Memory membership functions
        self.mem_low = lambda x: max(0, min(1, (0.50 - x) / 0.50))
        self.mem_medium = lambda x: max(0, min(1, 
            min((x - 0.30) / 0.20, (0.80 - x) / 0.20)))
        self.mem_high = lambda x: max(0, min(1, 
            min((x - 0.60) / 0.20, (1.0 - x) / 0.20)))
        self.mem_critical = lambda x: max(0, min(1, (x - 0.85) / 0.15))
        
    def calculate_load_membership(self, load: float) -> Dict[str, float]:
        """Calculate fuzzy membership for load"""
        return {
            "low": self.load_low(load),
            "medium": self.load_medium(load),
            "high": self.load_high(load),
            "critical": self.load_critical(load)
        }
    
    def calculate_cpu_membership(self, cpu: float) -> Dict[str, float]:
        """Calculate fuzzy membership for CPU"""
        return {
            "low": self.cpu_low(cpu),
            "medium": self.cpu_medium(cpu),
            "high": self.cpu_high(cpu),
            "critical": self.cpu_critical(cpu)
        }
    
    def calculate_memory_membership(self, memory: float) -> Dict[str, float]:
        """Calculate fuzzy membership for memory"""
        return {
            "low": self.mem_low(memory),
            "medium": self.mem_medium(memory),
            "high": self.mem_high(memory),
            "critical": self.mem_critical(memory)
        }
    
    def apply_fuzzy_rules(self, load_membership: Dict, cpu_membership: Dict, 
                        memory_membership: Dict) -> Dict[str, float]:
        """Apply fuzzy logic rules for health classification"""
        rules = {
            "excellent": 0.0,
            "good": 0.0,
            "warning": 0.0,
            "critical": 0.0
        }
        
        # Rule 1: IF load is LOW AND cpu is LOW AND memory is LOW THEN EXCELLENT
        rules["excellent"] = min(
            load_membership["low"], 
            cpu_membership["low"], 
            memory_membership["low"]
        )
        
        # Rule 2: IF load is LOW AND cpu is MEDIUM AND memory is MEDIUM THEN GOOD
        rules["good"] = min(
            load_membership["low"], 
            cpu_membership["medium"], 
            memory_membership["medium"]
        )
        
        # Rule 3: IF load is MEDIUM AND cpu is MEDIUM AND memory is MEDIUM THEN GOOD
        rules["good"] = max(rules["good"], min(
            load_membership["medium"], 
            cpu_membership["medium"], 
            memory_membership["medium"]
        ))
        
        # Rule 4: IF load is HIGH OR cpu is HIGH OR memory is HIGH THEN WARNING
        rules["warning"] = max(
            load_membership["high"], 
            cpu_membership["high"], 
            memory_membership["high"]
        )
        
        # Rule 5: IF load is CRITICAL OR cpu is CRITICAL OR memory is CRITICAL THEN CRITICAL
        rules["critical"] = max(
            load_membership["critical"], 
            cpu_membership["critical"], 
            memory_membership["critical"]
        )
        
        return rules
    
    def defuzzify(self, fuzzy_output: Dict[str, float]) -> str:
        """Defuzzify fuzzy output to crisp health classification"""
        # Find the health class with highest membership
        max_membership = max(fuzzy_output.values())
        best_classes = [k for k, v in fuzzy_output.items() if v == max_membership]
        
        # Return the first best class (or use priority order)
        priority_order = ["critical", "warning", "good", "excellent"]
        for health_class in priority_order:
            if health_class in best_classes:
                return health_class.upper()
        
        return "GOOD"  # Default
    
    def classify_server_health(self, metrics: Dict) -> Dict:
        """Classify server health using fuzzy logic"""
        load = metrics.get('load_average', 0.5)
        cpu = metrics.get('cpu_utilization', 0.5)
        memory = metrics.get('memory_utilization', 0.5)
        
        # Calculate fuzzy memberships
        load_membership = self.calculate_load_membership(load)
        cpu_membership = self.calculate_cpu_membership(cpu)
        memory_membership = self.calculate_memory_membership(memory)
        
        # Apply fuzzy rules
        fuzzy_output = self.apply_fuzzy_rules(load_membership, cpu_membership, memory_membership)
        
        # Defuzzify to get crisp classification
        health_class = self.defuzzify(fuzzy_output)
        
        # Calculate health score (0-1, higher is better)
        health_score = self.calculate_health_score(fuzzy_output)
        
        return {
            "server_id": metrics.get('server_id', 'unknown'),
            "health_classification": health_class,
            "health_score": health_score,
            "load": load,
            "cpu": cpu,
            "memory": memory,
            "fuzzy_memberships": {
                "load": load_membership,
                "cpu": cpu_membership,
                "memory": memory_membership
            },
            "rule_outputs": fuzzy_output,
            "timestamp": datetime.now().isoformat()
        }
    
    def calculate_health_score(self, fuzzy_output: Dict[str, float]) -> float:
        """Calculate overall health score from fuzzy output"""
        # Weight different health classes
        weights = {
            "excellent": 1.0,
            "good": 0.75,
            "warning": 0.5,
            "critical": 0.25
        }
        
        weighted_score = sum(
            weights[health] * membership 
            for health, membership in fuzzy_output.items()
        )
        
        total_membership = sum(fuzzy_output.values())
        
        if total_membership > 0:
            return weighted_score / total_membership
        else:
            return 0.5
    
    def detect_overloaded_servers(self, servers_metrics: List[Dict]) -> Dict[str, Dict]:
        """Detect overloaded servers using fuzzy logic"""
        overloaded = {}
        
        for metrics in servers_metrics:
            health_result = self.classify_server_health(metrics)
            
            # Check if server is overloaded
            is_overloaded = (
                health_result["health_classification"] in ["WARNING", "CRITICAL"] or
                health_result["load"] > self.warning_threshold or
                health_result["cpu"] > 0.80 or
                health_result["memory"] > 0.85
            )
            
            if is_overloaded:
                overloaded[metrics['server_id']] = {
                    **health_result,
                    "is_overloaded": True,
                    "overload_reason": self.get_overload_reason(health_result)
                }
        
        return overloaded
    
    def get_overload_reason(self, health_result: Dict) -> str:
        """Get reason for overload"""
        reasons = []
        
        if health_result["load"] > self.warning_threshold:
            reasons.append(f"High load ({health_result['load']:.2f})")
        if health_result["cpu"] > 0.80:
            reasons.append(f"High CPU ({health_result['cpu']:.2%})")
        if health_result["memory"] > 0.85:
            reasons.append(f"High memory ({health_result['memory']:.2%})")
        
        if health_result["health_classification"] == "CRITICAL":
            reasons.append("Critical health status")
        elif health_result["health_classification"] == "WARNING":
            reasons.append("Warning health status")
        
        return ", ".join(reasons) if reasons else "Unknown reason"
    
    def get_system_health_summary(self, servers_metrics: List[Dict]) -> Dict:
        """Get overall system health summary"""
        if not servers_metrics:
            return {
                "total_servers": 0,
                "healthy_servers": 0,
                "warning_servers": 0,
                "critical_servers": 0,
                "system_health": "UNKNOWN",
                "overall_score": 0.0
            }
        
        health_classifications = []
        health_scores = []
        
        for metrics in servers_metrics:
            health_result = self.classify_server_health(metrics)
            health_classifications.append(health_result["health_classification"])
            health_scores.append(health_result["health_score"])
        
        # Count servers by health class
        excellent_count = health_classifications.count("EXCELLENT")
        good_count = health_classifications.count("GOOD")
        warning_count = health_classifications.count("WARNING")
        critical_count = health_classifications.count("CRITICAL")
        
        # Determine overall system health
        if critical_count > 0:
            system_health = "CRITICAL"
        elif warning_count > len(servers_metrics) * 0.3:  # >30% warning
            system_health = "WARNING"
        elif good_count + excellent_count == len(servers_metrics):
            system_health = "HEALTHY"
        else:
            system_health = "STABLE"
        
        return {
            "total_servers": len(servers_metrics),
            "excellent_servers": excellent_count,
            "good_servers": good_count,
            "warning_servers": warning_count,
            "critical_servers": critical_count,
            "healthy_servers": excellent_count + good_count,
            "system_health": system_health,
            "overall_score": np.mean(health_scores) if health_scores else 0.0,
            "timestamp": datetime.now().isoformat()
        }

# Demo and testing
if __name__ == "__main__":
    print("=" * 80)
    print("FUZZY LOGIC DECISION ENGINE")
    print("Server Health Classification System")
    print("=" * 80)
    
    # Create fuzzy logic engine
    fuzzy_engine = FuzzyLogicEngine()
    
    # Test with sample server metrics
    test_servers = [
        {
            "server_id": "Web_Server_1",
            "cpu_utilization": 0.25,
            "memory_utilization": 0.45,
            "load_average": 0.30,
            "disk_usage": 0.40,
            "network_io": 0.35
        },
        {
            "server_id": "Database_Server_1",
            "cpu_utilization": 0.65,
            "memory_utilization": 0.75,
            "load_average": 0.70,
            "disk_usage": 0.80,
            "network_io": 0.45
        },
        {
            "server_id": "API_Server_1",
            "cpu_utilization": 0.85,
            "memory_utilization": 0.90,
            "load_average": 0.88,
            "disk_usage": 0.60,
            "network_io": 0.75
        }
    ]
    
    print("\nClassifying server health...")
    
    for server in test_servers:
        result = fuzzy_engine.classify_server_health(server)
        
        print(f"\n{server['server_id']}:")
        print(f"  Health: {result['health_classification']}")
        print(f"  Score: {result['health_score']:.3f}")
        print(f"  Load: {result['load']:.2f}")
        print(f"  CPU: {result['cpu']:.2%}")
        print(f"  Memory: {result['memory']:.2%}")
        
        if result['health_classification'] in ['WARNING', 'CRITICAL']:
            print(f"  OVERLOADED: {fuzzy_engine.get_overload_reason(result)}")
    
    # Check for overloaded servers
    print("\nDetecting overloaded servers...")
    overloaded = fuzzy_engine.detect_overloaded_servers(test_servers)
    
    if overloaded:
        print(f"Found {len(overloaded)} overloaded servers:")
        for server_id, info in overloaded.items():
            print(f"  {server_id}: {info['overload_reason']}")
    else:
        print("No overloaded servers detected")
    
    # System health summary
    print("\nSystem health summary...")
    summary = fuzzy_engine.get_system_health_summary(test_servers)
    
    print(f"  Total servers: {summary['total_servers']}")
    print(f"  Excellent: {summary['excellent_servers']}")
    print(f"  Good: {summary['good_servers']}")
    print(f"  Warning: {summary['warning_servers']}")
    print(f"  Critical: {summary['critical_servers']}")
    print(f"  System health: {summary['system_health']}")
    print(f"  Overall score: {summary['overall_score']:.3f}")
    
    print("\n" + "=" * 80)
    print("Fuzzy logic engine ready!")
    print("=" * 80)
