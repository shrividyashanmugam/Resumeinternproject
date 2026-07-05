import json
import re

from backend.hiremind.config_loader import load_config, load_yaml
from backend.hiremind.services.resume_parser import ResumeParser


class ATSEngine:
    def __init__(self):
        self.cfg = load_config()["ai"]["ats"]
        self.skills_data = load_yaml(load_config()["paths"]["skills_dataset"])
        self.parser = ResumeParser()
        self.job_keywords = self.skills_data.get("job_keywords", {})

    def _normalize_tokens(self, text):
        text = text.lower()
        text = re.sub(r"[^\w\s+#./-]", " ", text)
        return set(w for w in text.split() if len(w) > 2)

    def _extract_jd_skills(self, job_description, required_skills=None):
        skills = set(required_skills or [])
        text_skills = self.parser.extract_skills(job_description)
        skills.update(text_skills)
        for group in self.job_keywords.values():
            for kw in group:
                if kw.lower() in job_description.lower():
                    skills.add(kw.title() if kw.islower() else kw)
        return list(skills)

    def _keyword_match_score(self, resume_text, required_terms):
        if not required_terms:
            return 50.0
        resume_lower = resume_text.lower()
        matched = []
        missing = []
        for term in required_terms:
            t = term.lower()
            if t in resume_lower or re.search(r"\b" + re.escape(t) + r"\b", resume_lower):
                matched.append(term)
            else:
                missing.append(term)
        score = (len(matched) / len(required_terms)) * 100
        return score, matched, missing

    def _format_score(self, resume_text):
        score = 70.0
        if resume_text and len(resume_text) > 500:
            score += 10
        if re.search(r"(education|experience|skills|projects)", resume_text, re.I):
            score += 10
        if re.search(r"[@\w]+\.\w+", resume_text):
            score += 5
        return min(score, 98.0)

    def _experience_score(self, resume_text, job_description):
        exp_patterns = [r"\d+\+?\s*years?", r"experience", r"worked", r"developed", r"led"]
        hits = sum(1 for p in exp_patterns if re.search(p, resume_text + job_description, re.I))
        return min(60 + hits * 8, 95.0)

    def analyze(self, resume_text, job_description, required_skills=None, resume_skills=None):
        jd_skills = self._extract_jd_skills(job_description, required_skills)
        all_required = list(set(jd_skills + (required_skills or [])))
        resume_skills = resume_skills or self.parser.extract_skills(resume_text)

        kw_score, matched_kw, missing_kw = self._keyword_match_score(
            resume_text + " " + " ".join(resume_skills), all_required
        )
        format_score = self._format_score(resume_text)
        exp_score = self._experience_score(resume_text, job_description)

        resume_skill_set = {s.lower() for s in resume_skills}
        required_set = {s.lower() for s in all_required}
        if required_set:
            skill_overlap = len(resume_skill_set & required_set) / len(required_set) * 100
        else:
            skill_overlap = 50.0
        matched_skills = [s for s in all_required if s.lower() in resume_skill_set]
        missing_skills = [s for s in all_required if s.lower() not in resume_skill_set]

        w = self.cfg
        ats_score = (
            kw_score * w["keyword_weight"]
            + format_score * w["format_weight"]
            + exp_score * w["experience_weight"]
            + skill_overlap * w["skills_weight"]
        )
        ats_score = round(min(max(ats_score, w["min_score"]), w["max_score"]), 1)
        skill_fit = round(skill_overlap, 1)

        strengths = []
        weaknesses = []
        recommendations = []

        if matched_skills:
            strengths.append(f"Strong match on: {', '.join(matched_skills[:5])}")
        if format_score >= 85:
            strengths.append("Resume format is ATS-friendly with clear sections")
        if missing_skills:
            weaknesses.append(f"Missing key skills: {', '.join(missing_skills[:5])}")
        if kw_score < 70:
            weaknesses.append("Job description keywords are underrepresented in resume")
        if missing_skills:
            recommendations.append(f"Add {missing_skills[0]} to your skills and project descriptions")
        if len(missing_skills) > 1:
            recommendations.append(f"Highlight experience with {', '.join(missing_skills[1:3])}")
        recommendations.append("Tailor your resume summary to mirror the job description language")

        return {
            "ats_score": ats_score,
            "skill_fit_score": skill_fit,
            "keyword_score": round(kw_score, 1),
            "format_score": round(format_score, 1),
            "experience_score": round(exp_score, 1),
            "skills_score": round(skill_overlap, 1),
            "matched_keywords": matched_kw,
            "missing_keywords": missing_kw,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recommendations,
        }
