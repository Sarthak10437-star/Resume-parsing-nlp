"""Resume parsing with basic NLP: text cleaning, section segmentation,
rule-based entity extraction, n-gram skill matching and TF-IDF similarity."""
import re
import sys

import pdfplumber
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = [
    "python", "java", "c", "c++", "c#", "javascript", "html", "css", "sql", "r",
    "react", "node.js", "django", "flask", "mysql", "mongodb", "git", "linux",
    "docker", "aws", "azure", "machine learning", "deep learning", "nlp",
    "data analysis", "data structures", "tensorflow", "pytorch", "scikit-learn",
    "pandas", "numpy", "excel", "power bi", "tableau", "communication",
    "teamwork", "leadership", "problem solving",
]

SECTIONS = {
    "education": ["education", "academic qualifications", "academics"],
    "skills": ["skills", "technical skills", "key skills"],
    "experience": ["experience", "work experience", "internships", "internship"],
    "projects": ["projects", "academic projects"],
    "other": ["certifications", "achievements", "summary", "objective", "hobbies", "languages"],
}


def read_file(source, filename):
    """Return the plain text of a PDF, DOCX or TXT file (path or file object)."""
    name = filename.lower()
    if name.endswith(".pdf"):
        with pdfplumber.open(source) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    if name.endswith(".docx"):
        doc = Document(source)
        cells = [c.text for t in doc.tables for r in t.rows for c in r.cells]
        return "\n".join([p.text for p in doc.paragraphs] + cells)
    if name.endswith(".txt"):
        if hasattr(source, "read"):
            return source.read().decode("utf-8", errors="ignore")
        with open(source, encoding="utf-8", errors="ignore") as f:
            return f.read()
    raise ValueError("Please use a PDF, DOCX or TXT file.")


def split_sections(text):
    sections, current = {}, None
    for line in text.splitlines():
        line = line.strip()
        heading = line.lower().rstrip(":")
        match = next((k for k, names in SECTIONS.items() if heading in names), None)
        if match:
            current = match
            sections.setdefault(current, [])
        elif current and line:
            sections[current].append(line)
    return sections


def extract_name(text):
    # Heuristic: first short line made only of alphabetic words
    for line in text.splitlines()[:8]:
        words = line.strip().split()
        if 2 <= len(words) <= 4 and all(re.fullmatch(r"[A-Za-z][A-Za-z.'-]*", w) for w in words):
            if words[0].lower() not in ("curriculum", "resume"):
                return line.strip().title()
    return "Not found"


def first_match(pattern, text):
    m = re.search(pattern, text)
    return m.group().strip() if m else "Not found"


def extract_skills(text):
    low = " ".join(text.lower().split())
    # Boundaries treat + and # as part of a word, so "c" does not match "c++"
    return [s for s in SKILLS
            if re.search(r"(?<![\w+#])" + re.escape(s) + r"(?![\w+#]|\.\w)", low)]


def parse_resume(text):
    sections = split_sections(text)
    return {
        "Name": extract_name(text),
        "Email": first_match(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", text),
        "Phone": first_match(r"(?<!\d)(\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)", text),
        "Skills": extract_skills(text),
        "Education": sections.get("education", []),
        "Experience": sections.get("experience", []),
        "Projects": sections.get("projects", []),
    }


def match_job(resume_text, job_text):
    matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform(
        [resume_text, job_text])
    similarity = float(cosine_similarity(matrix[0], matrix[1])[0, 0])
    needed = extract_skills(job_text)
    have = set(extract_skills(resume_text))
    matched = [s for s in needed if s in have]
    return {
        "Text similarity (%)": round(similarity * 100, 1),
        "Skill match (%)": round(100 * len(matched) / len(needed), 1) if needed else 0.0,
        "Matched skills": matched,
        "Missing skills": [s for s in needed if s not in have],
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python resume_parser.py resume.pdf [job.txt]")
    resume = read_file(sys.argv[1], sys.argv[1])
    result = parse_resume(resume)
    if len(sys.argv) > 2:
        result.update(match_job(resume, read_file(sys.argv[2], sys.argv[2])))
    for key, value in result.items():
        print(f"{key}: {value}")
