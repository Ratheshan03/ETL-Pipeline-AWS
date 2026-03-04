import streamlit as st
import pandas as pd
import os

# Set page config
st.set_page_config(page_title="Data Pipeline Visualizer", layout="wide")

st.title("Restaurant Data ETL Pipeline View")

@st.cache_data
def load_data(path):
    if os.path.exists(path):
        return pd.read_csv(path)
    return None

clean_path = 'dataset/restaurant_data_clean.csv'
raw_path = 'dataset/restaurant_data_raw.csv'
rejected_path = 'dataset/rejected_records.csv'

clean_df = load_data(clean_path)
raw_df = load_data(raw_path)
rejected_df = load_data(rejected_path)

st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Raw Data", "Cleaned Data", "Rejected Data"])

if page == "Dashboard":
    st.header("Pipeline Overview")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Rows Loaded (Raw)", f"{len(raw_df)}" if raw_df is not None else "0")
    col2.metric("Clean Records (Final)", f"{len(clean_df)}" if clean_df is not None else "0")
    col3.metric("Rejected/Duplicate", f"{len(rejected_df)}" if rejected_df is not None else "0")
    
    if clean_df is not None:
        st.subheader("Category Distribution (Cleaned)")
        st.bar_chart(clean_df['category'].value_counts())
        
        st.subheader("Rating Overview")
        st.line_chart(clean_df['rating'].value_counts().sort_index())

elif page == "Raw Data":
    st.header("Raw Synthetic Data")
    if raw_df is not None:
        st.dataframe(raw_df.head(100))
    else:
        st.warning("Generate data by running `python src/run_pipeline.py` first.")

elif page == "Cleaned Data":
    st.header("Cleaned Output")
    if clean_df is not None:
        st.dataframe(clean_df.head(100))
    else:
        st.warning("Run pipeline via `python src/run_pipeline.py` to view clean data.")

elif page == "Rejected Data":
    st.header("Rejected / Filtered Records")
    if rejected_df is not None:
        st.dataframe(rejected_df)
    else:
        st.info("No rejected records found. Pipeline might not have run.")
