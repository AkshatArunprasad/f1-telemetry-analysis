import streamlit as st
import fastf1
from fastf1 import plotting
from fastf1 import utils
import matplotlib.pyplot as plt
import os
import numpy as np

# page config
st.set_page_config(page_title="F1 Telemetry Analyzer",layout="wide")
st.title("F1 Telemetry Analysis Tool")
st.markdown("Analyse telemetry gaps between any two drivers")

# cache setup
cache_dir = 'f1_cache'
if not os.path.exists(cache_dir):
    os.makedirs(cache_dir)
fastf1.Cache.enable_cache(cache_dir)
plotting.setup_mpl()

# sidebar inputs for the user
st.sidebar.header("Session Settings")
year = st.sidebar.selectbox("Year",[2025,2024,2023],index=0)
gp = st.sidebar.text_input("Grand Prix(eg., Monza, Silverstone)", "Monza")
session_type = st.sidebar.selectbox("Session",['FP1','FP2','FP3','Q','R','S'],index=3)

st.sidebar.markdown("---")
st.sidebar.header("Driver Selection")
driver1 = st.sidebar.text_input("Driver 1 (Reference)","VER")
driver2 = st.sidebar.text_input("Driver 2 (Comparison)","NOR")

# Load data
@st.cache_data # prevents app from downloading data every time there's a change
def load_data(year, gp, session_type, d1, d2):
    try:
        session = fastf1.get_session(year,gp,session_type)
        session.load()
        laps_d1 = session.laps.pick_driver(d1).pick_fastest()
        laps_d2 = session.laps.pick_driver(d2).pick_fastest()
        tel_d1 = laps_d1.get_car_data().add_distance()
        tel_d2 = laps_d2.get_car_data().add_distance()

        return laps_d1,laps_d2,tel_d1,tel_d2,session.event['EventName']
    except Exception as e:
        return None,None,None,None,str(e)

if st.sidebar.button("Analyse Telemetry"):
    with st.spinner('Downloading F1 Data... this may take a minute...'):
        laps_d1,laps_d2,tel_d1,tel_d2,event_name = load_data(year,gp,session_type,driver1,driver2)

    if laps_d1 is None:
        st.error(f"Error loading data: {event_name}")
    else:
        st.success(f"Data Loaded: {event_name}")

        # speed trace
        st.subheader(f"Speed Trace: {driver1} vs {driver2}")
        fig1,ax1 = plt.subplots(figsize=(10,4))
        ax1.plot(tel_d1['Distance'], tel_d1['Speed'], color='blue', label=driver1)
        ax1.plot(tel_d2['Distance'], tel_d2['Speed'], color='orange', label=driver2)
        ax1.set_xlabel('Distance (m)')
        ax1.set_ylabel('Speed (km/h)')
        ax1.legend()
        st.pyplot(fig1)

        # delta
        st.subheader("Time Delta (Gap)")
        delta_time,ref_tel,dump_tel = utils.delta_time(laps_d1,laps_d2)
        fig2,ax2 = plt.subplots(figsize=(10,4))
        ax2.plot(ref_tel['Distance'],delta_time,color='white',linewidth=1)
        ax2.axhline(0,color='gray',linestyle='--')
        ax2.set_ylabel(f"<-- {driver2} Ahead | {driver1} Ahead -->")

        ax2.fill_between(ref_tel['Distance'],delta_time,0,where=delta_time<0,facecolor='green',alpha=0.5)
        ax2.fill_between(ref_tel['Distance'],delta_time,0,where=delta_time>0,facecolor='red',alpha=0.5)
        st.pyplot(fig2)

        # Speed map
        st.subheader("Track Speed Map")
        col1,col2 = st.columns(2)

        def plot_map(lap,driver_code):
            lap_data = lap.get_telemetry()
            x = lap_data['X']
            y = lap_data['Y']
            speed = lap_data['Speed']

            fig,ax = plt.subplots(figsize=(6,6))
            points = ax.scatter(x,y,c=speed,cmap='plasma',s=10,linewidth=0)
            ax.set_aspect('equal')
            ax.axis('off')
            ax.set_title(f"{driver_code} Speed Map")
            return fig
        
        with col1:
            st.pyplot(plot_map(laps_d1,driver1))
        with col2:
            st.pyplot(plot_map(laps_d2,driver2))
