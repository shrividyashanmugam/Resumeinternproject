from backend.hiremind.config_loader import load_config, load_yaml
from backend.hiremind.services.resume_parser import ResumeParser


class SkillAnalyzer:
    def __init__(self):
        self.cfg = load_config()
        self.learning = load_yaml(self.cfg["paths"]["learning_resources"])
        self.parser = ResumeParser()

    def analyze_gap(self, resume_skills, job_skills):
        resume_set = {s.lower() for s in resume_skills}
        job_set = {s.lower() for s in job_skills}
        canonical_job = {s.lower(): s for s in job_skills}
        canonical_resume = {s.lower(): s for s in resume_skills}

        found = [canonical_resume[s] for s in resume_set & job_set]
        missing = [canonical_job[s] for s in job_set - resume_set]

        all_skills = set()
        for skills in self.parser.skills_data.get("categories", {}).values():
            all_skills.update(s.lower() for s in skills)
        recommended = []
        for s in job_set:
            if s not in resume_set:
                for cat_skills in self.parser.skills_data.get("categories", {}).values():
                    for sk in cat_skills:
                        if sk.lower() not in job_set and sk.lower() not in resume_set:
                            if len(recommended) < 5:
                                recommended.append(sk)

        match_pct = round(len(found) / len(job_set) * 100, 1) if job_set else 0

        learning_suggestions = []
        resources = self.learning.get("resources", {})
        default = self.learning.get("default_resource", {})
        for skill in missing[:8]:
            res = resources.get(skill, default)
            learning_suggestions.append({
                "skill": skill,
                "course": res.get("course", "Online Course"),
                "platform": res.get("platform", "Coursera"),
                "url": res.get("url", "#"),
            })

        return {
            "skills_found": found,
            "missing_skills": missing,
            "recommended_skills": recommended[:5],
            "match_percentage": match_pct,
            "learning_suggestions": learning_suggestions,
        }
