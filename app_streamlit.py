
import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import requests
import ast
import plotly.express as px
import os

# -----------------------------
# Sayfa yapılandırması ve tema
st.set_page_config(
    page_title="🎬 SmartRecs Dashboard",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
st.sidebar.title("🎬 SmartRecs")
st.sidebar.markdown("""
**Kullanım:**
- Film seç → Önerileri göster
- Favori filmleri ekle ve takip et
- Tür grafikleri ile analiz et
""")

# -----------------------------
# 1) TMDb API Key
# 1) TMDb API Key (artık .env'den gelecek)
from dotenv import load_dotenv
load_dotenv()  # .env dosyasını yükler
API_KEY = os.getenv("API_KEY")  
FAVORITE_FILE = "favorites.csv"


# -----------------------------
# 2) Veri yükleme
@st.cache_data
def load_data():
    movies = pd.read_csv("tmdb_5000_movies.csv")
    df = movies[['id', 'title', 'overview', 'genres']].dropna().reset_index(drop=True)
    return df

df = load_data()

# -----------------------------
# 3) Öneri modelini oluştur
@st.cache_resource
def build_model():
    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(df['overview'])
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    indices = pd.Series(df.index, index=df['title']).drop_duplicates()
    return cosine_sim, indices

cosine_sim, indices = build_model()

# -----------------------------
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
# 6) Başlık
st.title("🎬 SmartRecs – Film Önerici Dashboard")

# --- Film seçimi ve öneriler ---
film = st.selectbox("Bir film seç:", df['title'].values)

if st.button("Önerileri Göster"):
    öneriler_df = get_recommendations(film)
    if len(öneriler_df) == 0:
        st.error("Bu film için öneri bulunamadı.")
    else:
        st.markdown("<h2 style='color:#4B9FF5;'>🎬 Önerilen Filmler</h2>", unsafe_allow_html=True)
        cols = st.columns(5)
        for idx, row in enumerate(öneriler_df.itertuples()):
            poster = get_poster(row.id)
            with cols[idx % 5]:
                if poster:
                    st.image(poster, width=140)
                st.caption(row.title)

# -----------------------------
# 7) Favori filmleri yükle veya oluştur
if os.path.exists(FAVORITE_FILE):
    favorites_df = pd.read_csv(FAVORITE_FILE)
    st.session_state.favorites = favorites_df['title'].tolist()
else:
    st.session_state.favorites = []

st.markdown("<h2 style='color:#FF4B4B;'>💖 Favori Filmleriniz</h2>", unsafe_allow_html=True)
for movie in st.session_state.favorites:
    st.write(movie)

# Favorilere ekleme ve CSV’ye kaydetme
if st.button("Seçilen Film Favorilere Ekle"):
    if film not in st.session_state.favorites:
        st.session_state.favorites.append(film)
        pd.DataFrame({'title': st.session_state.favorites}).to_csv(FAVORITE_FILE, index=False)
        st.success(f"'{film}' favorilere eklendi ve kaydedildi!")
    else:
        st.warning(f"'{film}' zaten favorilerde.")

# -----------------------------
# 8) Popüler türleri grafikle göster
@st.cache_data
def extract_genres(df):
    all_genres = []
    for g in df['genres']:
        try:
            genre_list = [i['name'] for i in ast.literal_eval(g)]
            all_genres.extend(genre_list)
        except:
            continue
    genre_counts = pd.Series(all_genres).value_counts()
    return genre_counts

genre_counts = extract_genres(df)

st.markdown("<h2 style='color:#F5A623;'>🎨 Popüler Film Türleri</h2>", unsafe_allow_html=True)
fig = px.bar(
    genre_counts.head(10),
    x=genre_counts.head(10).index,
    y=genre_counts.head(10).values,
    labels={'x':'Tür', 'y':'Film Sayısı'},
    color=genre_counts.head(10).values,
    color_continuous_scale='Viridis'
)
st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# 9) Favori filmleri türlerine göre grafikle göster
if st.session_state.favorites:
    st.markdown("<h2 style='color:#34D399;'>📊 Favori Filmler Tür Grafiği</h2>", unsafe_allow_html=True)
    fav_df = df[df['title'].isin(st.session_state.favorites)]

    fav_genres = []
    for g in fav_df['genres']:
        try:
            fav_genres.extend([i['name'] for i in ast.literal_eval(g)])
        except:
            continue

    fav_genre_counts = pd.Series(fav_genres).value_counts()

    if not fav_genre_counts.empty:
        fig_fav = px.bar(
            fav_genre_counts,
            x=fav_genre_counts.index,
            y=fav_genre_counts.values,
            labels={'x':'Tür', 'y':'Favori Film Sayısı'},
            color=fav_genre_counts.values,
            color_continuous_scale='Plasma'
        )
        st.plotly_chart(fig_fav, use_container_width=True)
    else:
        st.info("Henüz favori filmleriniz yok veya tür bilgisi eksik.")

# -----------------------------
# 10) Favorilere özel öneriler
if st.session_state.favorites:
    st.markdown("<h2 style='color:#FF69B4;'>🎯 Favori Filmlere Özel Öneriler</h2>", unsafe_allow_html=True)
    
    all_recommendations = pd.DataFrame()
    for fav_movie in st.session_state.favorites:
        recs = get_recommendations(fav_movie, topn=3)
        all_recommendations = pd.concat([all_recommendations, recs])
    
    all_recommendations = all_recommendations.drop_duplicates(subset='title')
    all_recommendations = all_recommendations[~all_recommendations['title'].isin(st.session_state.favorites)]
    
    if not all_recommendations.empty:
        st.write("Favori filmlerinizden yola çıkarak önerilen filmler:")
        cols = st.columns(5)
        for idx, row in enumerate(all_recommendations.itertuples()):
            poster = get_poster(row.id)
            with cols[idx % 5]:
                if poster:
                    st.image(poster, width=140)
                st.caption(row.title)
    else:
        st.info("Şu anda favori filmlerinizden yeni öneri bulunamadı.")
