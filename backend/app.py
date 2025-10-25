import os, tempfile, json
from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from db import SessionLocal, engine
from models import Base, User, Job, Resume, Application
from embedding import get_embedding, cosine_similarity
from resume_parser import parse_pdf, parse_docx, extract_skills
from werkzeug.utils import secure_filename
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv
from passlib.hash import bcrypt

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "super-secret-jwt")
app.config["UPLOAD_FOLDER"] = os.getenv("UPLOAD_FOLDER", "./uploads")
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# Enable JWT and CORS
jwt = JWTManager(app)
CORS(app)

# Create database schema
Base.metadata.create_all(bind=engine)

ALLOWED_EXT = {"pdf", "docx"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


# ---------------------------
# Default route (Homepage)
# ---------------------------
@app.route("/")
def home():
    return {
        "message": "🚀 Job Portal Backend is running!",
        "endpoints": [
            "/auth/register",
            "/auth/login",
            "/jobs",
            "/resume/upload",
            "/jobs/recommend/<user_id>",
            "/candidates/match/<job_id>",
            "/apply/<job_id>"
        ]
    }


# ---------------------------
# Authentication
# ---------------------------
@app.route("/auth/register", methods=["POST"])
def register():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "candidate")

    db = SessionLocal()
    user = User(name=name, email=email, password_hash=bcrypt.hash(password), role=role)
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        return jsonify({"error": "email already exists"}), 400

    token = create_access_token(identity={"id": user.id, "email": user.email, "role": user.role})
    return jsonify({"access_token": token, "user": {"id": user.id, "email": user.email, "name": user.name, "role": user.role}})


@app.route("/auth/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    db = SessionLocal()
    user = db.query(User).filter_by(email=email).first()
    if not user or not bcrypt.verify(password, user.password_hash):
        return jsonify({"error": "invalid credentials"}), 401

    token = create_access_token(identity={"id": user.id, "email": user.email, "role": user.role})
    return jsonify({"access_token": token, "user": {"id": user.id, "email": user.email, "name": user.name, "role": user.role}})


# ---------------------------
# Job Management
# ---------------------------
@app.route("/jobs", methods=["POST"])
@jwt_required()
def create_job():
    identity = get_jwt_identity()
    if identity["role"] != "recruiter":
        return jsonify({"error": "only recruiters can create jobs"}), 403

    data = request.json
    title = data.get("title")
    description = data.get("description")
    skills = data.get("skills", "")

    text_for_embedding = f"{title}\n{description}\nSkills: {skills}"
    embedding = get_embedding(text_for_embedding)

    db = SessionLocal()
    job = Job(title=title, description=description, skills=skills, recruiter_id=identity["id"], embedding=embedding)
    db.add(job)
    db.commit()
    db.refresh(job)
    return jsonify({"job_id": job.id})


@app.route("/jobs", methods=["GET"])
def list_jobs():
    db = SessionLocal()
    jobs = db.query(Job).all()
    out = [{"id": j.id, "title": j.title, "description": j.description, "skills": j.skills} for j in jobs]
    return jsonify(out)


# ---------------------------
# Resume Upload
# ---------------------------
@app.route("/resume/upload", methods=["POST"])
@jwt_required()
def upload_resume():
    identity = get_jwt_identity()
    if identity["role"] != "candidate":
        return jsonify({"error": "only candidates may upload resumes"}), 403

    if "file" not in request.files:
        return jsonify({"error": "file required"}), 400

    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "no filename"}), 400
    if not allowed_file(f.filename):
        return jsonify({"error": "only pdf/docx allowed"}), 400

    filename = secure_filename(f.filename)
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    f.save(save_path)

    if filename.lower().endswith(".pdf"):
        text = parse_pdf(save_path)
    else:
        text = parse_docx(save_path)

    skills = extract_skills(text)
    embedding = get_embedding(text[:2000])  # limit for long resumes

    db = SessionLocal()
    resume = Resume(user_id=identity["id"], filename=filename, resume_text=text, skills=skills, embedding=embedding)
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return jsonify({"resume_id": resume.id, "skills": skills})


# ---------------------------
# Recommendations
# ---------------------------
@app.route("/jobs/recommend/<int:user_id>", methods=["GET"])
def recommend_jobs(user_id):
    db = SessionLocal()
    resume = db.query(Resume).filter_by(user_id=user_id).order_by(Resume.uploaded_at.desc()).first()
    if not resume or not resume.embedding:
        return jsonify({"error": "no resume/embedding found"}), 404

    jobs = db.query(Job).all()
    scored = []
    for j in jobs:
        if not j.embedding:
            continue
        score = cosine_similarity(resume.embedding, j.embedding)
        scored.append({"job_id": j.id, "title": j.title, "score": score, "description": j.description})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return jsonify(scored[:10])


@app.route("/candidates/match/<int:job_id>", methods=["GET"])
@jwt_required()
def match_candidates(job_id):
    identity = get_jwt_identity()
    db = SessionLocal()
    job = db.query(Job).filter_by(id=job_id).first()
    if not job:
        return jsonify({"error": "job not found"}), 404

    if identity["role"] != "admin" and job.recruiter_id != identity["id"]:
        return jsonify({"error": "not allowed"}), 403

    resumes = db.query(Resume).all()
    results = []
    for r in resumes:
        if not r.embedding:
            continue
        score = cosine_similarity(job.embedding, r.embedding)
        results.append({"resume_id": r.id, "user_id": r.user_id, "score": score, "skills": r.skills})

    results.sort(key=lambda x: x["score"], reverse=True)
    return jsonify(results[:50])


# ---------------------------
# Job Application
# ---------------------------
@app.route("/apply/<int:job_id>", methods=["POST"])
@jwt_required()
def apply_job(job_id):
    identity = get_jwt_identity()
    db = SessionLocal()
    job = db.query(Job).filter_by(id=job_id).first()
    if not job:
        return jsonify({"error": "job not found"}), 404

    appn = Application(user_id=identity["id"], job_id=job_id)
    db.add(appn)
    db.commit()
    db.refresh(appn)
    return jsonify({"application_id": appn.id})


# ---------------------------
# Run Flask
# ---------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
