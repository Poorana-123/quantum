"""
Streamlit Dashboard for Real-time Workload Balancing System
Live visualization of distributed server monitoring and AI analysis
"""

import streamlit as st
import requests
import json
import time
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

class StreamlitDashboard:
    """Streamlit dashboard for workload balancing system"""
    
    def __init__(self, central_server_url: str = "http://127.0.0.1:5000"):
        self.central_server_url = central_server_url
        self.refresh_interval = 3000  # 3 seconds
        
    def fetch_data(self, endpoint: str) -> dict:
        """Fetch data from central server"""
        try:
            response = requests.get(f"{self.central_server_url}{endpoint}", timeout=5)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    def create_server_cards(self, servers_data: dict):
        """Create server health cards"""
        if not servers_data or 'servers' not in servers_data:
            return st.warning("No server data available")
        
        servers = servers_data['servers']
        cols = st.columns(min(len(servers), 3))
        
        for i, server in enumerate(servers):
            with cols[i % 3]:
                # Determine health color
                health = server.get('health_classification', 'UNKNOWN')
                health_colors = {
                    'EXCELLENT': '#27ae60',
                    'GOOD': '#3498db', 
                    'WARNING': '#f39c12',
                    'CRITICAL': '#e74c3c'
                }
                color = health_colors.get(health, '#95a5a6')
                
                # Server card
                st.markdown(f"""
                <div style="
                    background: white;
                    padding: 20px;
                    border-radius: 10px;
                    border-left: 5px solid {color};
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    margin: 10px 0;
                ">
                    <h4 style="margin: 0 0 10px 0; color: #2c3e50;">{server.get('server_id', 'Unknown')}</h4>
                    <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
                        <span style="
                            background: {color};
                            color: white;
                            padding: 4px 12px;
                            border-radius: 15px;
                            font-size: 12px;
                            font-weight: bold;
                        ">{health}</span>
                        <span style="color: #7f8c8d; font-size: 14px;">
                            Risk: {server.get('risk', 'OK')}
                        </span>
                    </div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 14px;">
                        <div>
                            <strong>Load:</strong> {server.get('load_average', 0):.3f}
                        </div>
                        <div>
                            <strong>CPU:</strong> {server.get('cpu_utilization', 0):.1%}
                        </div>
                        <div>
                            <strong>Memory:</strong> {server.get('memory_utilization', 0):.1%}
                        </div>
                        <div>
                            <strong>Network:</strong> {server.get('network_io', 0):.1%}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    def create_metrics_charts(self, servers_data: dict):
        """Create metrics visualization charts"""
        if not servers_data or 'servers' not in servers_data:
            return
        
        servers = servers_data['servers']
        df = pd.DataFrame(servers)
        
        # Metrics bar chart
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Resource Utilization")
            
            metrics_data = {
                'Server': df['server_id'],
                'CPU': df['cpu_utilization'] * 100,
                'Memory': df['memory_utilization'] * 100,
                'Network': df['network_io'] * 100,
                'Disk': df.get('disk_usage', df['network_io']) * 100
            }
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                name='CPU',
                x=metrics_data['Server'],
                y=metrics_data['CPU'],
                marker_color='#3498db'
            ))
            
            fig.add_trace(go.Bar(
                name='Memory',
                x=metrics_data['Server'],
                y=metrics_data['Memory'],
                marker_color='#9b59b6'
            ))
            
            fig.add_trace(go.Bar(
                name='Network',
                x=metrics_data['Server'],
                y=metrics_data['Network'],
                marker_color='#1abc9c'
            ))
            
            fig.update_layout(
                title="Server Resource Utilization (%)",
                xaxis_title="Servers",
                yaxis_title="Utilization (%)",
                barmode='group',
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Load Distribution")
            
            # Create pie chart for load distribution
            load_data = {
                'Server': df['server_id'],
                'Load': df['load_average']
            }
            
            fig_pie = px.pie(
                load_data,
                values='Load',
                names='Server',
                title="Load Distribution Across Servers"
            )
            
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie.update_layout(height=400)
            
            st.plotly_chart(fig_pie, use_container_width=True)
    
    def create_performance_gauges(self, analysis_data: dict):
        """Create performance gauge charts"""
        if not analysis_data:
            return
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("Response Time")
            response_time = analysis_data.get('performance_metrics', {}).get('response_time', '150 ms')
            
            # Extract numeric value
            try:
                response_value = int(response_time.split()[0])
            except:
                response_value = 150
            
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = response_value,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Response Time"},
                delta = {'reference': 100},
                gauge = {
                    'axis': {'range': [None, 500]},
                    'bar': {'color': "#3498db"},
                    'steps': [
                        {'range': [0, 100], 'color': "#27ae60"},
                        {'range': [100, 200], 'color': "#f39c12"},
                        {'range': [200, 500], 'color': "#e74c3c"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 300
                    }
                }
            ))
            
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Throughput")
            throughput = analysis_data.get('performance_metrics', {}).get('throughput', '300 req/sec')
            
            # Extract numeric value
            try:
                throughput_value = int(throughput.split()[0])
            except:
                throughput_value = 300
            
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = throughput_value,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Requests/sec"},
                delta = {'reference': 200},
                gauge = {
                    'axis': {'range': [None, 1000]},
                    'bar': {'color': "#1abc9c"},
                    'steps': [
                        {'range': [0, 200], 'color': "#e74c3c"},
                        {'range': [200, 500], 'color': "#f39c12"},
                        {'range': [500, 1000], 'color': "#27ae60"}
                    ]
                }
            ))
            
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            st.subheader("Load Balance")
            efficiency = analysis_data.get('performance_metrics', {}).get('load_balance_efficiency', '75%')
            
            # Extract numeric value
            try:
                efficiency_value = int(efficiency.rstrip('%'))
            except:
                efficiency_value = 75
            
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = efficiency_value,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Efficiency (%)"},
                delta = {'reference': 80},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "#9b59b6"},
                    'steps': [
                        {'range': [0, 50], 'color': "#e74c3c"},
                        {'range': [50, 80], 'color': "#f39c12"},
                        {'range': [80, 100], 'color': "#27ae60"}
                    ]
                }
            ))
            
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    def create_actions_panel(self, analysis_data: dict):
        """Create actions and decisions panel"""
        if not analysis_data:
            return
        
        st.subheader("System Actions & Decisions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🚨 Recommended Actions")
            
            actions = analysis_data.get('recommended_action', {})
            
            if actions:
                for server_id, action in actions.items():
                    if action != 'ACCEPT_TRAFFIC':
                        action_colors = {
                            'ISOLATE_AND_REDIRECT_TRAFFIC': '#e74c3c',
                            'MONITOR_AND_PREPARE_SCALE': '#f39c12',
                            'REDUCE_LOAD_IMMEDIATELY': '#e67e22',
                            'ACCEPT_MORE_TRAFFIC': '#27ae60'
                        }
                        color = action_colors.get(action, '#95a5a6')
                        
                        st.markdown(f"""
                        <div style="
                            background: {color};
                            color: white;
                            padding: 10px;
                            border-radius: 5px;
                            margin: 5px 0;
                            font-weight: bold;
                        ">
                            {server_id}: {action.replace('_', ' ')}
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.success("All servers operating normally - No actions required")
        
        with col2:
            st.markdown("### 📝 Decision Summary")
            
            decision = analysis_data.get('decision_summary', 'No decision available')
            risk_analysis = analysis_data.get('risk_analysis', {})
            
            if risk_analysis:
                st.error(f"⚠️ {decision}")
                
                st.markdown("#### Overloaded Servers:")
                for server_id, risk in risk_analysis.items():
                    st.markdown(f"""
                    <div style="
                        background: #fff3cd;
                        border-left: 4px solid #f39c12;
                        padding: 10px;
                        margin: 5px 0;
                    ">
                        <strong>{server_id}:</strong> {risk['reason']}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success(f"✅ {decision}")
    
    def run_dashboard(self):
        """Run the Streamlit dashboard"""
        st.set_page_config(
            page_title="Workload Balancing Dashboard",
            page_icon="🖥️",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        st.title("🖥️ Real-time Workload Balancing Dashboard")
        st.markdown("### Hybrid Fuzzy Logic & Neural Network-based Adaptive System")
        
        # Sidebar controls
        st.sidebar.title("Dashboard Controls")
        
        # Auto-refresh toggle
        auto_refresh = st.sidebar.checkbox("Auto-refresh (3s)", value=True)
        
        # Manual refresh button
        if st.sidebar.button("🔄 Refresh Now"):
            st.rerun()
        
        # Connection status
        st.sidebar.markdown("### Connection Status")
        
        # Test connection to central server
        with st.sidebar:
            with st.spinner("Connecting to central server..."):
                health_data = self.fetch_data('/health')
                
                if 'error' not in health_data:
                    st.success(f"✅ Connected")
                    st.info(f"Servers: {health_data.get('servers', 0)}")
                    st.info(f"Online: {health_data.get('online', 0)}")
                else:
                    st.error(f"❌ Connection Error")
                    st.error(health_data.get('error', 'Unknown error'))
        
        # Main dashboard area
        if auto_refresh:
            # Auto-refresh using st.empty() and time.sleep()
            placeholder = st.empty()
            
            while True:
                with placeholder.container():
                    # Fetch data
                    servers_data = self.fetch_data('/servers')
                    analysis_data = self.fetch_data('/analyze')
                    
                    # Create dashboard sections
                    if 'error' not in servers_data:
                        st.markdown("## 🖥️ Server Status")
                        self.create_server_cards(servers_data)
                        
                        st.markdown("---")
                        self.create_metrics_charts(servers_data)
                    
                    if 'error' not in analysis_data:
                        st.markdown("---")
                        self.create_performance_gauges(analysis_data)
                        
                        st.markdown("---")
                        self.create_actions_panel(analysis_data)
                    
                    # Last update time
                    st.sidebar.markdown("### Last Update")
                    st.sidebar.info(f"🕒 {datetime.now().strftime('%H:%M:%S')}")
                
                time.sleep(3)  # Wait 3 seconds before refresh
        
        else:
            # Manual mode - single refresh
            servers_data = self.fetch_data('/servers')
            analysis_data = self.fetch_data('/analyze')
            
            if 'error' not in servers_data:
                st.markdown("## 🖥️ Server Status")
                self.create_server_cards(servers_data)
                
                st.markdown("---")
                self.create_metrics_charts(servers_data)
            
            if 'error' not in analysis_data:
                st.markdown("---")
                self.create_performance_gauges(analysis_data)
                
                st.markdown("---")
                self.create_actions_panel(analysis_data)

# Main execution
if __name__ == "__main__":
    dashboard = StreamlitDashboard()
    dashboard.run_dashboard()
