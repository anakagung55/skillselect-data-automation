import streamlit as st
import pandas as pd
import io

# Page Configuration
st.set_page_config(page_title="SkillSelect DB Automator", page_icon="⚙️", layout="wide")

def clean_skillselect_data(df):
    """
    Professional Cleaning Pipeline:
    1. Standardizes headers to snake_case for DB compatibility.
    2. Drops 'As at Month' columns as per technical requirements.
    3. Removes empty rows and duplicates.
    """
    # 1. Normalize Header Formatting (snake_case)
    # Essential for preventing SQL syntax errors during DB ingestion.
    df.columns = [str(c).strip().lower().replace(' ', '_') for c in df.columns]

    # 2. Targeted Column Removal
    # Removing 'as_at_month' and variations to streamline the schema.
    cols_to_drop = [c for c in df.columns if 'month' in c]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)

    # 3. Data Integrity: Remove fully empty rows and identical duplicates
    df = df.dropna(how='all')
    df = df.drop_duplicates()
    
    return df

# --- UI INTERFACE ---
st.title("⚙️ SkillSelect Data Pipeline Automator")
st.markdown("""
This utility automates the transformation of raw SkillSelect Excel exports into 
**Database-Ready CSV formats**. It standardizes schemas and removes redundant metadata.
""")

st.sidebar.header("Deployment Status")
st.sidebar.success("Production Environment: Active")

# File Uploader Component
uploaded_file = st.file_uploader("Drag and drop SkillSelect Excel file (.xlsx)", type=["xlsx"])

if uploaded_file is not None:
    # Processing Raw Excel
    try:
        df_raw = pd.read_excel(uploaded_file, engine='openpyxl')
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📥 Raw Data Preview")
            st.caption(f"Original Shape: {df_raw.shape[0]} rows, {df_raw.shape[1]} columns")
            st.dataframe(df_raw.head(10), use_container_width=True)
        
        if st.button("🚀 Execute Data Transformation"):
            # Transformation Logic
            df_cleaned = clean_skillselect_data(df_raw)
            
            with col2:
                st.subheader("📤 Processed Data Preview")
                st.caption(f"Cleaned Shape: {df_cleaned.shape[0]} rows, {df_cleaned.shape[1]} columns")
                st.dataframe(df_cleaned.head(10), use_container_width=True)
            
            st.success(f"Processing Complete! Removed {df_raw.shape[0] - df_cleaned.shape[0]} redundant/duplicate rows.")
            
            # Prepare CSV Buffer for Database Ingestion
            csv_buffer = io.StringIO()
            df_cleaned.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            
            # Download Action
            st.download_button(
                label="📥 Download Database-Ready CSV",
                data=csv_data,
                file_name=f"DB_Ready_{uploaded_file.name.replace('.xlsx', '.csv')}",
                mime="text/csv",
                help="Click to download the cleaned file for DB Import"
            )
            
    except Exception as e:
        st.error(f"Error processing file: {e}")

st.divider()
st.caption("Interlace Studies Automation Tool - © 2026 Internal Deployment")