import streamlit as st
import re
import pandas as pd
from utils import extract_text

SKILLS_DB = [
    "Python","Java","C++","C","OOP","DSA","SQL","NoSQL","JavaScript","TypeScript",
    "Machine Learning","Deep Learning","NLP","AI","Computer Vision","TensorFlow","PyTorch",
    "AWS","Azure","GCP","Cloud","Docker","Kubernetes","CI/CD","Linux",
    "React","Node.js","APIs","REST","GraphQL","HTML","CSS","Flask","Django",
    "Data Analysis","Big Data","Hadoop","Spark","Tableau","PowerBI","ETL","Data Visualization"
]

ROLE_SKILLS = {
    "Data Scientist": ["Python","SQL","Machine Learning","Deep Learning","NLP","Data Analysis"],
    "Software Engineer": ["Python","Java","C++","OOP","DSA","APIs"],
    "Machine Learning Engineer": ["Python","Machine Learning","Deep Learning","TensorFlow","PyTorch"],
    "Frontend Developer": ["HTML","CSS","JavaScript","React","APIs"],
    "Backend Developer": ["Python","Node.js","SQL","APIs","Cloud"],
    "DevOps Engineer": ["Docker","Kubernetes","CI/CD","AWS","Linux"]
}

ROLE_QUESTIONS = {
    "Software Engineer": [
        "Explain a challenging coding problem you solved.",
        "Describe a system or project you built.",
        "How do you ensure code quality and efficiency?"
    ],
    "Data Scientist": [
        "Explain your ML/AI project.",
        "How did you preprocess your dataset?",
        "What metrics did you use to evaluate your model?"
    ],
    "Machine Learning Engineer": [
        "How did you deploy an ML model in production?",
        "Explain a deep learning project you worked on.",
        "How do you handle overfitting in models?"
    ],
    "Frontend Developer": [
        "Explain how you implemented a responsive UI.",
        "What JavaScript frameworks have you used?",
        "How do you optimize web performance?"
    ],
    "Backend Developer": [
        "Describe a REST API you implemented.",
        "How did you design your database schema?",
        "Explain a challenging server-side problem you solved."
    ],
    "DevOps Engineer": [
        "Explain a CI/CD pipeline you built.",
        "How do you deploy and monitor applications?",
        "What tools do you use for automation?"
    ]
}

DEGREES = ["B.Tech", "M.Tech", "B.E", "M.E", "B.Sc", "M.Sc", "MBA"]
CERTIFICATIONS = ["AWS","Azure","GCP","Machine Learning","Deep Learning","Data Science"]

def extract_skills(resume_text):
    return [s for s in SKILLS_DB if re.search(rf"\b{re.escape(s)}\b", resume_text, re.IGNORECASE)]

def extract_experience(resume_text):
    matches = re.findall(r'(\d+)\+?\s*(?:years|yrs)', resume_text, re.IGNORECASE)
    years = [int(x) for x in matches]
    return max(years) if years else 0

def extract_education(resume_text):
    degrees = [d for d in DEGREES if d.lower() in resume_text.lower()]
    certs = [c for c in CERTIFICATIONS if c.lower() in resume_text.lower()]
    return degrees, certs

def compute_scores(found_skills, job_desc):
    job_skills = [s for s in SKILLS_DB if re.search(rf"\b{re.escape(s)}\b", job_desc, re.IGNORECASE)]
    matched = [s for s in found_skills if s in job_skills]
    missing = [s for s in job_skills if s not in found_skills]
    ats = int((len(matched)/len(job_skills))*100) if job_skills else 0
    match = min(100, ats + int(len(found_skills)/len(SKILLS_DB)*20))
    return ats, match, matched, missing

def compute_role_fit(found_skills, job_desc):
    role = None
    for r, kws in ROLE_SKILLS.items():
        if any(kw.lower() in job_desc.lower() for kw in kws):
            role = r
            break
    if not role:
        role = "Software Engineer"
    matched = [s for s in found_skills if s in ROLE_SKILLS.get(role,[])]
    fit = int((len(matched)/len(ROLE_SKILLS.get(role,[])))*100) if ROLE_SKILLS.get(role,[]) else 0
    return role, fit

def generate_suggestions(missing_skills):
    return [f"Learn/Improve {s}" for s in missing_skills] + ["Work on relevant projects to strengthen portfolio"]

def generate_interview_questions(role):
    return ROLE_QUESTIONS.get(role, ["Describe your key projects."])

st.set_page_config(page_title="SmartHire AI", layout="wide")
st.title("🚀 SmartHire AI – Resume Analyzer")
st.sidebar.title("About")
st.sidebar.info("Knowledge-based resume analyzer with visual insights")

uploaded_file = st.file_uploader("📄 Upload Resume (PDF)", type="pdf")
job_desc = st.text_area("📌 Paste Job Description")

if uploaded_file and job_desc:
    if st.button("Analyze Resume"):
        with st.spinner("Analyzing Resume..."):
            text = extract_text(uploaded_file).lower()
            skills = extract_skills(text)
            exp = extract_experience(text)
            degrees, certs = extract_education(text)
            ats, match, strengths, weaknesses = compute_scores(skills, job_desc)
            role, role_fit = compute_role_fit(skills, job_desc)
            suggestions = generate_suggestions(weaknesses)
            questions = generate_interview_questions(role)

            st.subheader("📊 Resume Overview")
            col1, col2 = st.columns(2)
            col1.metric("ATS Score", ats)
            col1.metric("Experience (Years)", exp)
            col1.metric("Role Fit %", f"{role_fit}%")
            col2.metric("Match Score", f"{match}%")
            col2.metric("Role", role)

            tabs = st.tabs(["Skills", "Education & Certifications", "Suggestions & Interview"])

            with tabs[0]:
                st.subheader("✅ Strengths")
                for s in strengths:
                    st.success(s)
                st.subheader("⚠️ Weaknesses")
                for w in weaknesses:
                    st.error(w)
                st.subheader("📊 Skill Coverage")
                df = pd.DataFrame({
                    "Skill": strengths + weaknesses,
                    "Status": ["Matched"]*len(strengths) + ["Missing"]*len(weaknesses)
                })
                st.bar_chart(df.groupby("Status").size())

            with tabs[1]:
                st.subheader("🎓 Education")
                for d in degrees:
                    st.write("- ", d)
                st.subheader("📜 Certifications")
                for c in certs:
                    st.write("- ", c)

            with tabs[2]:
                st.subheader("💡 Suggestions")
                for s in suggestions:
                    st.write("- ", s)
                st.subheader("🎯 Interview Questions")
                for q in questions:
                    st.write("- ", q)