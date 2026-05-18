"""Core analysis functions for the Career Intelligence System."""


def _normalize_skill_list(value):
    """Convert a comma-separated string or list into a lowercase skill set."""
    if isinstance(value, str):
        return {skill.strip().lower() for skill in value.split(",") if skill.strip()}
    if isinstance(value, list):
        return {str(skill).strip().lower() for skill in value if str(skill).strip()}
    return set()


def _normalize_experience(value):
    """Map dataset and UI experience values to Level-1, Level-2, Level-3."""
    text = str(value).lower().strip()
    if "entry" in text or "fresher" in text or "junior" in text:
        return "Level-1"
    if "mid" in text:
        return "Level-2"
    if "senior" in text:
        return "Level-3"
    if text in {"level-1", "level-2", "level-3"}:
        return text
    return "Level-1"


def extract_all_skills(df):
    df.columns = df.columns.str.lower().str.strip()

    if "required skills" in df.columns:
        df.rename(columns={"required skills": "skills"}, inplace=True)

    if "skills" not in df.columns:
        raise ValueError("Dataset must contain a 'skills' column.")

    all_skills = []
    for skills in df["skills"]:
        all_skills.extend(sorted(_normalize_skill_list(skills)))

    return all_skills


def get_skill_frequency(skills_list):
    freq = {}
    for skill in skills_list:
        freq[skill] = freq.get(skill, 0) + 1
    return dict(sorted(freq.items(), key=lambda x: x[1], reverse=True))


def get_top_skills(skill_freq, n=10):
    return list(skill_freq.items())[:n]


def calculate_match(user_skills, all_skills):
    user_skills = {s.lower().strip() for s in user_skills if s}
    all_skills = {s.lower().strip() for s in all_skills if s}

    if not user_skills:
        return 0

    matched = user_skills.intersection(all_skills)
    return round((len(matched) / len(user_skills)) * 100, 2)


def find_missing_skills(user_skills, top_skills):
    user_skills = {s.lower().strip() for s in user_skills if s}
    return [skill for skill, _ in top_skills if skill not in user_skills]


def recommend_skills(missing_skills, skill_freq):
    sorted_skills = sorted(missing_skills, key=lambda s: skill_freq.get(s, 0), reverse=True)
    return [f"Learning {skill.title()} can increase job opportunities" for skill in sorted_skills[:3]]


def generate_insights(skill_freq):
    if not skill_freq:
        return ["No insights available"]

    skills = list(skill_freq.items())
    max_count = skills[0][1]
    insights = []

    for skill, count in skills[:5]:
        percent = round((count / max_count) * 100) if max_count else 0
        insights.append(f"{skill.title()} demand ~ {percent}%")

    return insights


def generate_recommendations(user_skills, jobs_df):
    """Generate job-specific skill gap recommendations."""
    if jobs_df is None or jobs_df.empty:
        return []

    if "job title" not in jobs_df.columns or "skills" not in jobs_df.columns:
        return []

    normalized_user_skills = {skill.lower().strip() for skill in user_skills if skill}
    if not normalized_user_skills:
        return []

    scored_recommendations = []

    for _, row in jobs_df.iterrows():
        job_title = str(row.get("job title", "")).strip()
        job_skills = _normalize_skill_list(row.get("skills", []))

        if not job_title or not job_skills:
            continue

        matched_skills = normalized_user_skills.intersection(job_skills)
        missing_skills = job_skills.difference(normalized_user_skills)

        if matched_skills and missing_skills:
            scored_recommendations.append(
                {
                    "title": job_title,
                    "missing": sorted(missing_skills),
                    "matched_count": len(matched_skills),
                }
            )

    scored_recommendations.sort(key=lambda item: item["matched_count"], reverse=True)

    recommendations = []
    for item in scored_recommendations[:3]:
        missing_text = ", ".join(skill.title() for skill in item["missing"])
        recommendations.append(f"For {item['title']}, learn {missing_text} to qualify.")

    return recommendations


def recommend_jobs(user_skills, df, experience_level):
    if df is None or df.empty:
        return []

    df = df.copy()
    df.columns = df.columns.str.lower().str.strip()

    if "required skills" in df.columns:
        df.rename(columns={"required skills": "skills"}, inplace=True)
    if "experience level" in df.columns and "experience" not in df.columns:
        df["experience"] = df["experience level"]

    if "job title" not in df.columns or "skills" not in df.columns or "experience" not in df.columns:
        return []

    normalized_user_skills = _normalize_skill_list(user_skills)
    selected_experience = _normalize_experience(experience_level or "")

    def score_job(row):
        job_skills = _normalize_skill_list(row.get("skills", []))
        matched_skills = [
            user_skill
            for user_skill in normalized_user_skills
            if any(user_skill in job_skill for job_skill in job_skills)
        ]
        total_job_skills = len(job_skills) or 1
        skill_match_pct = (len(matched_skills) / total_job_skills) * 100
        title_bonus = 10 if any(skill in str(row.get("job title", "")).lower() for skill in normalized_user_skills) else 0
        return skill_match_pct + title_bonus

    strict_matches = []
    for _, row in df.iterrows():
        row_experience = _normalize_experience(row.get("experience", ""))
        if row_experience != selected_experience:
            continue

        job_skills = _normalize_skill_list(row.get("skills", []))
        matched_count = sum(
            1
            for job_skill in job_skills
            if any(user_skill in job_skill for user_skill in normalized_user_skills)
        )

        if matched_count >= 1:
            strict_matches.append(
                {
                    "title": row.get("job title", ""),
                    "link": row.get("link", ""),
                    "score": score_job(row),
                }
            )

    if not strict_matches:
        fallback_matches = []
        level_rank = {"Level-1": 1, "Level-2": 2, "Level-3": 3}
        selected_rank = level_rank.get(selected_experience, 1)

        for _, row in df.iterrows():
            row_experience = _normalize_experience(row.get("experience", ""))
            row_rank = level_rank.get(row_experience, 1)
            closeness = 3 - abs(row_rank - selected_rank)
            if closeness <= 0:
                continue

            fallback_matches.append(
                {
                    "title": row.get("job title", ""),
                    "link": row.get("link", ""),
                    "score": (closeness * 100) + score_job(row),
                }
            )

        fallback_matches.sort(key=lambda job: job["score"], reverse=True)
        return [{"title": job["title"], "link": job["link"]} for job in fallback_matches[:5]]

    strict_matches.sort(key=lambda job: job["score"], reverse=True)
    return [{"title": job["title"], "link": job["link"]} for job in strict_matches[:5]]
