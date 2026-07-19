import os

print("Running file:", os.path.abspath(__file__))
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os

# our own pipeline modules
from resume_parser import (
    extract_text,
    extract_name,
    extract_email,
    extract_phone,
    extract_skills,
    extract_education,
    extract_experience
)


from jd_parser import (
    parse_job_description
)

from jd_matching import (
    match_skills,
    match_experience,
    match_education,
    calculate_ats_score
)
from jd_parser import (
    parse_job_description,
    extract_job_title
)

from predict import predict_role


app = Flask(__name__)
CORS(app)  # allow the frontend (opened as a separate html file) to call this API




import tempfile
UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "aegisscreen_uploads")

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
# ==============================
# Health Check
# (just to check the server is running)
# ==============================

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "Server is running fine"})

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload")
def upload():
    return render_template("upload.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/login")
def login():
    return render_template("login.html")


# ==============================
# Main Analyze Route
# ==============================
# Frontend sends:
#   - resume  -> a PDF file            (required)
#   - jd_text -> pasted JD text        (optional)
#   - jd_file -> a JD PDF file         (optional)
#
# At least one of jd_text / jd_file should be given if you want
# JD matching + ATS score. If neither is given, we just return the
# predicted category and parsed resume details.

@app.route("/api/analyze", methods=["POST"])
def analyze():
    print("===== ANALYZE API HIT =====")
    print(request.files)
    print(request.form)

    # ------------------------------
    # 1. Check resume file was sent
    # ------------------------------
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    resume_file = request.files["resume"]

    if resume_file.filename == "":
        return jsonify({"error": "No resume file selected"}), 400

    if not resume_file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF resumes are supported"}), 400

    # save resume to uploads folder
    resume_path = os.path.join(UPLOAD_FOLDER, resume_file.filename)
    resume_file.save(resume_path)

    # ------------------------------
    # 2. Parse Resume
    # ------------------------------
    resume_text = extract_text(resume_path)

    resume_info = {
        "name": extract_name(resume_text),
        "email": extract_email(resume_text),
        "phone": extract_phone(resume_text),
        "skills": extract_skills(resume_text),
        "education": extract_education(resume_text),
        "experience": extract_experience(resume_text)
    }

    # ------------------------------
    # 3. Predict Job Category
    # ------------------------------
    prediction = predict_role(resume_text)

    # ------------------------------
    # 4. JD Matching (only if JD was provided)
    # ------------------------------
    jd_result = None

    jd_text = request.form.get("jd_text", "").strip()
    jd_file = request.files.get("jd_file")

    jd_data = None

    if jd_file and jd_file.filename != "":
        jd_path = os.path.join(UPLOAD_FOLDER, jd_file.filename)
        jd_file.save(jd_path)
        jd_data = parse_job_description(jd_path)

    elif jd_text != "":
        jd_data = {
            "job_title": extract_job_title(jd_text),
            "skills": extract_skills(jd_text),
            "experience": extract_experience(jd_text),
            "education": extract_education(jd_text),
            "text": jd_text
        }

    if jd_data is not None:
        resume_role = prediction["predicted_category"]
        jd_role = jd_data["job_title"]

        if jd_role != "Not Found":
            role_match = (
                resume_role.lower() in jd_role.lower()
                or jd_role.lower() in resume_role.lower()
            )
        else:
            role_match = False

        resume_skills = resume_info["skills"]
        resume_education = resume_info["education"]

        # education can be "Not Mentioned" (string) instead of a list
        if resume_education == "Not Mentioned":
            resume_education = []

        jd_education = jd_data["education"]
        if jd_education is None:
            jd_education = []

        jd_experience = jd_data["experience"] or "Not Mentioned"

        matched, missing, skill_score = match_skills(
            resume_skills,
            jd_data["skills"]
        )

        exp_match = match_experience(
            resume_info["experience"],
            jd_experience
        )

        edu_match = match_education(
            resume_education,
            jd_education
        )

        ats_score = calculate_ats_score(
            skill_score,
            exp_match,
            edu_match,
            role_match
        )

        jd_result = {
            "resume_role": resume_role,
            "jd_role": jd_role,
            "role_match": role_match,
            "matched_skills": matched,
            "missing_skills": missing,
            "skill_score": round(skill_score, 2),
            "experience_match": exp_match,
            "education_match": edu_match,
            "ats_score": ats_score
        }

    # ------------------------------
    # 5. Send Final Response
    # ------------------------------
    response = {
        "resume": resume_info,
        "prediction": prediction,
        "jd_match": jd_result
    }

    return jsonify(response)


# ==============================
# Run Server
# ==============================
print(app.url_map)
if __name__ == "__main__":
    app.run(debug=False, port=5001)
