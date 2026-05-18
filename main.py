"""Entry point for the Career Intelligence System."""

from analyzer import (
    calculate_match,
    extract_all_skills,
    find_missing_skills,
    generate_insights,
    get_skill_frequency,
    get_top_skills,
    recommend_skills,
)
from utils import clean_skills, load_dataset, preprocess_data
from visualization import plot_skill_comparison, plot_top_skills


def main():
    """Run the full Career Intelligence System workflow."""
    dataset_path = "data/jobs.csv"

    try:
        # Load and preprocess the dataset.
        df = load_dataset(dataset_path)
        df = preprocess_data(df)

        # Extract skills and analyze market demand.
        all_skills = extract_all_skills(df)
        skill_freq = get_skill_frequency(all_skills)
        top_skills = get_top_skills(skill_freq, n=10)

        print("\n=== Career Intelligence System ===")
        print("\nTop 10 In-Demand Skills:")
        for skill, frequency in top_skills:
            print(f"- {skill.title()}: {frequency}")

        # Ask the user for their current skills and clean the input.
        user_input = input("\nEnter your skills (comma-separated): ").strip()
        user_skills = clean_skills(user_input)

        if not user_skills:
            print("No valid skills were entered. Please try again with comma-separated skills.")
            return

        # Calculate user match and identify skill gaps.
        match_percentage = calculate_match(user_skills, all_skills)
        missing_skills = find_missing_skills(user_skills, top_skills)

        # Generate recommendations and insights.
        recommendations = recommend_skills(missing_skills, skill_freq)
        insights = generate_insights(skill_freq)

        print("\n=== Your Career Analysis ===")
        print(f"Match Percentage: {match_percentage}%")

        if missing_skills:
            print("Missing Skills:", ", ".join(skill.title() for skill in missing_skills))
        else:
            print("Missing Skills: None. You already have the top in-demand skills.")

        print("\nRecommendations:")
        if recommendations:
            for recommendation in recommendations:
                print(f"- {recommendation}")
        else:
            print("- No additional recommendations at this time.")

        print("\nInsights:")
        for insight in insights:
            print(f"- {insight}")

        # Display visualizations for skill demand and user comparison.
        plot_top_skills(top_skills)
        plot_skill_comparison(user_skills, missing_skills)

    except FileNotFoundError as exc:
        print(f"Error: {exc}")
    except ValueError as exc:
        print(f"Data Error: {exc}")
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
    except Exception as exc:
        print(f"Unexpected Error: {exc}")


if __name__ == "__main__":
    main()
