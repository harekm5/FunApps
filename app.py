import streamlit as st
import pandas as pd

# --- APP CONFIGURATION ---
st.set_page_config(page_title="Silver Bullet Pacer", page_icon="🍺")

# --- CUSTOM STYLING ---
# This makes it look like a "Coors Light" themed app
st.markdown("""
    <style>
    .stApp {
        background-color: #f0f4f8;
    }
    div.stButton > button {
        background-color: #004B8D;
        color: white;
        width: 100%;
        border-radius: 10px;
        height: 50px;
        font-size: 20px;
    }
    div.stButton > button:hover {
        background-color: #003366;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

# --- HEADER ---
st.title("🍺 The Silver Bullet Pacer")
st.caption("Scientific calibration for the perfect buzz.")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("Your Stats")
    weight_lbs = st.number_input("Weight (lbs)", min_value=100, max_value=400, value=180)
    sex = st.selectbox("Sex", ["Male", "Female"])
    duration = st.slider("Event Duration (Hours)", min_value=1.0, max_value=8.0, value=3.0, step=0.5)

# --- THE LOGIC (Widmark Formula) ---
def calculate_schedule():
    # Constants
    CL_ABV = 0.042
    CAN_VOL_OZ = 12
    ALCOHOL_DENSITY = 0.789
    OZ_TO_ML = 29.5735
    TARGET_BAC = 0.055
    ELIMINATION_RATE = 0.015
    
    # Conversions
    weight_grams = weight_lbs * 453.592
    r = 0.68 if sex == "Male" else 0.55
    
    # Alcohol in ONE can
    grams_per_can = (CAN_VOL_OZ * OZ_TO_ML) * CL_ABV * ALCOHOL_DENSITY
    
    # BAC increase per can
    bac_per_beer = (grams_per_can * 100) / (weight_grams * r)
    
    # Phase 1: Loading (Warm Up)
    initial_beers = TARGET_BAC / bac_per_beer
    
    # Phase 2: Maintenance
    hours_to_burn_one = bac_per_beer / ELIMINATION_RATE
    mins_between = hours_to_burn_one * 60
    
    return initial_beers, mins_between, bac_per_beer

# --- RUN BUTTON ---
if st.button("CALCULATE STRATEGY"):
    initial_beers, mins_between, bac_per_beer = calculate_schedule()
    
    # --- DISPLAY RESULTS ---
    st.divider()
    
    # 1. Warm Up Section
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="WARM UP (1st Hour)", value=f"{round(initial_beers)} Cans", delta="Get to the zone")
    with col2:
        st.metric(label="MAINTENANCE PACE", value=f"Every {int(mins_between)} mins", delta="Stay in the zone", delta_color="off")

    st.info(f"💡 **Science:** At your weight, one Coors Light raises your BAC by **{bac_per_beer:.3f}%**. Your liver burns that off in **{int(mins_between)} minutes**.")

    # 2. The Timeline
    st.subheader("📋 Your Drink Schedule")
    
    schedule_data = []
    
    # Add Warmup
    schedule_data.append({"Time": "00:00 (Start)", "Action": f"Drink {round(initial_beers)} beers rapidly"})
    
    # Add Maintenance
    current_time_min = 60 # Start maintenance after 1 hour
    beer_count = round(initial_beers)
    
    while current_time_min < (duration * 60):
        current_time_min += mins_between
        if current_time_min < (duration * 60):
            beer_count += 1
            # Format time
            h = int(current_time_min / 60)
            m = int(current_time_min % 60)
            time_str = f"{h}h {m:02d}m"
            schedule_data.append({"Time": time_str, "Action": f"Crack Beer #{beer_count}"})
            
    # Display as a clean table
    df = pd.DataFrame(schedule_data)
    st.table(df)
    
    st.success(f"🏁 **Total Consumption:** Approx {beer_count} beers over {duration} hours.")
