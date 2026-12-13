
"""
Synthetic CV -> JSON dataset for QLoRA fine-tuning.

- No API calls, no real people: every CV and its JSON label are generated
  together, so the labels are correct by construction.
- Italian and English CVs, 8 different layouts, some fields missing on purpose.
- Output: train.jsonl and test.jsonl in chat format ("messages"), ready for
  Unsloth / TRL SFTTrainer.

Usage (Colab or local):
    pip install faker
    python make_dataset.py --n 300 --test 50 --seed 42
"""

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

def render_cv(p, rng):
    """Write the CV text in one of 8 layouts."""
    lang = p["lang"]
    years = p["years"]
    loc = p["location"] if p["has_location"] else None
    edu = (f"{p['degree_shown']} - {p['university']} ({p['grad_year']})"
           if p["has_education"] else None)
    langs = langs_line(p) if p["has_languages"] else None
    skills_comma = ", ".join(p["skills"])
    skills_bullets = "\n".join(f"- {s}" for s in p["skills"])

    if lang == "en":
        yrs = (f"{years} years of experience" if years != 1 else "1 year of experience")
        layouts = [
            lambda: "\n".join(x for x in [
                p["full_name"].upper(), p["title_shown"],
                f"Location: {loc}" if loc else None, f"Email: {p['email']}", "",
                f"SUMMARY\n{p['title_shown']} with {yrs}." if p["has_years"] else "SUMMARY\nMotivated professional.",
                f"\nSKILLS\n{skills_bullets}",
                f"\nEDUCATION\n{edu}" if edu else None,
                f"\nLANGUAGES\n{langs}" if langs else None] if x is not None),
            lambda: (f"{p['full_name']} | {p['title_shown']}" + (f" | {loc}" if loc else "")
                     + f"\n{p['email']}\n\n"
                     + (f"I have {yrs} working as a {p['title_shown']}. " if p["has_years"] else "")
                     + f"My main tools are {skills_comma}."
                     + (f"\nI studied {p['degree_shown']} at {p['university']}, graduating in {p['grad_year']}." if edu else "")
                     + (f"\nLanguages: {langs}." if langs else "")),
            lambda: "\n".join(x for x in [
                f"Name: {p['full_name']}", f"Role: {p['title_shown']}",
                f"City: {loc}" if loc else None,
                f"Experience: {years} years" if p["has_years"] else None,
                f"Tech stack: {skills_comma}",
                f"Degree: {edu}" if edu else None,
                f"Spoken languages: {langs}" if langs else None] if x is not None),
            lambda: (f"# {p['full_name']}\n**{p['title_shown']}**" + (f" — {loc}" if loc else "")
                     + "\n\n## Profile\n"
                     + (f"{yrs} in the field. " if p["has_years"] else "Experienced professional. ")
                     + f"\n\n## Technical skills\n{skills_comma}"
                     + (f"\n\n## Education\n{edu}" if edu else "")
                     + (f"\n\n## Languages\n{langs}" if langs else "")),
        ]
    else:
        yrs = (f"{years} anni di esperienza" if years != 1 else "1 anno di esperienza")
        layouts = [
            lambda: "\n".join(x for x in [
                p["full_name"].upper(), p["title_shown"],
                f"Residenza: {loc}" if loc else None, f"Email: {p['email']}", "",
                f"PROFILO\n{p['title_shown']} con {yrs}." if p["has_years"] else "PROFILO\nProfessionista motivato.",
                f"\nCOMPETENZE\n{skills_bullets}",
                f"\nFORMAZIONE\n{edu}" if edu else None,
                f"\nLINGUE\n{langs}" if langs else None] if x is not None),
            lambda: (f"{p['full_name']} – {p['title_shown']}" + (f" – {loc}" if loc else "")
                     + f"\n{p['email']}\n\n"
                     + (f"Ho {yrs} come {p['title_shown']}. " if p["has_years"] else "")
                     + f"Lavoro soprattutto con {skills_comma}."
                     + (f"\nHo conseguito la {p['degree_shown']} presso {p['university']} nel {p['grad_year']}." if edu else "")
                     + (f"\nLingue: {langs}." if langs else "")),
            lambda: "\n".join(x for x in [
                f"Nome: {p['full_name']}", f"Ruolo: {p['title_shown']}",
                f"Città: {loc}" if loc else None,
                f"Esperienza: {years} anni" if p["has_years"] else None,
                f"Competenze tecniche: {skills_comma}",
                f"Titolo di studio: {edu}" if edu else None,
                f"Lingue conosciute: {langs}" if langs else None] if x is not None),
            lambda: (f"# {p['full_name']}\n**{p['title_shown']}**" + (f" — {loc}" if loc else "")
                     + "\n\n## Chi sono\n"
                     + (f"{yrs} nel settore. " if p["has_years"] else "Professionista con esperienza. ")
                     + f"\n\n## Competenze\n{skills_comma}"
                     + (f"\n\n## Formazione\n{edu}" if edu else "")
                     + (f"\n\n## Lingue\n{langs}" if langs else "")),
        ]
    return rng.choice(layouts)()

def make_label(p):
    """ Return the structured data for a person as a dictionary, with null or [] for missing values."""
    return {
        "full_name": p["full_name"],
        "current_title": p["title_en"],
        "location": p["location"] if p["has_location"] else None,
        "years_experience": p["years"] if p["has_years"] else None,
        "skills": p["skills"],
        "education": ({"degree": p["degree_en"], "institution": p["university"], "year": p["grad_year"]} if p["has_education"] else None),
        "languages": (p["languages"] if p["has_languages"] else []),
    }

def to_chat(cv_text, label):
    """Return a list of messages for the chat model, with system prompt and user message."""
    return {"messages": [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": cv_text},
        {"role": "assistant", "content": json.dumps(label, ensure_ascii=False)},
    ]
}

def main():
    parser = argparse.ArgumentParser(description="Generate a dataset of CVs and structured labels.")
    parser.add_argument("--n", type=int, default=300, help="Number of CVs to generate")
    parser.add_argument("--test", type=int, default=50, help="Number of CVs to generate for the test set")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    fake_en = Faker('en_GB')
    fake_it = Faker('it_IT')
    Faker.seed(args.seed)

    rows = []
    for _ in range(args.n):
        p = make_person(fake_en, fake_it, rng)
        rows.append(to_chat(render_cv(p, rng), make_label(p)))
    rng.shuffle(rows) # Shuffle the rows to ensure randomness

    # Split into train and test sets
    train, test = rows[args.test:], rows[:args.test]
    for name, data in [("train.jsonl", train), ("test.jsonl", test)]:
        with open(name, "w", encoding="utf-8") as f:
            for row in data:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Generated {len(train)} training samples and {len(test)} test samples")

if __name__ == "__main__":
    main()