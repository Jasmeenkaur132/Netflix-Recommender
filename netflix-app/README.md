# Your Next Netflix Binge

Pick a title you liked and get five similar ones, chosen from 8,807 Netflix movies and TV shows.

## How it works

1. Combine each title's description and genres into one text.
2. Turn the text into numbers with TF-IDF, so rare words count more than common ones.
3. Compare titles with cosine similarity and show the top five.

## Example

Picking **Narcos** gives: Miss Dynamite, Narcos: Mexico, El Cartel 2, El Chapo and Ganglands.

## Run it yourself

```
pip install -r requirements.txt
python -m streamlit run app.py
```

## Limits

It matches words, not meaning, so "cop" and "detective" count as unrelated. A next step is to try sentence embeddings.

## Built with

Python, pandas, scikit-learn and Streamlit.
Data: [Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) on Kaggle.