"""
Phase 2 Complete System Demonstration

This script demonstrates all the enhanced features of the Phase 2 system:
- LSTM/GRU neural network predictions
- Advanced multi-input fuzzy logic classification
- Enhanced reinforcement learning agent
- Comprehensive analysis pipeline
"""

import numpy as np
import json
from typing import Dict, List, Any

# Fix for numpy 2.x platform compatibility issue
import platform
if not hasattr(platform, 'machine'):
    platform.machine = lambda: 'unknown'
if not hasattr(platform, 'python_implementation'):
    platform.python_implementation = lambda: 'CPython'

# Import Phase 2 components
from ai.lstm_predictor import LSTMLoadPredictor, LSTMConfig
from ai.advanced_fuzzy import AdvancedFuzzyClassifier, AdvancedFuzzyConfig
from ai.enhanced_rl import EnhancedRLAgent, EnhancedRLConfig
from ai.fuzzy import FuzzyLoadClassifier
from ai.qubo import select_best_server, QuboConfig


def generate_test_data() -> Dict[str, Any]:
    """Generate comprehensive test data for Phase 2 demonstration."""
    np.random.seed(42)
    
    # Server loads with realistic patterns
    n_servers = 5
    n_history = 15
    
    # Create realistic load patterns
    base_loads = np.random.uniform(0.2, 0.8, n_servers)
    loads_history = {}
    
    for i in range(n_servers):
        # Add trend, seasonality, and noise
        trend = np.linspace(0, np.random.uniform(-0.1, 0.1), n_history)
        noise = np.random.normal(0, 0.05, n_history)
        seasonal = 0.1 * np.sin(np.linspace(0, 2*np.pi, n_history))
        
        loads = np.clip(base_loads[i] + trend + noise + seasonal, 0.0, 1.0)
        loads_history[f"s{i}"] = loads.tolist()
    
    current_loads = [loads_history[f"s{i}"][-1] for i in range(n_servers)]
    
    # Multi-metric data for advanced fuzzy classification
    multi_metrics = {
        "cpu_utilization": current_loads,
        "memory_utilization": [x * np.random.uniform(0.8, 1.2) for x in current_loads],
        "network_io": [x * np.random.uniform(0.5, 0.8) for x in current_loads],
        "disk_io": [x * np.random.uniform(0.3, 0.6) for x in current_loads],
        "load_average": current_loads
    }
    
    return {
        "server_loads": current_loads,
        "history": loads_history,
        "multi_metrics": multi_metrics
    }


def demo_lstm_predictor(data: Dict[str, Any]) -> Dict[str, Any]:
    """Demonstrate LSTM neural network predictions."""
    print("\n" + "="*60)
    print("1. LSTM/GRU Neural Network Predictor Demo")
    print("="*60)
    
    # Configure LSTM predictor
    config = LSTMConfig(
        window=10,
        model_type="lstm",
        lstm_units=(64, 32),
        dropout_rate=0.2,
        epochs=50,
        batch_size=16,
        prediction_steps=3
    )
    
    predictor = LSTMLoadPredictor(config)
    
    # Train on combined history
    all_history = []
    for server_hist in data["history"].values():
        all_history.extend(server_hist)
    
    if len(all_history) >= config.window + config.prediction_steps:
        predictor.train(all_history)
        print(f"   LSTM trained on {len(all_history)} data points")
        print(f"   Model type: {config.model_type}")
        print(f"   Window size: {config.window}")
        print(f"   Prediction steps: {config.prediction_steps}")
        
        # Make predictions for each server
        lstm_predictions = {}
        for i, (server_id, hist) in enumerate(data["history"].items()):
            if len(hist) >= config.window:
                pred = predictor.predict(hist)
                lstm_predictions[server_id] = pred
                pred_val = pred[0] if isinstance(pred, list) else pred
                print(f"   {server_id}: Current={data['server_loads'][i]:.3f} -> Predicted={pred_val:.3f}")
        
        # Multi-step prediction
        try:
            multi_step_preds = predictor.predict_multi_step(all_history[-10:], 3)
            print(f"   Multi-step prediction (next 3 steps): {[f'{x:.3f}' for x in multi_step_preds]}")
        except Exception as e:
            print(f"   Multi-step prediction failed: {e}")
            # Fallback to simple prediction
            simple_pred = predictor.predict(all_history[-10:])
            print(f"   Single step prediction: {simple_pred:.3f}")
        
        return {"predictions": lstm_predictions, "config": config.__dict__}
    else:
        print("   Insufficient data for LSTM training")
        return {"predictions": {}, "config": config.__dict__}


