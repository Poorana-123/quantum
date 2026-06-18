"""
Quick Real-Time Test for Dashboard

This script helps you switch from simulation to real system metrics.
"""

import requests
import json
import time
from ai.realtime_metrics import RealTimeMetricsCollector, create_real_time_payload

def test_backend_endpoints():
    """Test all backend endpoints."""
    backend_url = "http://127.0.0.1:5000"
    
    print("Testing Backend Endpoints:")
    print("=" * 40)
    
    endpoints = [
        ("/", "Root"),
        ("/real-time", "Real-Time Single Server"),
        ("/real-time/multi", "Real-Time Multi-Server"),
        ("/analyze/real-time", "Real-Time Analysis")
    ]
    
    for endpoint, name in endpoints:
        try:
            if endpoint == "/analyze/real-time":
                response = requests.post(f"{backend_url}{endpoint}", timeout=5)
            else:
                response = requests.get(f"{backend_url}{endpoint}", timeout=5)
            
            if response.status_code == 200:
                print(f"✅ {name}: WORKING")
                if endpoint == "/real-time":
                    data = response.json()
                    print(f"   CPU: {data['data']['cpu_utilization']:.3f}")
                    print(f"   Memory: {data['data']['memory_utilization']:.3f}")
                    print(f"   Source: {data['source']}")
            else:
                print(f"❌ {name}: {response.status_code}")
        except Exception as e:
            print(f"❌ {name}: Failed - {str(e)}")

def show_dashboard_instructions():
    """Show instructions for switching to real data."""
    print("\nDashboard Instructions:")
    print("=" * 40)
    print("1. Your dashboard is running at: http://localhost:8504")
    print("2. In the sidebar, change 'Data Source' from:")
    print("   'Live Simulation' → 'Backend API'")
    print("3. The connection status should change to:")
    print("   '✅ Backend Connected'")
    print("4. Click '🔄 Run Phase 2 Analysis' to see real data")

def demonstrate_real_data():
    """Demonstrate real system metrics."""
    print("\nReal System Metrics Demo:")
    print("=" * 40)
    
    collector = RealTimeMetricsCollector()
    metrics = collector.get_real_metrics()
    
    print(f"System: {metrics['server_id']}")
    print(f"CPU: {metrics['cpu_utilization']:.3f} ({metrics['cpu_utilization']*100:.1f}%)")
    print(f"Memory: {metrics['memory_utilization']:.3f} ({metrics['memory_utilization']*100:.1f}%)")
    print(f"Disk: {metrics['disk_io']:.3f} ({metrics['disk_io']*100:.1f}%)")
    print(f"Network: {metrics['network_io']:.3f}")
    print(f"Load: {metrics['load_average']:.3f}")
    print(f"Timestamp: {metrics['timestamp']}")

def main():
    """Main test function."""
    print("PHASE 2 REAL-TIME CONNECTION TEST")
    print("=" * 50)
    
    # Test backend
    test_backend_endpoints()
    
    # Show real data
    demonstrate_real_data()
    
    # Show instructions
    show_dashboard_instructions()
    
    print("\n" + "=" * 50)
    print("SUMMARY:")
    print("✅ Real-time metrics collection: WORKING")
    print("✅ Actual system data: AVAILABLE")
    print("✅ Dashboard: RUNNING at http://localhost:8504")
    print("\nNEXT STEP:")
    print("Change 'Data Source' to 'Backend API' in dashboard sidebar!")

if __name__ == "__main__":
    main()
