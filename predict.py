import pickle
import os

from resume_parser import extract_text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

with open(os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"), "rb") as f:
    tfidf = pickle.load(f)

with open(os.path.join(MODELS_DIR, "feature_selector.pkl"), "rb") as f:
    selector = pickle.load(f)

with open(os.path.join(MODELS_DIR, "resume_classifier.pkl"), "rb") as f:
    model = pickle.load(f)

with open(os.path.join(MODELS_DIR, "label_encoder.pkl"), "rb") as f:
    label_encoder = pickle.load(f)
# ==============================
# Predict Role Function
# ==============================

def predict_role(resume_text):

    # Convert resume text to TF-IDF features
    resume_tfidf = tfidf.transform([resume_text])

    # Apply same feature selection used during training
    resume_selected = selector.transform(resume_tfidf)

    # Predict category
    prediction = model.predict(resume_selected)
    category = label_encoder.inverse_transform(prediction)[0]

    # Confidence score (if supported by the model)
    confidence = None

    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(resume_selected)[0]
        confidence = round(max(proba) * 100, 2)

    return {
        "predicted_category": category,
        "confidence": confidence
    }


# ==============================
# Testing
# ==============================

if __name__ == "__main__":

    resume_path = input("Enter Resume PDF Path: ")

    # Extract text from PDF
    resume_text = extract_text(resume_path)

    # Predict role
    result = predict_role(resume_text)

    print("\n==============================")
    print("Predicted Category :", result["predicted_category"])
    print("Confidence :", result["confidence"])
    print("==============================")