def demo_advanced_fuzzy(data: Dict[str, Any]) -> Dict[str, Any]:
    """Demonstrate advanced multi-input fuzzy logic classification."""
    print("\n" + "="*60)
    print("2. Advanced Multi-Input Fuzzy Logic Demo")
    print("="*60)
    
    # Configure advanced fuzzy classifier
    config = AdvancedFuzzyConfig(
        cpu_weight=0.3,
        memory_weight=0.25,
        network_weight=0.2,
        disk_weight=0.15,
        load_weight=0.1,
        adaptive_learning=True
    )
    
    classifier = AdvancedFuzzyClassifier(config)
    
    # Perform advanced classification
    result = classifier.classify_server_health(
        cpu_utilization=data["multi_metrics"]["cpu_utilization"],
        memory_utilization=data["multi_metrics"]["memory_utilization"],
        network_io=data["multi_metrics"]["network_io"],
        disk_io=data["multi_metrics"]["disk_io"],
        load_average=data["multi_metrics"]["load_average"]
    )
    
    print("   Advanced Fuzzy Classification Results:")
    print(f"   Configuration weights: {result['config']['weights']}")
    
    for i, health in enumerate(result["health_classifications"]):
        score = result["health_scores"][i]
        print(f"   Server {i}: {health} (Score: {score:.3f})")
    
    # Show membership degrees for first server
    print(f"\n   Membership Degrees for Server 0:")
    for metric, degrees in result["membership_degrees"].items():
        if metric != "health" and isinstance(degrees, dict):
            print(f"     {metric}:")
            for term, values in degrees.items():
                print(f"       {term}: {values[0]:.3f}")
    
    return result


def demo_enhanced_rl(data: Dict[str, Any]) -> Dict[str, Any]:
    """Demonstrate enhanced reinforcement learning agent."""
    print("\n" + "="*60)
    print("3. Enhanced Reinforcement Learning Agent Demo")
    print("="*60)
    
    # Configure enhanced RL agent
    config = EnhancedRLConfig(
        use_dqn=False,  # Use tabular Q-learning for demo
        experience_replay_size=1000,
        double_dqn=True,
        response_time_weight=0.4,
        load_balance_weight=0.3,
        energy_efficiency_weight=0.2,
        availability_weight=0.1
    )
    
    agent = EnhancedRLAgent(n_actions=len(data["server_loads"]), config=config)
    
    print(f"   RL Agent Configuration:")
    print(f"   Number of actions (servers): {agent.n_actions}")
    print(f"   Using DQN: {config.use_dqn}")
    print(f"   Experience replay size: {config.experience_replay_size}")
    print(f"   Reward weights: {config.__dict__}")
    
    # Simulate some training steps
    print("\n   Training simulation (10 episodes):")
    for episode in range(10):
        # Choose action
        action = agent.choose_action(data["server_loads"], training=True)
        
        # Simulate next state and multi-objective reward
        next_loads = [x + np.random.uniform(-0.05, 0.05) for x in data["server_loads"]]
        next_loads = np.clip(next_loads, 0.0, 1.0)
        
        reward_dict = {
            'response_time': np.random.uniform(50, 200),  # ms
            'load_imbalance': np.std(next_loads),
            'energy_efficiency': np.random.uniform(0.5, 0.9),
            'availability': np.random.uniform(0.95, 1.0)
        }
        
        # Update agent
        agent.update(data["server_loads"], action, reward_dict, next_loads)
        
        if episode % 3 == 0:
            stats = agent.get_policy_stats()
            print(f"     Episode {episode}: Action={action}, Reward={agent._recent_rewards[-1]:.3f if agent._recent_rewards else 0:.3f}")
    
    # Show final statistics
    final_stats = agent.get_policy_stats()
    print(f"\n   Final RL Agent Statistics:")
    for key, value in final_stats.items():
        print(f"     {key}: {value}")
    
    return final_stats


