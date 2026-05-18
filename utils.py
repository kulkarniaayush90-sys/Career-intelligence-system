"""Utility functions for the Career Intelligence System."""

import pandas as pd


def load_dataset(file_path):
    """
    Load a CSV dataset from the given file path.

    Parameters:
        file_path (str): Path to the CSV file.

    Returns:
        pandas.DataFrame: Loaded dataset.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the CSV file is empty or invalid.
        Exception: For any unexpected loading errors.
    """
    try:
        df = pd.read_csv(file_path)
        # Normalize column names so the rest of the app can rely on lowercase names.
        df.columns = df.columns.str.lower().str.strip()
        # Normalize the common real-world skills column name.
        if "required skills" in df.columns:
            df.rename(columns={"required skills": "skills"}, inplace=True)
        # Normalize the common real-world experience column name.
        if "experience level" in df.columns and "experience" not in df.columns:
            df.rename(columns={"experience level": "experience"}, inplace=True)
        return df
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Dataset file not found: {file_path}") from exc
    except pd.errors.EmptyDataError as exc:
        raise ValueError("The dataset file is empty.") from exc
    except pd.errors.ParserError as exc:
        raise ValueError("The dataset file could not be parsed as CSV.") from exc
    except Exception as exc:
        raise Exception(f"An unexpected error occurred while loading the dataset: {exc}") from exc


def clean_skills(skills_str):
    """
    Clean a comma-separated skills string and return a normalized list.

    Steps:
    - Convert text to lowercase
    - Split by comma
    - Remove extra spaces
    - Skip empty entries

    Parameters:
        skills_str (str): Raw skills text from the dataset.

    Returns:
        list[str]: Cleaned list of skills.
    """
    if pd.isna(skills_str):
        return []

    try:
        cleaned_skills = []

        for skill in str(skills_str).lower().split(","):
            normalized_skill = skill.strip()
            if normalized_skill:
                cleaned_skills.append(normalized_skill)

        return cleaned_skills
    except Exception as exc:
        raise ValueError(f"Unable to clean skills value: {skills_str}") from exc


def preprocess_data(df):
    """
    Preprocess the dataset by cleaning the 'skills' column,
    normalizing experience levels, and removing duplicate skills.

    Parameters:
        df (pandas.DataFrame): Input dataset.

    Returns:
        pandas.DataFrame: Cleaned dataset copy.

    Raises:
        ValueError: If the required 'skills' column is missing.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if "skills" not in df.columns:
        raise ValueError("Dataset must contain a 'skills' column")

    cleaned_df = df.copy()

    def map_experience(exp):
        # Map common dataset labels to the app's simplified level names.
        if pd.isna(exp):
            return "Level-1"

        exp_text = str(exp).lower()
        if "entry" in exp_text:
            return "Level-1"
        elif "mid" in exp_text:
            return "Level-2"
        elif "senior" in exp_text:
            return "Level-3"
        return "Level-1"

    def remove_duplicates(skill_list):
        # Preserve order while removing duplicate skills in a single row.
        return list(dict.fromkeys(skill_list))

    try:
        cleaned_df["skills"] = cleaned_df["skills"].apply(clean_skills)
        cleaned_df["skills"] = cleaned_df["skills"].apply(remove_duplicates)

        # Normalize experience values if the column exists.
        if "experience" in cleaned_df.columns:
            cleaned_df["experience"] = cleaned_df["experience"].apply(map_experience)
        elif "experience level" in cleaned_df.columns:
            cleaned_df["experience"] = cleaned_df["experience level"].apply(map_experience)
        elif "years experience" in cleaned_df.columns:
            cleaned_df["experience"] = cleaned_df["years experience"].apply(map_experience)
        else:
            cleaned_df["experience"] = "Level-1"

        # Keep only the columns the app actually needs, when available.
        keep_columns = [column for column in ["job title", "skills", "location", "experience", "link"] if column in cleaned_df.columns]
        cleaned_df = cleaned_df[keep_columns]

        return cleaned_df
    except Exception as exc:
        raise ValueError(f"Error while preprocessing dataset: {exc}") from exc
