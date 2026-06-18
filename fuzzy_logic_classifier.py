"""
Fuzzy Logic Classification System for Workload Balancing
Implements the exact classification rules specified in requirements
"""

import numpy as np
from typing import Dict, List, Tuple
import math

class FuzzyLogicClassifier:
    """Fuzzy Logic-based server health classifier"""
    
    def __init__(self):
        self.classification_rules = {
            'EXCELLENT': {'threshold': 0.40, 'upper_bound': 0.40},
            'GOOD': {'lower_bound': 0.40, 'upper_bound': 0.60},
            'WARNING': {'lower_bound': 0.60, 'upper_bound': 0.80},
            'CRITICAL': {'threshold': 0.80, 'lower_bound': 0.80}
        }
    
    def _calculate_membership_degrees(self, load: float) -> Dict[str, float]:
        """Calculate fuzzy membership degrees for each classification"""
        degrees = {}
        
        # EXCELLENT membership (triangular: peak at 0, zero at 0.4)
        if load <= 0.2:
            degrees['EXCELLENT'] = 1.0
        elif load <= 0.4:
            degrees['EXCELLENT'] = (0.4 - load) / 0.2
        else:
            degrees['EXCELLENT'] = 0.0
        
        # GOOD membership (triangular: peak at 0.5, zero at 0.4 and 0.6)
        if load <= 0.4 or load >= 0.6:
            degrees['GOOD'] = 0.0
        elif load <= 0.5:
            degrees['GOOD'] = (load - 0.4) / 0.1
        else:
            degrees['GOOD'] = (0.6 - load) / 0.1
        
        # WARNING membership (triangular: peak at 0.7, zero at 0.6 and 0.8)
        if load <= 0.6 or load >= 0.8:
            degrees['WARNING'] = 0.0
        elif load <= 0.7:
            degrees['WARNING'] = (load - 0.6) / 0.1
        else:
            degrees['WARNING'] = (0.8 - load) / 0.1
        
        # CRITICAL membership (triangular: peak at 1.0, zero at 0.8)
        if load <= 0.8:
            degrees['CRITICAL'] = 0.0
        elif load <= 0.9:
            degrees['CRITICAL'] = (load - 0.8) / 0.1
        else:
            degrees['CRITICAL'] = 1.0
        
        return degrees
    
    def classify_server_health(self, predicted_loads: Dict[str, float]) -> Dict[str, str]:
        """Classify server health based on predicted loads using exact rules"""
        health_classification = {}
        
        for server_id, predicted_load in predicted_loads.items():
            # Apply exact classification rules from requirements
            if predicted_load < 0.40:
                health = "EXCELLENT"
            elif 0.40 <= predicted_load <= 0.60:
                health = "GOOD"
            elif 0.60 < predicted_load <= 0.80:
                health = "WARNING"
            else:  # predicted_load > 0.80
                health = "CRITICAL"
            
            health_classification[server_id] = health
        
        return health_classification
    
    def get_membership_degrees(self, predicted_loads: Dict[str, float]) -> Dict[str, Dict[str, float]]:
        """Get detailed membership degrees for all servers"""
        membership_degrees = {}
        
        for server_id, predicted_load in predicted_loads.items():
            membership_degrees[server_id] = self._calculate_membership_degrees(predicted_load)
        
        return membership_degrees
    
    def get_health_score(self, health_classification: str) -> float:
        """Convert health classification to numerical score"""
        scores = {
            'EXCELLENT': 1.0,
            'GOOD': 0.75,
            'WARNING': 0.5,
            'CRITICAL': 0.25
        }
        return scores.get(health_classification, 0.0)
    
    def detect_overloaded_servers(self, health_classification: Dict[str, str]) -> Dict[str, str]:
        """Detect overloaded servers based on health classification"""
        risk_analysis = {}
        
        for server_id, health in health_classification.items():
            if health == "CRITICAL":
                risk_analysis[server_id] = "OVERLOADED"
        
        return risk_analysis
    
    def get_server_priority(self, health_classification: str) -> int:
        """Get priority for load balancing (lower number = higher priority)"""
        priorities = {
            'EXCELLENT': 1,
            'GOOD': 2,
            'WARNING': 3,
            'CRITICAL': 4
        }
        return priorities.get(health_classification, 4)

# Test the fuzzy logic classifier
if __name__ == "__main__":
    classifier = FuzzyLogicClassifier()
    
    # Test data with various load levels
    test_loads = {
        "Server_1": 0.48,  # Should be GOOD
        "Server_2": 0.91,  # Should be CRITICAL
        "Server_3": 0.36,  # Should be EXCELLENT
        "Server_4": 0.57,  # Should be GOOD
        "Server_5": 0.29   # Should be EXCELLENT
    }
    
    # Classify servers
    health_classification = classifier.classify_server_health(test_loads)
    
    print("Fuzzy Logic Classification Results:")
    for server_id, health in health_classification.items():
        load = test_loads[server_id]
        score = classifier.get_health_score(health)
        priority = classifier.get_server_priority(health)
        print(f"  {server_id}: Load={load:.2f} -> {health} (Score: {score:.2f}, Priority: {priority})")
    
    # Get membership degrees
    membership_degrees = classifier.get_membership_degrees(test_loads)
    print("\nMembership Degrees for Server_1:")
    for category, degree in membership_degrees["Server_1"].items():
        print(f"  {category}: {degree:.3f}")
    
    # Detect overloaded servers
    risk_analysis = classifier.detect_overloaded_servers(health_classification)
    print(f"\nRisk Analysis: {risk_analysis}")
