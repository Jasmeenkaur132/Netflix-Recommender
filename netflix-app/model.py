import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


def load_data():
    df = pd.read_csv(__file__.replace("model.py", "netflix_titles.csv"))
    text = df["description"].fillna("") + " " + df["listed_in"].fillna("")
    X = TfidfVectorizer(stop_words="english").fit_transform(text)
    return df, X


def recommend(df, X, row, k=5):
    scores = pd.Series(linear_kernel(X[row], X).ravel())
    best = scores.drop(row).nlargest(k)
    return df.loc[best.index].assign(score=best)


if __name__ == "__main__":
    df, X = load_data()
    row = df.index[df["title"] == "Narcos"][0]
    print(recommend(df, X, row)[["title", "score"]])
