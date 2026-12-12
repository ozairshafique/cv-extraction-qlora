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

def make_person(fake_en, fake_it, rng):
    lang = rng.choice(["en", "it"])
    fake = fake_it if lang == "it" else fake_en
    idx = rng.randrange(len(TITLES["en"]))
    n_skills = rng.randint(3, 9)
    deg_idx = rng.randrange(len(DEGREES["en"]))

    person = {
        "lang": lang,
        "full_name": fake.name(),
        "title_en": TITLES["en"][idx],
        "title_shown": TITLES[lang][idx],
        "location": rng.choice(CITIES),
        "years": rng.randint(0, 15),
        "skills": rng.sample(SKILLS, n_skills),
        "degree_en": DEGREES["en"][deg_idx],
        "degree_shown": DEGREES[lang][deg_idx],
        "university": rng.choice(UNIVERSITIES),
        "grad_year": rng.randint(2005, 2025),
        "languages": [],
        "email": fake.email(),
    }
    for l in rng.sample(list(LANGS["en"]), rng.randint(1, 3)):
        person["languages"].append({"language": l, "level": rng.choice(LEVELS)})

    # Some CVs miss fields on purpose, so the model learns to output null / [].
    person["has_location"] = rng.random() > 0.15
    person["has_years"] = rng.random() > 0.15
    person["has_education"] = rng.random() > 0.10
    person["has_languages"] = rng.random() > 0.20
    return person

def level_text(level, lang):
    return LEVEL_TEXT[lang].get(level, level)


def langs_line(p):
    lang = p["lang"]
    return ", ".join(f"{LANGS[lang][x['language']]} ({level_text(x['level'], lang)})"
                     for x in p["languages"])
