"""
QUBO Optimization Engine for Workload Allocation
Optimizes traffic distribution using quantum-inspired optimization
"""

import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime
import itertools

class QUBOOptimizer:
    """QUBO optimization engine for workload allocation"""
    
    def __init__(self, penalty_weights: Dict = None):
        # Penalty weights for different objectives
        self.penalty_weights = penalty_weights or {
            'overload_penalty': 10.0,      # Penalty for overloaded servers
            'imbalance_penalty': 5.0,       # Penalty for load imbalance
            'response_penalty': 3.0,         # Penalty for high response time
            'isolation_penalty': 8.0,        # Penalty for server isolation
            'utilization_penalty': 2.0         # Penalty for poor utilization
        }
        
    def build_qubo_matrix(self, servers: List[Dict], total_requests: int = 100) -> np.ndarray:
        """Build QUBO matrix for workload optimization"""
        n_servers = len(servers)
        
        # Initialize QUBO matrix (quadratic terms)
        Q = np.zeros((n_servers, n_servers))
        
        # Get server metrics
        server_loads = [s.get('predicted_load', s.get('load_average', 0.5)) for s in servers]
        server_health = [s.get('health_score', 0.5) for s in servers]
        server_capacity = [1.0 - s.get('load_average', 0.5) for s in servers]
        
        for i in range(n_servers):
            for j in range(n_servers):
                if i == j:
                    # Diagonal terms (linear penalties)
                    Q[i, j] += self._calculate_linear_penalty(
                        servers[i], server_loads[i], server_health[i], server_capacity[i]
                    )
                else:
                    # Off-diagonal terms (quadratic penalties)
                    Q[i, j] += self._calculate_quadratic_penalty(
                        servers[i], servers[j], server_loads[i], server_loads[j]
                    )
        
        return Q
    
    def _calculate_linear_penalty(self, server: Dict, load: float, health: float, capacity: float) -> float:
        """Calculate linear penalty for individual server"""
        penalty = 0.0
        
        # Overload penalty
        if load > 0.80:
            penalty += self.penalty_weights['overload_penalty'] * (load - 0.80) ** 2
        
        # Response time penalty (based on load)
        if load > 0.60:
            response_time = 100 + (load - 0.60) * 500  # Simplified response time model
            penalty += self.penalty_weights['response_penalty'] * (response_time / 1000) ** 2
        
        # Isolation penalty for critical servers
        if server.get('health_classification') in ['CRITICAL', 'WARNING']:
            penalty += self.penalty_weights['isolation_penalty'] * (1.0 - health)
        
        # Utilization penalty (encourage balanced utilization)
        if capacity < 0.2:  # Underutilized
            penalty += self.penalty_weights['utilization_penalty'] * (0.2 - capacity) ** 2
        
        return penalty
    
    def _calculate_quadratic_penalty(self, server1: Dict, server2: Dict, 
                                 load1: float, load2: float) -> float:
        """Calculate quadratic penalty between two servers"""
        penalty = 0.0
        
        # Imbalance penalty (encourage load balancing)
        load_diff = abs(load1 - load2)
        if load_diff > 0.3:
            penalty += self.penalty_weights['imbalance_penalty'] * load_diff ** 2
        
        # Health-based penalty (prefer healthy servers)
        health1 = server1.get('health_score', 0.5)
        health2 = server2.get('health_score', 0.5)
        health_diff = abs(health1 - health2)
        
        if health_diff > 0.4:  # Large health difference
            penalty += self.penalty_weights['imbalance_penalty'] * health_diff
        
        return penalty * 0.1  # Scale down quadratic terms
    
    def solve_qubo_brute_force(self, Q: np.ndarray, max_requests: int = 100) -> Dict:
        """Solve QUBO using brute force (for small problems)"""
        n_servers = Q.shape[0]
        best_solution = None
        best_energy = float('inf')
        
        # Generate all possible allocations
        # For simplicity, use discrete allocation units
        allocation_units = 10  # Divide requests into units
        request_unit = max_requests // allocation_units
        
        # Generate all possible distributions
        for distribution in self._generate_distributions(n_servers, allocation_units):
            # Calculate energy (objective function value)
            energy = self._calculate_energy(Q, distribution, request_unit)
            
            if energy < best_energy:
                best_energy = energy
                best_solution = distribution.copy()
        
        return {
            'optimal_distribution': best_solution,
            'energy': best_energy,
            'allocation_units': allocation_units,
            'request_unit': request_unit
        }
    
    def _generate_distributions(self, n_servers: int, total_units: int) -> List[List[int]]:
        """Generate all possible distributions of units to servers"""
        distributions = []
        
        # Use recursive generation with pruning
        def generate_recursive(server_idx: int, remaining_units: int, current_dist: List[int]):
            if server_idx == n_servers - 1:
                # Last server gets all remaining units
                final_dist = current_dist + [remaining_units]
                distributions.append(final_dist)
                return
            
            # Try different allocations for current server
            max_for_server = min(remaining_units, total_units // 2)  # Limit for efficiency
            for units in range(max_for_server + 1):
                generate_recursive(server_idx + 1, remaining_units - units, current_dist + [units])
        
        generate_recursive(0, total_units, [])
        return distributions
    
    def _calculate_energy(self, Q: np.ndarray, distribution: List[int], request_unit: int) -> float:
        """Calculate energy (objective function) for a distribution"""
        energy = 0.0
        n_servers = len(distribution)
        
        # Convert distribution to binary variables (simplified)
        # Each server gets 1 if it has any requests, 0 otherwise
        binary_vars = [1 if units > 0 else 0 for units in distribution]
        
        # Linear terms
        for i in range(n_servers):
            if binary_vars[i]:
                energy += Q[i, i] * (distribution[i] * request_unit)
        
        # Quadratic terms
        for i in range(n_servers):
            for j in range(i + 1, n_servers):
                if binary_vars[i] and binary_vars[j]:
                    energy += Q[i, j] * (distribution[i] * request_unit) * (distribution[j] * request_unit)
        
        return energy
    
    def optimize_workload_allocation(self, servers: List[Dict], total_requests: int = 100) -> Dict:
        """Optimize workload allocation using QUBO"""
        if not servers:
            return {"error": "No servers available for optimization"}
        
        print(f"[QUBO] Optimizing allocation for {len(servers)} servers")
        print(f"[QUBO] Total requests: {total_requests}")
        
        # Build QUBO matrix
        Q = self.build_qubo_matrix(servers, total_requests)
        
        # Solve QUBO
        if len(servers) <= 5:
            # Use brute force for small problems
            solution = self.solve_qubo_brute_force(Q, total_requests)
        else:
            # Use simulated annealing for larger problems
            solution = self.solve_qubo_simulated_annealing(Q, total_requests)
        
        # Convert solution to percentage distribution
        if solution.get('optimal_distribution'):
            distribution = solution['optimal_distribution']
            total_units = sum(distribution)
            
            if total_units > 0:
                percentage_distribution = [
                    (units / total_units) * 100 for units in distribution
                ]
            else:
                percentage_distribution = [0] * len(servers)
        else:
            percentage_distribution = [0] * len(servers)
        
        # Calculate optimization metrics
        optimization_metrics = self._calculate_optimization_metrics(
            servers, distribution, solution.get('energy', 0)
        )
        
        return {
            'servers': [s['server_id'] for s in servers],
            'optimal_distribution': distribution,
            'percentage_distribution': percentage_distribution,
            'energy': solution.get('energy', 0),
            'optimization_metrics': optimization_metrics,
            'total_requests': total_requests,
            'timestamp': datetime.now().isoformat()
        }
    
    def solve_qubo_simulated_annealing(self, Q: np.ndarray, max_requests: int = 100) -> Dict:
        """Solve QUBO using simulated annealing"""
        n_servers = Q.shape[0]
        allocation_units = 10
        request_unit = max_requests // allocation_units
        
        # Initialize random solution
        current_solution = np.random.randint(0, allocation_units + 1, n_servers)
        current_energy = self._calculate_energy(Q, current_solution.tolist(), request_unit)
        
        best_solution = current_solution.copy()
        best_energy = current_energy
        
        # Simulated annealing parameters
        initial_temp = 10.0
        final_temp = 0.1
        cooling_rate = 0.95
        iterations = 1000
        
        temperature = initial_temp
        
        for iteration in range(iterations):
            # Generate neighbor solution
            neighbor = current_solution.copy()
            
            # Random modification
            server_idx = np.random.randint(0, n_servers)
            delta = np.random.randint(-2, 3)  # Change by -2 to +2
            
            # Ensure non-negative and sum constraint
            neighbor[server_idx] = max(0, neighbor[server_idx] + delta)
            
            # Calculate energy
            neighbor_energy = self._calculate_energy(Q, neighbor.tolist(), request_unit)
            
            # Accept or reject
            delta_energy = neighbor_energy - current_energy
            
            if delta_energy < 0 or np.random.random() < np.exp(-delta_energy / temperature):
                current_solution = neighbor
                current_energy = neighbor_energy
                
                if current_energy < best_energy:
                    best_solution = current_solution.copy()
                    best_energy = current_energy
            
            # Cool down
            temperature *= cooling_rate
            temperature = max(temperature, final_temp)
        
        return {
            'optimal_distribution': best_solution.tolist(),
            'energy': best_energy,
            'allocation_units': allocation_units,
            'request_unit': request_unit
        }
    
    def _calculate_optimization_metrics(self, servers: List[Dict], distribution: List[int], energy: float) -> Dict:
        """Calculate optimization metrics"""
        total_units = sum(distribution)
        if total_units == 0:
            return {
                'load_balance': 0.0,
                'utilization_efficiency': 0.0,
                'overload_risk': 0.0,
                'optimization_quality': 0.0
            }
        
        # Load balance (how evenly distributed)
        loads = [servers[i].get('predicted_load', servers[i].get('load_average', 0.5)) for i in range(len(servers))]
        weighted_loads = [loads[i] * (distribution[i] / total_units) for i in range(len(servers))]
        load_balance = 1.0 - (np.std(weighted_loads) / (np.mean(weighted_loads) + 1e-6))
        
        # Utilization efficiency (how well capacity is used)
        capacities = [1.0 - servers[i].get('load_average', 0.5) for i in range(len(servers))]
        weighted_capacity = [capacities[i] * (distribution[i] / total_units) for i in range(len(servers))]
        utilization_efficiency = np.mean(weighted_capacity)
        
        # Overload risk
        overload_risk = 0.0
        for i in range(len(servers)):
            if distribution[i] > 0 and loads[i] > 0.80:
                overload_risk += (loads[i] - 0.80) * (distribution[i] / total_units)
        
        # Overall optimization quality (inverse of normalized energy)
        optimization_quality = max(0.0, 1.0 - (energy / (len(servers) * 10)))
        
        return {
            'load_balance': load_balance,
            'utilization_efficiency': utilization_efficiency,
            'overload_risk': overload_risk,
            'optimization_quality': optimization_quality,
            'energy': energy
        }

# Demo and testing
if __name__ == "__main__":
    print("=" * 80)
    print("QUBO OPTIMIZATION ENGINE")
    print("Workload Allocation Optimization")
    print("=" * 80)
    
    # Create optimizer
    optimizer = QUBOOptimizer()
    
    # Sample server data
    sample_servers = [
        {
            "server_id": "Web_Server_1",
            "predicted_load": 0.25,
            "health_score": 0.9,
            "health_classification": "EXCELLENT",
            "load_average": 0.30
        },
        {
            "server_id": "Database_Server_1",
            "predicted_load": 0.65,
            "health_score": 0.6,
            "health_classification": "GOOD",
            "load_average": 0.60
        },
        {
            "server_id": "API_Server_1",
            "predicted_load": 0.85,
            "health_score": 0.3,
            "health_classification": "CRITICAL",
            "load_average": 0.80
        },
        {
            "server_id": "Cache_Server_1",
            "predicted_load": 0.35,
            "health_score": 0.8,
            "health_classification": "GOOD",
            "load_average": 0.40
        }
    ]
    
    print("\nSample servers:")
    for server in sample_servers:
        print(f"  {server['server_id']}: Load={server['predicted_load']:.2f}, "
              f"Health={server['health_classification']}, Score={server['health_score']:.2f}")
    
    # Optimize workload allocation
    print(f"\nOptimizing workload allocation...")
    result = optimizer.optimize_workload_allocation(sample_servers, total_requests=100)
    
    if 'error' not in result:
        print(f"\nOptimization Results:")
        print(f"  Energy (objective): {result['energy']:.4f}")
        
        print(f"\nOptimal Distribution:")
        for i, (server_id, units, percentage) in enumerate(zip(
            result['servers'], result['optimal_distribution'], result['percentage_distribution']
        )):
            print(f"  {server_id}: {units} units ({percentage:.1f}%)")
        
        print(f"\nOptimization Metrics:")
        metrics = result['optimization_metrics']
        print(f"  Load Balance: {metrics['load_balance']:.3f}")
        print(f"  Utilization Efficiency: {metrics['utilization_efficiency']:.3f}")
        print(f"  Overload Risk: {metrics['overload_risk']:.3f}")
        print(f"  Optimization Quality: {metrics['optimization_quality']:.3f}")
        
        # Analysis
        print(f"\nAnalysis:")
        if metrics['overload_risk'] > 0.1:
            print("  - High overload risk detected")
        if metrics['load_balance'] > 0.8:
            print("  - Good load balance achieved")
        if metrics['utilization_efficiency'] > 0.7:
            print("  - High utilization efficiency")
        if metrics['optimization_quality'] > 0.8:
            print("  - Excellent optimization quality")
    
    print("\n" + "=" * 80)
    print("QUBO optimization engine ready!")
    print("=" * 80)
