"""
Streamlit UI for Banking Customer Support AI Multi-Agent System
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import MultiAgentOrchestrator
from database.db_setup import DatabaseManager
from evaluation.evaluator import AgentEvaluator

# Page configuration
st.set_page_config(
    page_title="Banking AI Support",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 20px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .agent-path {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #2196F3;
        margin: 10px 0;
    }
    .response-box {
        background-color: #f0f7ff;
        padding: 20px;
        border-radius: 10px;
        border: 2px solid #4CAF50;
        margin: 15px 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'orchestrator' not in st.session_state:
    st.session_state.orchestrator = MultiAgentOrchestrator()
    st.session_state.db = st.session_state.orchestrator.db
    st.session_state.history = []
    # Seed sample data
    st.session_state.db.seed_sample_data()

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/bank.png", width=80)
    st.title("🏦 Banking AI Support")
    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        ["🏠 Home", "💬 Chat Interface", "📊 Analytics", "🔍 Ticket Lookup", "📝 Logs", "⚙️ Evaluation"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("### System Status")
    stats = st.session_state.orchestrator.get_statistics()
    st.metric("Total Tickets", stats.get('total_tickets', 0))
    st.metric("Resolution Rate", f"{stats.get('resolution_rate', 0):.1f}%")
    
    st.markdown("---")
    st.markdown("### About")
    st.info("""
    Multi-Agent AI System for 
    Banking Customer Support
    
    **Agents:**
    - Classifier
    - Feedback Handler
    - Query Handler
    """)

# Main content
if page == "🏠 Home":
    st.markdown('<div class="main-header">🏦 Banking Customer Support AI System</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Tickets", stats.get('total_tickets', 0))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Resolved", stats.get('resolved_tickets', 0))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("In Progress", stats.get('in_progress_tickets', 0))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Unresolved", stats.get('unresolved_tickets', 0))
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # System Overview
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 System Capabilities")
        st.markdown("""
        - **Classification**: Automatically categorize customer messages
        - **Feedback Handling**: Process positive and negative feedback
        - **Query Resolution**: Check ticket status instantly
        - **Ticket Management**: Generate and track support tickets
        - **Multi-Agent Routing**: Intelligent agent coordination
        """)
    
    with col2:
        st.subheader("🚀 Quick Start")
        st.markdown("""
        1. Navigate to **Chat Interface** to interact with the system
        2. Enter a customer message
        3. View the classification and response
        4. Check **Analytics** for system performance
        5. Use **Ticket Lookup** to query ticket status
        """)
    
    st.markdown("---")
    
    # Agent Flow Diagram
    st.subheader("🔄 Agent Workflow")
    st.markdown("""
    ```
    User Input → Classifier Agent
                    ↓
        ┌───────────┼───────────┐
        ↓           ↓           ↓
    Positive    Negative    Query
    Feedback    Feedback    Handler
    Handler     Handler
        ↓           ↓           ↓
    Thank You   New Ticket  Status
    Message     Generated   Update
    ```
    """)

elif page == "💬 Chat Interface":
    st.markdown('<div class="main-header">💬 Customer Support Chat Interface</div>', unsafe_allow_html=True)
    
    # Input form
    with st.form("chat_form"):
        col1, col2 = st.columns([3, 1])
        
        with col1:
            user_message = st.text_area(
                "Customer Message",
                placeholder="Enter customer message here...",
                height=100
            )
        
        with col2:
            customer_name = st.text_input(
                "Customer Name (Optional)",
                placeholder="John Doe"
            )
        
        submitted = st.form_submit_button("🚀 Process Message", use_container_width=True)
    
    if submitted and user_message:
        with st.spinner("Processing message through multi-agent system..."):
            # Process message
            result = st.session_state.orchestrator.process_message(
                user_message,
                customer_name if customer_name else None
            )
            
            # Add to history
            st.session_state.history.append(result)
        
        # Display results
        st.success("✅ Message processed successfully!")
        
        # Classification
        st.markdown('<div class="agent-path">', unsafe_allow_html=True)
        st.markdown(f"**🎯 Classification:** {result['category']}")
        st.markdown(f"**🔄 Agent Path:** {result['agent_path']}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Response
        st.markdown('<div class="response-box">', unsafe_allow_html=True)
        st.markdown("**🤖 System Response:**")
        st.markdown(f"*{result['response']}*")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Additional information
        col1, col2 = st.columns(2)
        
        with col1:
            if result.get('ticket_id'):
                st.info(f"🎫 **Ticket ID:** #{result['ticket_id']}")
        
        with col2:
            if result.get('ticket_info'):
                status = result['ticket_info']['status']
                st.info(f"📊 **Ticket Status:** {status}")
    
    # Display chat history
    if st.session_state.history:
        st.markdown("---")
        st.subheader("📜 Recent Interactions")
        
        for i, interaction in enumerate(reversed(st.session_state.history[-5:]), 1):
            with st.expander(f"Interaction {len(st.session_state.history) - i + 1}: {interaction['category']}"):
                st.markdown(f"**Input:** {interaction['user_input']}")
                st.markdown(f"**Response:** {interaction['response']}")
                st.markdown(f"**Agent Path:** {interaction['agent_path']}")

elif page == "📊 Analytics":
    st.markdown('<div class="main-header">📊 System Analytics</div>', unsafe_allow_html=True)
    
    # Get data
    tickets = st.session_state.db.get_all_tickets()
    logs = st.session_state.db.get_agent_logs(limit=100)
    
    # Ticket Status Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Ticket Status Distribution")
        if tickets:
            df_tickets = pd.DataFrame(tickets)
            status_counts = df_tickets['status'].value_counts()
            
            fig = px.pie(
                values=status_counts.values,
                names=status_counts.index,
                title="Ticket Status",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No tickets available")
    
    with col2:
        st.subheader("Sentiment Distribution")
        if tickets:
            sentiment_counts = df_tickets['sentiment'].value_counts()
            
            fig = px.bar(
                x=sentiment_counts.index,
                y=sentiment_counts.values,
                title="Feedback Sentiment",
                labels={'x': 'Sentiment', 'y': 'Count'},
                color=sentiment_counts.index,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No sentiment data available")
    
    # Agent Activity
    st.subheader("Agent Activity")
    if logs:
        df_logs = pd.DataFrame(logs)
        agent_counts = df_logs['agent_name'].value_counts()
        
        fig = px.bar(
            x=agent_counts.index,
            y=agent_counts.values,
            title="Actions by Agent",
            labels={'x': 'Agent', 'y': 'Number of Actions'},
            color=agent_counts.index,
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No activity logs available")
    
    # Recent Tickets Table
    st.subheader("Recent Tickets")
    if tickets:
        st.dataframe(
            df_tickets[['ticket_id', 'customer_name', 'status', 'sentiment', 'created_at']].head(10),
            use_container_width=True
        )
    else:
        st.info("No tickets to display")

elif page == "🔍 Ticket Lookup":
    st.markdown('<div class="main-header">🔍 Ticket Lookup</div>', unsafe_allow_html=True)
    
    ticket_id = st.text_input("Enter Ticket ID", placeholder="123456")
    
    if st.button("🔎 Search Ticket", use_container_width=True):
        if ticket_id:
            ticket_info = st.session_state.db.get_ticket_status(ticket_id)
            
            if ticket_info:
                st.success(f"✅ Ticket #{ticket_id} found!")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### Ticket Details")
                    st.markdown(f"**Ticket ID:** #{ticket_info['ticket_id']}")
                    st.markdown(f"**Customer:** {ticket_info['customer_name'] or 'N/A'}")
                    st.markdown(f"**Status:** {ticket_info['status']}")
                    st.markdown(f"**Sentiment:** {ticket_info['sentiment']}")
                
                with col2:
                    st.markdown("### Issue Description")
                    st.info(ticket_info['issue_description'])
                
                st.markdown("### Timestamps")
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Created:** {ticket_info['created_at']}")
                with col2:
                    st.markdown(f"**Updated:** {ticket_info['updated_at']}")
                
                # Update ticket status
                st.markdown("---")
                st.subheader("Update Ticket Status")
                new_status = st.selectbox(
                    "New Status",
                    ["Unresolved", "In Progress", "Resolved", "Closed"]
                )
                notes = st.text_area("Notes (Optional)")
                
                if st.button("Update Status"):
                    success = st.session_state.db.update_ticket_status(
                        ticket_id,
                        new_status,
                        notes
                    )
                    if success:
                        st.success("✅ Ticket updated successfully!")
                        st.rerun()
            else:
                st.error(f"❌ Ticket #{ticket_id} not found!")
        else:
            st.warning("⚠️ Please enter a ticket ID")
    
    # Show all tickets
    st.markdown("---")
    st.subheader("All Tickets")
    tickets = st.session_state.db.get_all_tickets()
    if tickets:
        df = pd.DataFrame(tickets)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No tickets available")

elif page == "📝 Logs":
    st.markdown('<div class="main-header">📝 System Logs</div>', unsafe_allow_html=True)
    
    # Filter options
    col1, col2 = st.columns([3, 1])
    
    with col1:
        log_limit = st.slider("Number of logs to display", 10, 200, 50)
    
    with col2:
        if st.button("🔄 Refresh Logs"):
            st.rerun()
    
    # Get logs
    logs = st.session_state.db.get_agent_logs(limit=log_limit)
    
    if logs:
        st.markdown(f"### Showing {len(logs)} most recent logs")
        
        for log in logs:
            with st.expander(f"[{log['timestamp']}] {log['agent_name']} - {log['action']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Input:**")
                    st.text(log['input_text'] or "N/A")
                    st.markdown(f"**Status:** {log['status']}")
                
                with col2:
                    st.markdown("**Output:**")
                    st.text(log['output_text'] or "N/A")
                    if log['ticket_id']:
                        st.markdown(f"**Ticket ID:** #{log['ticket_id']}")
    else:
        st.info("No logs available")

elif page == "⚙️ Evaluation":
    st.markdown('<div class="main-header">⚙️ System Evaluation</div>', unsafe_allow_html=True)
    
    st.markdown("""
    Run comprehensive evaluation to assess:
    - **Classification Accuracy**: How well the system categorizes messages
    - **Routing Success Rate**: Effectiveness of agent coordination
    - **Response Quality**: Quality of generated responses
    - **Empathy Level**: Empathy in handling negative feedback
    """)
    
    if st.button("🚀 Run Evaluation", use_container_width=True):
        with st.spinner("Running comprehensive evaluation..."):
            evaluator = AgentEvaluator(st.session_state.orchestrator)
            report = evaluator.run_comprehensive_evaluation()
        
        st.success("✅ Evaluation completed!")
        
        # Display summary
        st.markdown("## 📊 Evaluation Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        summary = report['summary']
        
        with col1:
            st.metric("Classification Accuracy", f"{summary['classification_accuracy']:.1f}%")
        
        with col2:
            st.metric("Routing Success Rate", f"{summary['routing_success_rate']:.1f}%")
        
        with col3:
            st.metric("Response Quality", f"{summary['response_quality_score']:.1f}%")
        
        with col4:
            st.metric("Empathy Score", f"{summary['empathy_score']:.1f}%")
        
        # Detailed results
        st.markdown("---")
        st.markdown("## 📋 Detailed Results")
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "Classification", "Routing", "Quality", "Empathy"
        ])
        
        with tab1:
            st.markdown("### Classification Accuracy Results")
            class_results = report['classification_accuracy']['results']
            df_class = pd.DataFrame(class_results)
            st.dataframe(df_class, use_container_width=True)
        
        with tab2:
            st.markdown("### Routing Success Results")
            route_results = report['routing_success']['results']
            df_route = pd.DataFrame(route_results)
            st.dataframe(df_route, use_container_width=True)
        
        with tab3:
            st.markdown("### Response Quality Results")
            quality_results = report['response_quality']['results']
            df_quality = pd.DataFrame(quality_results)
            st.dataframe(df_quality, use_container_width=True)
        
        with tab4:
            st.markdown("### Empathy Level Results")
            empathy_results = report['empathy_level']['results']
            df_empathy = pd.DataFrame(empathy_results)
            st.dataframe(df_empathy, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🏦 Banking Customer Support AI | Multi-Agent Architecture | Powered by OpenAI GPT-4</p>
</div>
""", unsafe_allow_html=True)
