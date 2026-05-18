"""Flask web application for the Career Intelligence System."""

from pathlib import Path

from flask import Flask, render_template, request

from analyzer import (
    extract_all_skills,
    generate_recommendations,
    get_skill_frequency,
    get_top_skills,
    recommend_jobs,
)
from scraper import scrape_jobs
from utils import clean_skills, load_dataset, preprocess_data
from visualization import plot_top_skills


app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "data" / "jobs.csv"


def calculate_score(job, user_skills):
    """Score a job by how many user skills appear in the job title."""
    title = str(job.get("title", "")).lower()
    experience_bonus = int(job.get("experience_bonus", 0))
    return sum(1 for skill in user_skills if skill in title) + experience_bonus


def load_analysis_data():
    """
    Load and preprocess the dataset once for the web app.

    Returns:
        tuple: (dataframe, all_skills, skill_freq, top_skills)
    """
    df = load_dataset(DATASET_PATH)
    df = preprocess_data(df)
    all_skills = extract_all_skills(df)
    skill_freq = get_skill_frequency(all_skills)
    top_skills = get_top_skills(skill_freq, n=10)
    total_skill_mentions = sum(skill_freq.values()) or 1
    top_skill_cards = [
        {
            "skill": skill,
            "frequency": frequency,
            "percentage": round((frequency / total_skill_mentions) * 100, 1),
        }
        for skill, frequency in top_skills
    ]
    top_skills_img = plot_top_skills(top_skills)
    return df, all_skills, skill_freq, top_skills, top_skill_cards, top_skills_img


try:
    DF, ALL_SKILLS, SKILL_FREQUENCY, TOP_SKILLS, TOP_SKILL_CARDS, TOP_SKILLS_IMG = load_analysis_data()
    DATA_ERROR = None
except Exception as exc:
    DF = None
    ALL_SKILLS = []
    SKILL_FREQUENCY = {}
    TOP_SKILLS = []
    TOP_SKILL_CARDS = []
    TOP_SKILLS_IMG = None
    DATA_ERROR = str(exc)


@app.route("/", methods=["GET", "POST"])
def index():
    """Render the form and show career insights after submission."""
    df = DF
    result = {
        "user_input": "",
        "experience": "",
        "jobs": [],
        "live_jobs": [],
        "job_recommendations": [],
        "top_skills": TOP_SKILLS,
        "top_skill_cards": TOP_SKILL_CARDS,
        "top_skills_img": TOP_SKILLS_IMG,
        "error": DATA_ERROR,
    }

    if request.method == "POST" and not DATA_ERROR:
        user_input = request.form.get("skills", "").strip()
        experience = request.form.get("experience")
        result["user_input"] = user_input
        result["experience"] = experience or ""

        try:
            user_skills = clean_skills(user_input)

            if not user_skills:
                result["error"] = "Please enter at least one valid skill."
            else:
                job_recommendations = generate_recommendations(user_skills, df)
                jobs = recommend_jobs(user_skills, df, experience)
                for job in jobs:
                    job["experience_bonus"] = 2
                live_jobs = scrape_jobs(user_input)
                jobs.extend(live_jobs)
                seen = set()
                unique_jobs = []

                for job in jobs:
                    key = str(job.get("title", "")).lower()
                    if key and key not in seen:
                        seen.add(key)
                        unique_jobs.append(job)

                jobs = unique_jobs
                for job in jobs:
                    job["score"] = calculate_score(job, user_skills)

                jobs.sort(key=lambda job: job["score"], reverse=True)
                jobs = jobs[:5]

                result["jobs"] = jobs
                result["live_jobs"] = live_jobs
                result["job_recommendations"] = job_recommendations
        except Exception as exc:
            result["error"] = f"Unable to process your skills: {exc}"

    return render_template("index.html", **result)


if __name__ == "__main__":
    app.run(debug=True)
