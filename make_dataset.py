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
