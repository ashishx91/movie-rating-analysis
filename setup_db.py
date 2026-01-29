# setup_db.py (CORRECTED - Copy this exactly)
import sqlite3
import pandas as pd
import os
import numpy as np

def create_table():
    conn = sqlite3.connect('movies.db')
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        year INTEGER,
        rating REAL,
        genre TEXT,
        platform TEXT
    )
    ''')
    conn.commit()
    conn.close()
    print("✅ Table created.")

def ingest_movies_csv(csv_file='movies.csv'):
    if not os.path.exists(csv_file):
        print(f"❌ {csv_file} not found!")
        return
    
    print("📥 Loading your movies.csv...")
    df = pd.read_csv(csv_file)
    print(f"📊 Loaded: {len(df)} movies | Columns: {list(df.columns)}")
    
    # Map YOUR CSV columns exactly [file:25]
    df['title'] = df['Title'].astype(str)
    df['year'] = pd.to_numeric(df['Year'], errors='coerce').fillna(2020).astype(int)
    df['rating'] = pd.to_numeric(df['Rating'], errors='coerce')
    df['platform'] = 'IMDb'
    
    # Explode genres: "Action,Adventure,Sci-Fi" → ['Action', 'Adventure', 'Sci-Fi']
    df['genre'] = df['Genre'].astype(str).str.split(',')
    df = df.explode('genre')
    df['genre'] = df['genre'].str.strip().str.title()
    
    # Filter 2016-2026 + clean
    df = df.dropna(subset=['title', 'rating', 'genre'])
    df = df[(df['year'] >= 2016) & (df['year'] <= 2026)]
    df['rating'] = df['rating'].clip(lower=0, upper=10)
    
    print(f"🔄 Filtered: {len(df)} movies ready")
    print("🏆 Top 5 Genres:", df['genre'].value_counts().head().to_dict())
    print("📈 Avg Rating: {:.2f}".format(df['rating'].mean()))
    
    # Save to DB
    conn = sqlite3.connect('movies.db')
    df[['title', 'year', 'rating', 'genre', 'platform']].to_sql('movies', conn, if_exists='replace', index=False)
    conn.close()
    print("✅ SUCCESS! Database ready.")
    print("🚀 Run: streamlit run app.py")

if __name__ == "__main__":
    create_table()
    ingest_movies_csv()
