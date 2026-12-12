import argparse
import json
import random
from faker import Faker

SYSTEM_PROMPT = (
    "You extract structured data from a CV. Reply with JSON only, using exactly "
    "these keys: full_name, current_title, location, years_experience, skills, "
    "education, languages. Use null for a missing value and [] for a missing list. "
    "Never invent information that is not in the CV."
)

TITLES = {
    "en": ["Software Developer", "Data Analyst", "Data Scientist", "ML Engineer",
           "AI Engineer", "Backend Developer", "Full Stack Developer", "DevOps Engineer",
           "Data Engineer", "QA Engineer"],
    "it": ["Sviluppatore Software", "Data Analyst", "Data Scientist", "ML Engineer",
           "AI Engineer", "Sviluppatore Backend", "Sviluppatore Full Stack", "DevOps Engineer",
           "Data Engineer", "Tester Software"],
}

SKILLS = ["Python", "SQL", "Java", "JavaScript", "TypeScript", "C#", "Go", "Docker",
          "Kubernetes", "AWS", "Azure", "GCP", "FastAPI", "Django", "Flask", "React",
          "PostgreSQL", "MongoDB", "Pandas", "NumPy", "scikit-learn", "PyTorch",
          "TensorFlow", "LangChain", "LangGraph", "RAG", "Spark", "Airflow", "Git",
          "Linux", "Terraform", "MLflow", "Power BI", "Tableau", "Excel"]

DEGREES = {
    "en": ["BSc in Computer Science", "MSc in Computer Science", "MSc in Data Science",
           "BSc in Mathematics", "MSc in Artificial Intelligence", "BEng in Computer Engineering",
           "MSc in Statistics"],
    "it": ["Laurea Triennale in Informatica", "Laurea Magistrale in Informatica",
           "Laurea Magistrale in Data Science", "Laurea Triennale in Matematica",
           "Laurea Magistrale in Intelligenza Artificiale",
           "Laurea in Ingegneria Informatica", "Laurea Magistrale in Statistica"],
}

UNIVERSITIES = ["Università di Bari Aldo Moro", "Politecnico di Milano", "Università di Bologna",
                "Sapienza Università di Roma", "Università di Padova", "Politecnico di Torino",
                "Università di Napoli Federico II", "University of Manchester",
                "Technical University of Munich", "Universidad de Madrid"]

CITIES = ["Bari", "Milano", "Roma", "Torino", "Bologna", "Napoli", "Firenze", "Padova",
          "Lecce", "Verona", "London", "Berlin"]

LANGS = {
    "en": {"Italian": "Italian", "English": "English", "French": "French",
           "Spanish": "Spanish", "German": "German"},
    "it": {"Italian": "Italiano", "English": "Inglese", "French": "Francese",
           "Spanish": "Spagnolo", "German": "Tedesco"},
}
LEVELS = ["A2", "B1", "B2", "C1", "C2", "native"]
LEVEL_TEXT = {"en": {"native": "native"}, "it": {"native": "madrelingua"}}