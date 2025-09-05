import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import requests

# -----------------------------
# 1) TMDb API Key
API_KEY = "987cec3ca247625d001efdde36b60b7b"  # <-- buraya kendi key'ini yapıştır
# -----------------------------

# 2) Veri yükleme
@st.cache_data
def load_data():
    movies = pd.read_csv("tmdb_5000_movies.csv")
    df = movies[['id', 'title', 'overview']].dropna().reset_index(drop=True)
    return df

df = load_data()

# 3) Öneri modelini oluştur
@st.cache_resource
def build_model():
    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(df['overview'])
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    indices = pd.Series(df.index, index=df['title']).drop_duplicates()
    return cosine_sim, indices

cosine_sim, indices = build_model()

# 4) Öneri fonksiyonu
def get_recommendations(title, topn=5):
    if title not in indices:
        return []
    idx = indices[title]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:topn+1]
    movie_indices = [i for i, _ in sim_scores]
    return df.iloc[movie_indices]

# 5) Poster alma fonksiyonu
def get_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
    data = requests.get(url).json()
    poster_path = data.get("poster_path")
    if poster_path:
        return f"https://image.tmdb.org/t/p/w200{poster_path}"
    return None

# -----------------------------
# 6) Streamlit Arayüzü
st.title("🎬 SmartRecs – Film Önerici (Posterli)")

film = st.selectbox("Bir film seç:", df['title'].values)

if st.button("Önerileri Göster"):
    öneriler_df = get_recommendations(film)
    if len(öneriler_df) == 0:
        st.error("Bu film için öneri bulunamadı.")
    else:
        st.subheader(f"'{film}' için öneriler:")
        cols = st.columns(5)  # 5 poster yan yana
        for idx, row in enumerate(öneriler_df.itertuples()):
            poster = get_poster(row.id)
            with cols[idx % 5]:
                if poster:
                    st.image(poster, width=120)
                st.caption(row.title)
