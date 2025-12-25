import streamlit as st
import requests
import json
import pandas as pd
from datetime import datetime

# Configuration
API_URL = "http://serving:8000" # Docker service name
# API_URL = "http://localhost:8000" # Local debug
N8N_WEBHOOK_URL = "http://n8n:5678/webhook/fraud-alert" # Example endpoint

st.set_page_config(page_title="Bank Fraud Detection", layout="wide")

st.title("🛡️ Bank Fraud Detection System")

with st.sidebar:
    st.header("Transaction Details")
    
    transaction_id = st.text_input("Transaction ID", f"TX_{datetime.now().strftime('%Y%m%d%H%M%S')}")
    # Customer Email for Notification
    customer_email = st.text_input("Customer Email", "customer@example.com")
    
    amount = st.number_input("Amount", 0.0, 1000000.0, 100.0)
    currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "JPY", "AUD"])
    merchant = st.text_input("Merchant Name", "Unknown Shop")
    merchant_category = st.selectbox("Category", ["Grocery", "Electronics", "Travel", "Gas", "Utilities", "Other"])
    merchant_type = st.selectbox("Type", ["physical", "online", "mobile"])
    country = st.selectbox("Country", ["US", "France", "UK", "Germany", "Japan", "Brazil", "Australia"])
    city_size = st.selectbox("City Size", ["small", "medium", "large"])
    card_type = st.selectbox("Card Type", ["Classic", "Gold", "Platinum", "Infinite"])
    card_present = st.checkbox("Card Present", value=True)
    channel = st.selectbox("Channel", ["pos", "web", "mobile", "phone"])
    distance_from_home = st.number_input("Dist from Home (km)", 0.0, 20000.0, 5.0)
    transaction_hour = st.slider("Hour of Day", 0, 23, 12)
    weekend_transaction = st.checkbox("Is Weekend?", value=False)
    high_risk_merchant = st.checkbox("High Risk Merchant?", value=False)
    
    # Velocity parameters (simplified input)
    st.subheader("Velocity (Last Hour)")
    vel_count = st.number_input("Num Transactions", 0, 100, 0)
    vel_amount = st.number_input("Total Amount", 0.0, 100000.0, 0.0)
    
    velocity_json = str({
        'num_transactions': vel_count, 
        'total_amount': vel_amount
    })

if st.button("🔍 Analyze Transaction", type="primary"):
    # Construct Payload
    payload = {
        "transaction_id": transaction_id,
        "email": customer_email,
        "amount": amount,
        "distance_from_home": distance_from_home,
        "transaction_hour": transaction_hour,
        "velocity_last_hour": velocity_json,
        "merchant_category": merchant_category,
        "merchant_type": merchant_type,
        "country": country,
        "city_size": city_size,
        "card_type": card_type,
        "card_present": card_present,
        "weekend_transaction": weekend_transaction,
        "high_risk_merchant": high_risk_merchant,
        "channel": channel
    }
    
    with st.spinner("Analyzing..."):
        try:
            # Connect to serving container by service name 'serving' usually, 
            # but if running locally without compose network, might need localhost.
            # Using try/except to fallback or show error.
            try:
                response = requests.post(f"{API_URL}/predict", json=payload, timeout=5)
            except:
                # Fallback to localhost if 'serving' dns fails (running outside docker)
                response = requests.post("http://localhost:8000/predict", json=payload, timeout=5)
                
            if response.status_code == 200:
                result = response.json()
                
                # Display Results
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Fraud Score", f"{result['fraud_score']:.4f}")
                
                with col2:
                    risk_color = "red" if result['risk_level'] in ["Critical", "High"] else "green"
                    st.markdown(f"### Risk: :{risk_color}[{result['risk_level']}]")
                    
                with col3:
                    is_fraud_txt = "FRAUD DETECTED" if result['is_fraud'] == 1 else "Normal"
                    st.metric("Prediction", is_fraud_txt)
                
                # Actions
                st.divider()
                st.subheader("Actions")
                
                if st.button("📢 Notify Client (Start Agent)"):
                    # Call n8n webhook
                    try:
                        # Assuming n8n is listening
                        # n8n payload usually needs some context
                        agent_payload = {
                            "transaction": payload,
                            "prediction": result,
                            "timestamp": datetime.now().isoformat()
                        }
                        # Fire and forget or wait?
                        # requests.post(N8N_WEBHOOK_URL, json=agent_payload)
                        st.success(f"Agent triggered! (Simulated request to {N8N_WEBHOOK_URL})")
                    except Exception as e:
                        st.error(f"Failed to trigger agent: {e}")
                        
            else:
                st.error(f"Error from API: {response.text}")
                
        except Exception as e:
            st.error(f"Connection Error: {e}")

st.markdown("---")
st.caption("Bank Fraud Detection System - MLOps Demo")
