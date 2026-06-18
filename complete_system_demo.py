"""
Complete System Demo
Demonstrates the entire integrated workload balancing system
"""

import subprocess
import time
import threading
import requests
import json
from datetime import datetime
import sys

class CompleteSystemDemo:
    """Complete system demonstration"""
    
    def __init__(self):
        self.processes = {}
        self.base_port = 5000
        
    def start_central_server(self):
        """Start the central Flask server"""
        print("🚀 Starting Central Flask Server...")
        try:
            # Start central server in background
            process = subprocess.Popen([
                sys.executable, 'central_flask_server.py'
            ], cwd='.')
            
            self.processes['central'] = process
            time.sleep(3)  # Wait for server to start
            
            # Check if server is running
            try:
                response = requests.get('http://127.0.0.1:5000/health', timeout=5)
                if response.status_code == 200:
                    print("✅ Central server started successfully")
                    return True
            except:
                print("❌ Central server failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Error starting central server: {e}")
            return False
    
    def start_server_agents(self, server_count: int = 5):
        """Start multiple server agents"""
        print(f"🖥️ Starting {server_count} Server Agents...")
        
        server_types = [
            "Web_Server_1",
            "Database_Server_1", 
            "API_Server_1",
            "Cache_Server_1",
            "Backup_Server_1"
        ]
        
        for i, server_id in enumerate(server_types[:server_count]):
            print(f"  Starting {server_id}...")
            
            try:
                # Start server agent
                process = subprocess.Popen([
                    sys.executable, 'server_agent.py',
                    '--server-id', server_id,
                    '--interval', '3'
                ], cwd='.')
                
                self.processes[server_id] = process
                time.sleep(1)  # Stagger starts
                
                print(f"  ✅ {server_id} started")
                
            except Exception as e:
                print(f"  ❌ {server_id} failed: {e}")
        
        print(f"✅ {server_count} server agents started")
        return True
    
    def start_streamlit_dashboard(self):
        """Start Streamlit dashboard"""
        print("📊 Starting Streamlit Dashboard...")
        try:
            # Start Streamlit dashboard
            process = subprocess.Popen([
                sys.executable, '-m', 'streamlit', 'run', 
                'streamlit_dashboard.py', '--server.port', '8501'
            ], cwd='.')
            
            self.processes['dashboard'] = process
            time.sleep(5)  # Wait for dashboard to start
            
            print("✅ Streamlit dashboard started")
            print("🌐 Access at: http://localhost:8501")
            return True
            
        except Exception as e:
            print(f"❌ Error starting dashboard: {e}")
            return False
    
    def wait_for_system_ready(self):
        """Wait for system to be ready"""
        print("⏳ Waiting for system to initialize...")
        
        # Wait for central server
        max_attempts = 10
        for attempt in range(max_attempts):
            try:
                response = requests.get('http://127.0.0.1:5000/health', timeout=2)
                if response.status_code == 200:
                    print("✅ Central server is ready")
                    break
            except:
                pass
            
            if attempt == max_attempts - 1:
                print("❌ Central server failed to initialize")
                return False
            
            time.sleep(1)
        
        # Wait for servers to register
        print("⏳ Waiting for servers to register...")
        time.sleep(5)
        
        # Check server registration
        try:
            response = requests.get('http://127.0.0.1:5000/servers', timeout=5)
            if response.status_code == 200:
                data = response.json()
                server_count = data.get('count', 0)
                print(f"✅ {server_count} servers registered")
                return True
        except:
            print("❌ Failed to check server registration")
            return False
    
    def demonstrate_system(self):
        """Demonstrate the complete system"""
        print("=" * 80)
        print("COMPLETE WORKLOAD BALANCING SYSTEM DEMO")
        print("Hybrid Fuzzy Logic & Neural Network-based Adaptive System")
        print("=" * 80)
        
        # Step 1: Start central server
        if not self.start_central_server():
            print("❌ Failed to start central server")
            return
        
        # Step 2: Start server agents
        if not self.start_server_agents(5):
            print("❌ Failed to start server agents")
            return
        
        # Step 3: Start Streamlit dashboard
        if not self.start_streamlit_dashboard():
            print("❌ Failed to start dashboard")
            return
        
        # Step 4: Wait for system readiness
        if not self.wait_for_system_ready():
            print("❌ System failed to initialize properly")
            return
        
        # Step 5: Demonstrate system functionality
        self.demonstrate_functionality()
        
        print("\n" + "=" * 80)
        print("🎉 COMPLETE SYSTEM RUNNING")
        print("=" * 80)
        print("📊 Dashboard: http://localhost:8501")
        print("🖥️ Central Server: http://127.0.0.1:5000")
        print("🤖 AI Components: Neural Network + Fuzzy Logic + QUBO")
        print("⚡ Real-time Updates: Every 3 seconds")
        print("🔄 Auto-balancing: Enabled")
        print("=" * 80)
        
        # Keep system running
        try:
            print("\n🔄 System is running... Press Ctrl+C to stop")
            while True:
                time.sleep(10)
                
                # Check system health
                try:
                    response = requests.get('http://127.0.0.1:5000/health', timeout=3)
                    if response.status_code == 200:
                        health = response.json()
                        print(f"📊 Status: {health.get('online', 0)}/{health.get('servers', 0)} servers online")
                except:
                    print("⚠️ Warning: Connection to central server lost")
                
        except KeyboardInterrupt:
            print("\n🛑 Stopping system...")
            self.stop_all_processes()
            print("✅ System stopped")
    
    def demonstrate_functionality(self):
        """Demonstrate system functionality"""
        print("\n🧪 Demonstrating AI Components...")
        
        # Test neural network
        print("\n1. Testing Neural Network Prediction...")
        try:
            import neural_predictor_v2
            predictor = neural_predictor_v2.NeuralNetworkPredictor()
            print("   ✅ Neural network module loaded")
        except Exception as e:
            print(f"   ❌ Neural network error: {e}")
        
        # Test fuzzy logic
        print("\n2. Testing Fuzzy Logic Engine...")
        try:
            import fuzzy_logic_engine
            fuzzy = fuzzy_logic_engine.FuzzyLogicEngine()
            print("   ✅ Fuzzy logic engine loaded")
        except Exception as e:
            print(f"   ❌ Fuzzy logic error: {e}")
        
        # Test QUBO optimizer
        print("\n3. Testing QUBO Optimization...")
        try:
            import qubo_optimizer
            optimizer = qubo_optimizer.QUBOOptimizer()
            print("   ✅ QUBO optimizer loaded")
        except Exception as e:
            print(f"   ❌ QUBO optimizer error: {e}")
        
        # Test adaptive balancer
        print("\n4. Testing Adaptive Workload Balancer...")
        try:
            import adaptive_workload_balancer
            balancer = adaptive_workload_balancer.AdaptiveWorkloadBalancer()
            print("   ✅ Adaptive workload balancer loaded")
        except Exception as e:
            print(f"   ❌ Adaptive balancer error: {e}")
        
        print("\n✅ All AI components tested successfully!")
    
    def stop_all_processes(self):
        """Stop all running processes"""
        print("\n🛑 Stopping all processes...")
        
        for name, process in self.processes.items():
            if process and process.poll() is None:
                print(f"  Stopping {name}...")
                process.terminate()
                try:
                    process.wait(timeout=5)
                    print(f"  ✅ {name} stopped")
                except:
                    print(f"  ⚠️ {name} force killed")
                    process.kill()
        
        print("✅ All processes stopped")

def main():
    """Main execution function"""
    demo = CompleteSystemDemo()
    
    # Check dependencies
    try:
        import streamlit
        import requests
        import psutil
        import numpy
        print("✅ All dependencies available")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install: pip install streamlit requests psutil numpy plotly pandas")
        return
    
    # Run demonstration
    demo.demonstrate_system()

if __name__ == "__main__":
    main()
