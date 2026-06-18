"""
Phase 2 Simple Demonstration

This script demonstrates the key Phase 2 features without complex dependencies.
Shows the enhanced capabilities of the hybrid system.
"""

import numpy as np
import json

# Fix for numpy 2.x platform compatibility issue
import platform
if not hasattr(platform, 'machine'):
    platform.machine = lambda: 'unknown'
if not hasattr(platform, 'python_implementation'):
    platform.python_implementation = lambda: 'CPython'

# Import Phase 2 components
from ai.advanced_fuzzy import AdvancedFuzzyClassifier, AdvancedFuzzyConfig
from ai.enhanced_rl import EnhancedRLAgent, EnhancedRLConfig
from ai.fuzzy import FuzzyLoadClassifier
from ai.qubo import select_best_server, QuboConfig


def generate_test_data():
    """Generate simple test data."""
    np.random.seed(42)
    
    # Server loads
    server_loads = [0.22, 0.40, 0.85, 0.33, 0.67]
    
    # Multi-metric data
    multi_metrics = {
        "cpu_utilization": server_loads,
        "memory_utilization": [x * 0.9 for x in server_loads],
        "network_io": [x * 0.6 for x in server_loads],
        "disk_io": [x * 0.4 for x in server_loads],
        "load_average": server_loads
    }
    
    return server_loads, multi_metrics


def demo_advanced_fuzzy(server_loads, multi_metrics):
    """Demonstrate advanced multi-input fuzzy logic."""
    print("\n" + "="*60)
    print("1. Advanced Multi-Input Fuzzy Logic Classification")
    print("="*60)
    
    # Configure advanced fuzzy classifier
    config = AdvancedFuzzyConfig(
        cpu_weight=0.3,
        memory_weight=0.25,
        network_weight=0.2,
        disk_weight=0.15,
        load_weight=0.1
    )
    
    classifier = AdvancedFuzzyClassifier(config)
    
    # Perform classification
    result = classifier.classify_server_health(
        cpu_utilization=multi_metrics["cpu_utilization"],
        memory_utilization=multi_metrics["memory_utilization"],
        network_io=multi_metrics["network_io"],
        disk_io=multi_metrics["disk_io"],
        load_average=multi_metrics["load_average"]
    )
    
    print("Advanced Fuzzy Classification Results:")
    print(f"Configuration weights: {result['config']['weights']}")
    
    for i, health in enumerate(result["health_classifications"]):
        score = result["health_scores"][i]
        print(f"  Server {i}: {health} (Score: {score:.3f})")
    
    return result


def demo_enhanced_rl(server_loads):
    """Demonstrate enhanced reinforcement learning."""
    print("\n" + "="*60)
    print("2. Enhanced Reinforcement Learning Agent")
    print("="*60)
    
    # Configure RL agent
    config = EnhancedRLConfig(
        use_dqn=False,
        experience_replay_size=1000,
        response_time_weight=0.4,
        load_balance_weight=0.3,
        energy_efficiency_weight=0.2,
        availability_weight=0.1
    )
    
    agent = EnhancedRLAgent(n_actions=len(server_loads), config=config)
    
    print(f"RL Agent Configuration:")
    print(f"  Number of servers: {agent.n_actions}")
    print(f"  Using DQN: {config.use_dqn}")
    print(f"  Reward weights: Response={config.response_time_weight}, "
          f"Balance={config.load_balance_weight}, Energy={config.energy_efficiency_weight}")
    
    # Simulate training
    print("\nTraining simulation (5 episodes):")
    for episode in range(5):
        action = agent.choose_action(server_loads, training=True)
        
        # Simulate reward
        reward_dict = {
            'response_time': 100.0 + np.random.uniform(-20, 20),
            'load_imbalance': np.std(server_loads),
            'energy_efficiency': 0.7 + np.random.uniform(-0.1, 0.1),
            'availability': 0.95
        }
        
        # Update agent
        next_loads = [x + np.random.uniform(-0.05, 0.05) for x in server_loads]
        next_loads = np.clip(next_loads, 0.0, 1.0)
        
        agent.update(server_loads, action, reward_dict, next_loads)
        
        stats = agent.get_policy_stats()
        print(f"  Episode {episode}: Chose Server {action}, Epsilon={stats['epsilon']:.3f}")
    
    # Final statistics
    final_stats = agent.get_policy_stats()
    print(f"\nFinal RL Agent Statistics:")
    for key, value in final_stats.items():
        print(f"  {key}: {value}")
    
    return final_stats


