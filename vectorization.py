# NOTE: This is an EXPLORATORY / EDA script only.
# It fits a DIFFERENT TF-IDF (5000 features, no feature selection) than the
# one used in production (classification.py: 20000 features -> chi2 -> 5000).
# It is intentionally saved under a different filename so it can never
# silently overwrite the real tfidf_vectorizer.pkl that feature_selector.pkl
# and resume_classifier.pkl were trained against. Do NOT rename the output
# below to tfidf_vectorizer.pkl.
import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer

# Load Cleaned Dataset
df = pd.read_csv("data/cleaned_train.csv")

# Input Feature
X = df["Cleaned_Text"]

# TF-IDF Vectorizer
tfidf = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1,2)
)

# Convert Text into Numerical Features
X_tfidf = tfidf.fit_transform(X)

# Print Information
print("TF-IDF Matrix Shape:")
print(X_tfidf.shape)

print("\nNumber of Features:")
print(len(tfidf.get_feature_names_out()))

print("\nFirst 20 Features:")
print(tfidf.get_feature_names_out()[:20])

# Save TF-IDF Vectorizer
with open("models/tfidf_vectorizer.pkl", "wb") as file:
    pickle.dump(tfidf, file)

print("\nTF-IDF Vectorizer Saved Successfully!")