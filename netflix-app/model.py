from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

CSV = Path(__file__).with_name("netflix_titles.csv")  # same folder as this file

# Genre words that appear on so many titles that they explain nothing
TOO_COMMON = {"tv", "shows", "movies", "international"}


def load_data():
    df = pd.read_csv(CSV)
    text = df["description"].fillna("") + " " + df["listed_in"].fillna("")
    tfidf = TfidfVectorizer(stop_words="english")
    X = tfidf.fit_transform(text)
    return df, X, tfidf.get_feature_names_out()


def recommend(df, X, row, k=5, kind=None):
    """The k titles most similar to this row. kind can be "Movie" or "TV Show"."""
    scores = pd.Series(linear_kernel(X[row], X).ravel()).drop(row)
    if kind:
        scores = scores[df.loc[scores.index, "type"] == kind]
    best = scores.nlargest(k)
    return df.loc[best.index].assign(score=best)


def shared_words(X, words, a, b, n=3):
    """The words that add most to the similarity between two titles."""
    points = X[a].multiply(X[b]).toarray().ravel()
    ranked = [words[i] for i in points.argsort()[::-1] if points[i] > 0]
    return [w for w in ranked if w not in TOO_COMMON][:n]


if __name__ == "__main__":
    df, X, words = load_data()
    row = df.index[df["title"] == "Narcos"][0]
    for i, r in recommend(df, X, row).iterrows():
        print(f"{r['score']:.2f}  {r['title']}  {shared_words(X, words, row, i)}")
