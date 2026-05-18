"""Visualization functions for the Career Intelligence System."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path
from uuid import uuid4


STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_DIR.mkdir(exist_ok=True)


def plot_top_skills(top_skills):
    """
    Plot a bar chart of the top in-demand skills.

    Parameters:
        top_skills (list[tuple[str, int]]): List of (skill, frequency) pairs.
    """
    if not top_skills:
        print("No top skills available to plot.")
        return None

    # Separate the skill names and their frequencies for plotting.
    skill_names = [skill.title() for skill, _frequency in top_skills]
    frequencies = [frequency for _skill, frequency in top_skills]

    # Create the bar chart.
    plt.figure(figsize=(10, 6))
    plt.bar(skill_names, frequencies, color="skyblue")

    # Add chart title and axis labels.
    plt.title("Top In-Demand Skills")
    plt.xlabel("Skills")
    plt.ylabel("Frequency")

    # Rotate skill names to make them easier to read.
    plt.xticks(rotation=45, ha="right")

    # Adjust layout to avoid label cutoff and display the plot.
    plt.tight_layout()

    filename = f"top_skills_{uuid4().hex}.png"
    filepath = STATIC_DIR / filename
    plt.savefig(filepath, bbox_inches="tight")
    plt.close()
    return f"static/{filename}"


def plot_skill_comparison(user_skills, missing_skills):
    """
    Plot a comparison chart of user skills vs missing skills.

    Parameters:
        user_skills (list[str]): List of the user's skills.
        missing_skills (list[str]): List of skills the user is missing.
    """
    # Prepare labels and values for a simple comparison chart.
    categories = ["Your Skills", "Missing Skills"]
    counts = [len(user_skills), len(missing_skills)]
    colors = ["seagreen", "salmon"]

    # Create the bar chart.
    plt.figure(figsize=(8, 5))
    plt.bar(categories, counts, color=colors)

    # Add chart title and axis labels.
    plt.title("Your Skills vs Missing Skills")
    plt.xlabel("Category")
    plt.ylabel("Count")

    # Add a compact layout and save the chart for the web UI.
    plt.tight_layout()

    filename = f"skill_comparison_{uuid4().hex}.png"
    filepath = STATIC_DIR / filename
    plt.savefig(filepath, bbox_inches="tight")
    plt.close()
    return f"static/{filename}"
