import streamlit as st
import pandas as pd
import requests
from datetime import datetime
import os

# --- INITIALIZATION ---
if not os.path.exists('data'):
    os.makedirs('data')

st.set_page_config(page_title="GSA Intake", layout="wide")

# --- LIVE PRICE ENGINE ---
@st.cache_data(ttl=600)
def get_prices():
    api_key = "PUBI2DHRPRIF5SWOHHEG846WOHHEG"
    url = f"https://api.metals.dev/v1/latest?api_key={api_key}&currency=USD"
    try:
        data = requests.get(url).json()
        return {"silver": float(data['metals']['silver']), "gold": float(data['metals']['gold'])}
    except:
        return {"silver": 30.00, "gold": 2350.00}

prices = get_prices()
spot_silver = prices['silver']

# --- DATA: WEIGHTS & FIXED PRICES ---
# Troy Oz of Silver
SILVER_CONTENT = {
    "MORGAN": 0.7734, "PEACE": 0.7734, "EISENHOWER 40%": 0.3161,
    "KENNEDY 1964": 0.3617, "KENNEDY 65-70": 0.1479, "WALKING LIBERTY": 0.3617, 
    "FRANKLIN": 0.3617, "BARBER": 0.3617, "SEATED LIBERTY": 0.3617,
    "WASHINGTON": 0.1808, "STANDING LIBERTY": 0.1808,
    "ROOSEVELT": 0.0723, "MERCURY": 0.0723, "JEFFERSON (WAR)": 0.0563
}

# Fixed price per coin for non-silver categories
FIXED_BUY_PRICES = {
    "WHEAT/STEEL": 0.02, "INDIAN HEAD": 0.75, "FLYING EAGLE": 15.00, "LARGE CENT": 12.00,
    "BUFFALO": 0.20, "VICTORY": 0.40, "SHIELD": 1.00, "HALF CENT": 15.00, 
    "2 CENT PIECE": 10.00, "3 CENT PIECE": 12.00
}

# --- SIDEBAR: CUSTOMER INFO ---
st.sidebar.header("📝 Deal Header")
cust_name = st.sidebar.text_input("Customer Name")
check_num = st.sidebar.text_input("Check #")
price_paid = st.sidebar.number_input("Total Price Paid ($)", min_value=0.0, step=1.0)
st.sidebar.divider()
st.sidebar.metric("Live Silver Spot", f"${spot_silver:.2f}")

# --- MAIN UI ---
st.title("🪙 GSA Acquisition System")

categories = {
    "Silver Dollars": ["PEACE", "MORGAN", "EISENHOWER 40%"],
    "Silver Halves": ["KENNEDY 1964", "KENNEDY 65-70", "WALKING LIBERTY", "FRANKLIN", "BARBER", "SEATED LIBERTY"],
    "Silver Quarters": ["WASHINGTON", "STANDING LIBERTY", "BARBER"],
    "Silver Dimes": ["ROOSEVELT", "MERCURY", "SEATED LIBERTY", "BARBER"],
    "Cents & Nickels": ["WHEAT/STEEL", "INDIAN HEAD", "FLYING EAGLE", "LARGE CENT", "JEFFERSON (WAR)", "SHIELD", "VICTORY", "BUFFALO"],
    "Exotics": ["HALF CENT", "2 CENT PIECE", "3 CENT PIECE", "COSTUME", "FOREIGN", ".999 FINE", "STERLING", "10K", "14K", "18K", "22K", "PLAT."]
}

total_melt_value = 0.0

# Building the interactive list
for cat_name, items in categories.items():
    with st.expander(f"📁 {cat_name}"):
        for item in items:
            ukey = f"{cat_name}_{item}".replace(" ", "_")
            c1, c2, c3 = st.columns([3, 1, 2])
            
            # 1. Item Name
            c1.write(f"**{item}**")
            
            # 2. Quantity Input
            qty = c2.number_input("Qty", min_value=0, step=1, key=f"q_{ukey}", label_visibility="collapsed")
            
            # 3. Calculation Logic
            item_val = 0.0
            if item in SILVER_CONTENT:
                item_val = qty * SILVER_CONTENT[item] * spot_silver
            elif item in FIXED_BUY_PRICES:
                item_val = qty * FIXED_BUY_PRICES[item]
            
            total_melt_value += item_val
            
            if qty > 0:
                c3.write(f"Value: **${item_val:.2f}**")

# --- PROFIT SUMMARY ---
st.divider()
profit = total_melt_value - price_paid
c_v1, c_v2, c_v3 = st.columns(3)
c_v1.metric("Inventory Value", f"${total_melt_value:.2f}")
c_v2.metric("Price Paid", f"${price_paid:.2f}")
c_v3.metric("Net Profit", f"${profit:.2f}", delta=f"{profit:.2f}")

# --- FINALIZE ---
if st.button("Finalize Deal & Save to Log", type="primary", use_container_width=True):
    if not cust_name:
        st.error("Please enter a customer name.")
    else:
        # Save to CSV (The local replacement for Excel)
        log_file = 'data/deals_log.csv'
        new_deal = pd.DataFrame([{
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Customer": cust_name,
            "Check": check_num,
            "Total_Value": total_melt_value,
            "Paid": price_paid,
            "Profit": profit
        }])
        
        new_deal.to_csv(log_file, mode='a', index=False, header=not os.path.exists(log_file))
        st.success(f"Deal for {cust_name} saved to data/deals_log.csv!")
        st.balloons()