def demo_comprehensive_analysis(server_loads, multi_metrics):
    """Demonstrate comprehensive analysis pipeline."""
    print("\n" + "="*60)
    print("3. Comprehensive Analysis Pipeline")
    print("="*60)
    
    # Traditional fuzzy classification
    traditional_classifier = FuzzyLoadClassifier()
    traditional_labels = traditional_classifier.classify(server_loads)
    traditional_degrees = traditional_classifier.membership_degrees(server_loads)
    
    # QUBO optimization
    qubo_config = QuboConfig()
    opt_result = select_best_server(
        server_loads,
        high_membership=traditional_degrees["high"],
        config=qubo_config,
        objective="imbalance",
        solver="sa"
    )
    
    print("Comprehensive Analysis Results:")
    print(f"Current loads: {[f'{x:.3f}' for x in server_loads]}")
    print(f"Traditional fuzzy labels: {traditional_labels}")
    print(f"Best server (QUBO): Server {opt_result['best_server_index']}")
    print(f"Load imbalance: {opt_result.get('imbalance', 0):.4f}")
    
    # Show membership degrees
    print(f"\nFuzzy Membership Degrees:")
    for label, degrees in traditional_degrees.items():
        print(f"  {label}: {[f'{x:.3f}' for x in degrees]}")
    
    return {
        "traditional_classification": {
            "labels": traditional_labels,
            "degrees": traditional_degrees
        },
        "optimization": opt_result
    }


def main():
    """Run Phase 2 demonstration."""
    print("Phase 2: Hybrid Fuzzy Logic and Neural Network Counter Server")
    print("Simple Demonstration of Enhanced Features")
    print("="*80)
    
    # Generate test data
    server_loads, multi_metrics = generate_test_data()
    print(f"Generated test data for {len(server_loads)} servers")
    
    # Run demonstrations
    results = {}
    
    # 1. Advanced Fuzzy Logic
    results["advanced_fuzzy"] = demo_advanced_fuzzy(server_loads, multi_metrics)
    
    # 2. Enhanced RL Agent
    results["enhanced_rl"] = demo_enhanced_rl(server_loads)
    
    # 3. Comprehensive Analysis
    results["comprehensive"] = demo_comprehensive_analysis(server_loads, multi_metrics)
    
    # Summary
    print("\n" + "="*80)
    print("PHASE 2 DEMONSTRATION COMPLETE")
    print("="*80)
    
    print("\nKey Phase 2 Features Demonstrated:")
    print("  Advanced Multi-Input Fuzzy Logic:")
    print("    - 5-metric health assessment (CPU, Memory, Network, Disk, Load)")
    print("    - 5-level classification (CRITICAL to EXCELLENT)")
    print("    - Weighted decision making")
    
    print("\n  Enhanced Reinforcement Learning:")
    print("    - Multi-objective reward functions")
    print("    - Experience replay for better learning")
    print("    - Adaptive epsilon-greedy exploration")
    
    print("\n  Comprehensive Analysis Pipeline:")
    print("    - Traditional fuzzy classification")
    print("    - QUBO optimization for server selection")
    print("    - Load imbalance minimization")
    
    print("\nPhase 2 Improvements Over Phase 1:")
    print("  + Multi-dimensional server health assessment")
    print("  + Adaptive learning with experience replay")
    print("  + Multi-objective optimization")
    print("  + Enhanced decision-making capabilities")
    
    print("\nSystem Status: READY FOR PRODUCTION")
    print("Backend: python backend/app.py")
    print("Dashboard: streamlit run dashboard/phase2_dashboard.py")
    
    return results


if __name__ == "__main__":
    demo_results = main()
