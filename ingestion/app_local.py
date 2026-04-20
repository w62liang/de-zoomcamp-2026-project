import subprocess
import sys
import os

def install_requirements():
    for package in ["plotly", "pandas", "streamlit"]:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"])

install_requirements()

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="GitHub Activity Analytics", layout="wide")
st.title("What Are Programmers Doing")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "github_final_data.csv")

if os.path.exists(csv_path):
    df = pd.read_csv(csv_path)
    
    if not df.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Event Type Distribution")
            event_counts = df['type'].value_counts().reset_index()
            event_counts.columns = ['Event Type', 'Count']
            
            fig_pie = px.pie(
                event_counts, 
                values='Count', 
                names='Event Type', 
                hole=0.3,  # Modern Donut style
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_pie.update_traces(textinfo='percent+label')
            fig_pie.update_layout(showlegend=True, legend_title="Event Types")
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            st.subheader("Top Programming Languages")
            lang_df = df[~df['language'].isin(['N/A', 'Unknown', 'None', None])]
            if not lang_df.empty:
                lang_counts = lang_df['language'].value_counts().reset_index()
                lang_counts.columns = ['Language', 'Count']
                lang_counts = lang_counts.sort_values(by='Count', ascending=False).head(10)
                
                fig_bar = px.bar(
                    lang_counts, 
                    x='Language', 
                    y='Count',
                    color='Count',
                    color_continuous_scale='Viridis',
                    text_auto=True
                )
                fig_bar.update_layout(xaxis={'categoryorder':'total descending'})
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("No language metadata available in current dataset.")
            
        with st.expander("Raw Data Record View"):
            st.dataframe(df, use_container_width=True)
    else:
        st.error("Dataset is empty. Please run the collector script first.")
else:
    st.error("Data source file (github_final_data.csv) not found in the current directory.")