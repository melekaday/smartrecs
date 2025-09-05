import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# 1) CSV'yi oku
movies = pd.read_csv("tmdb_5000_movies.csv")

# 2) Sadece başlık ve açıklama ile çalışalım
df = movies[['title', 'overview']].dropna().reset_index(drop=True)

# 3) TF-IDF vektörleri
tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(df['overview'])

# 4) Tüm filmler arası kosinüs benzerliği
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

# 5) Hızlı erişim için title -> index eşlemesi
indices = pd.Series(df.index, index=df['title']).drop_duplicates()

def get_recommendations(title, topn=5):
    if title not in indices:
        raise KeyError(f"'{title}' başlığında film bulunamadı. CSV'deki tam adla deneyin.")
    idx = indices[title]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:topn+1]  # kendisi hariç en benzer topn
    movie_indices = [i for i, _ in sim_scores]
    return df['title'].iloc[movie_indices].tolist()

if __name__ == "__main__":
    # Örnek: Inception yerine CSV'de kesin olan bir başlık deneyebilirsin
    # Aşağıdakiler genelde var: "The Dark Knight", "Interstellar", "The Avengers", "Avatar", "The Matrix"
    query = "Interstellar"
    try:
        recs = get_recommendations(query, topn=5)
        print(f"'{query}' için öneriler:")
        for i, r in enumerate(recs, 1):
            print(f"{i}. {r}")
    except KeyError as e:
        print(e)
