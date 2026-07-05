import re
from pathlib import Path

from PyPDF2 import PdfReader
from docx import Document

from backend.hiremind.config_loader import load_config, load_yaml


class ResumeParser:
    def __init__(self):
        cfg = load_config()
        self.skills_data = load_yaml(cfg["paths"]["skills_dataset"])
        self.stopwords = set(load_yaml(cfg["paths"]["stopwords"]).get("words", []))
        self._build_skill_index()

    def _build_skill_index(self):
        self.skill_map = {}
        categories = self.skills_data.get("categories", {})
        for skills in categories.values():
            for skill in skills:
                self.skill_map[skill.lower()] = skill
        for alias, canonical in self.skills_data.get("aliases", {}).items():
            self.skill_map[alias.lower()] = canonical

    def extract_text(self, file_path):
        path = Path(file_path)
        ext = path.suffix.lower()
        if ext == ".pdf":
            return self._parse_pdf(path)
        if ext == ".docx":
            return self._parse_docx(path)
        return ""

    def _parse_pdf(self, path):
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    def _parse_docx(self, path):
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)

    def extract_skills(self, text):
        if not text:
            return []
        text_lower = text.lower()
        found = set()
        for key, canonical in self.skill_map.items():
            pattern = r"\b" + re.escape(key) + r"\b"
            if re.search(pattern, text_lower):
                found.add(canonical)
        return sorted(found)

    def parse_file(self, file_path):
        text = self.extract_text(file_path)
        skills = self.extract_skills(text)
        return {"text": text, "skills": skills}