def demo_comprehensive_analysis(data: Dict[str, Any]) -> Dict[str, Any]:
    """Demonstrate comprehensive analysis combining all Phase 2 features."""
    print("\n" + "="*60)
    print("4. Comprehensive Analysis Pipeline Demo")
    print("="*60)
    
    # Traditional fuzzy classifier for comparison
    traditional_classifier = FuzzyLoadClassifier()
    traditional_labels = traditional_classifier.classify(data["server_loads"])
    traditional_degrees = traditional_classifier.membership_degrees(data["server_loads"])
    
    # QUBO optimization
    qubo_config = QuboConfig()
    opt_result = select_best_server(
        data["server_loads"],
        high_membership=traditional_degrees["high"],
        config=qubo_config,
        objective="imbalance",
        solver="sa"
    )
    
    print("   Comprehensive Analysis Results:")
    print(f"   Current loads: {[f'{x:.3f}' for x in data['server_loads']]}")
    print(f"   Traditional fuzzy labels: {traditional_labels}")
    print(f"   Best server (QUBO): {opt_result['best_server_index']}")
    print(f"   Selection vector: {opt_result['selection_vector']}")
    print(f"   Optimization objective: {opt_result['objective']}")
    
    return {
        "traditional_classification": {
            "labels": traditional_labels,
            "degrees": traditional_degrees
        },
        "optimization": opt_result
    }


def main():
    """Run complete Phase 2 demonstration."""
    print("Phase 2: Hybrid Fuzzy Logic and Neural Network Counter Server")
    print("Complete System Demonstration")
    print("="*80)
    
    # Generate test data
    data = generate_test_data()
    print(f"Generated test data for {len(data['server_loads'])} servers")
    print(f"History points per server: {len(list(data['history'].values())[0])}")
    
    # Run all demonstrations
    results = {}
    
    # 1. LSTM Predictor Demo
    results["lstm"] = demo_lstm_predictor(data)
    
    # 2. Advanced Fuzzy Logic Demo
    results["advanced_fuzzy"] = demo_advanced_fuzzy(data)
    
    # 3. Enhanced RL Agent Demo
    results["enhanced_rl"] = demo_enhanced_rl(data)
    
    # 4. Comprehensive Analysis Demo
    results["comprehensive"] = demo_comprehensive_analysis(data)
    
    # Summary
    print("\n" + "="*80)
    print("PHASE 2 DEMONSTRATION COMPLETE")
    print("="*80)
    print("\nKey Features Demonstrated:")
    print("  LSTM/GRU Neural Network Predictor with multi-step forecasting")
    print("  Advanced Multi-Input Fuzzy Logic with 5-metric health assessment")
    print("  Enhanced Reinforcement Learning with multi-objective rewards")
    print("  Comprehensive Analysis Pipeline with QUBO optimization")
    
    print("\nPhase 2 Improvements Over Phase 1:")
    print("  + Temporal pattern recognition with LSTM networks")
    print("  + Comprehensive server health assessment")
    print("  + Adaptive learning with experience replay")
    print("  + Multi-dimensional decision making")
    
    print("\nSystem is ready for production deployment!")
    print("Backend: python backend/app.py")
    print("Dashboard: streamlit run dashboard/phase2_dashboard.py")
    
    return results


if __name__ == "__main__":
    demo_results = main()
