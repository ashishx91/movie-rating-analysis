# app.py
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime
import os

@st.cache_data
def load_data():
    conn = sqlite3.connect('movies.db')
    query = """
    SELECT * FROM movies WHERE year BETWEEN 2016 AND 2026
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def run_query(df, year_min, year_max, genre_filter, platform_filter):
    filtered_df = df[(df['year'] >= year_min) & (df['year'] <= year_max)]
    if genre_filter:
        filtered_df = filtered_df[filtered_df['genre'].str.contains(genre_filter, case=False, na=False)]
    if platform_filter:
        filtered_df = filtered_df[filtered_df['platform'] == platform_filter]
    
    # Average rating per genre
    genre_ratings = filtered_df.groupby('genre')['rating'].agg(['mean', 'count']).reset_index()
    genre_ratings.columns = ['genre', 'avg_rating', 'count']
    genre_ratings = genre_ratings[genre_ratings['count'] >= 5].sort_values('avg_rating', ascending=False)
    
    # Rating trends over time
    trends = filtered_df.groupby(['year', 'genre'])['rating'].mean().reset_index()
    
    return genre_ratings, trends, len(filtered_df)

def main_ui():
    st.set_page_config(layout="wide", page_title="Movie Rating Analysis Dashboard", page_icon="🎬")
    
    # Custom CSS for dark theme and glassmorphism
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
        color: #ffffff;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
    }
    
    h1, h2, h3 {
        color: #ffffff;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    
    .stMetric > label {
        color: #e0e0e0 !important;
        font-size: 1.1rem;
    }
    
    .stMetric > div > div {
        color: #ffffff !important;
        font-size: 2.5rem;
        font-weight: 700;
    }
    
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .stPlotlyChart {
        background: rgba(0, 0, 0, 0.2);
        border-radius: 12px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Title
    st.title("🎬 Movie Rating Analysis Dashboard")
    st.markdown("---")
    
    if not os.path.exists('movies.db'):
        st.warning("Please run `python setup_db.py` first to populate the database with IMDb/Netflix data.")
        st.stop()
    
    df = load_data()
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    year_min, year_max = st.sidebar.slider("Year Range", 2016, 2026, (2016, 2026))
    genres = ['All'] + sorted(df['genre'].dropna().unique().tolist())
    genre_filter = st.sidebar.selectbox("Genre", genres, index=0)
    if genre_filter == 'All':
        genre_filter = None
    platforms = ['All'] + sorted(df['platform'].dropna().unique().tolist())
    platform_filter = st.sidebar.selectbox("Platform", platforms, index=0)
    if platform_filter == 'All':
        platform_filter = None
    
    # KPIs
    genre_ratings, trends, total_movies = run_query(df, year_min, year_max, genre_filter, platform_filter)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Movies", f"{total_movies:,}")
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        avg_rating = genre_ratings['avg_rating'].mean() if not genre_ratings.empty else 0
        st.metric("Avg Rating", f"{avg_rating:.2f}")
        st.markdown('</div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        top_genre = genre_ratings.iloc[0]['genre'] if not genre_ratings.empty else "N/A"
        top_rating = genre_ratings.iloc[0]['avg_rating'] if not genre_ratings.empty else 0
        st.metric("Top Genre", f"{top_genre} ({top_rating:.2f})")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📊 Top Genres by Average Rating")
        if not genre_ratings.empty:
            fig_bar = px.bar(genre_ratings.head(10), x='avg_rating', y='genre', 
                           orientation='h',
                           title="Highest Rated Genres",
                           color='avg_rating',
                           color_continuous_scale='Viridis')
            fig_bar.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color="#ffffff",
                height=500
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📈 Rating Trends Over Time")
        if not trends.empty:
            fig_line = px.line(trends, x='year', y='rating', color='genre',
                             title="Genre Rating Trends (2016-2026)",
                             color_discrete_sequence=px.colors.qualitative.Set3)
            fig_line.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color="#ffffff",
                height=500
            )
            st.plotly_chart(fig_line, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Raw data
    with st.expander("📋 View Filtered Data"):
        st.dataframe(genre_ratings)

if __name__ == "__main__":
    main_ui()
