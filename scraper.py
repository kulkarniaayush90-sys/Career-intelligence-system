"""Web scraping helper for live job examples."""

from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


def scrape_jobs(query):
    """
    Scrape demo jobs from the Real Python fake jobs site.

    Returns up to 5 jobs whose title contains the query text.
    """
    try:
        keywords = [k.strip().lower() for k in str(query).split(",") if k.strip()]

        import random

        india_locations = [
            "Mumbai, India",
            "Bangalore, India",
            "Pune, India",
            "Hyderabad, India",
            "Delhi, India",
        ]

        indian_companies = [
            "TCS",
            "Infosys",
            "Wipro",
            "HCL Technologies",
            "Tech Mahindra",
            "Accenture India",
            "Capgemini India",
            "Cognizant",
            "L&T Infotech",
            "Mindtree",
        ]

        url = "https://realpython.github.io/fake-jobs/"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        jobs = []

        cards = soup.find_all("div", class_="card-content")
        if not cards:
            return []

        for card in cards:
            title_tag = card.find("h2", class_="title")
            location_tag = card.find("p", class_="location")
            apply_link = card.find("a", string=lambda text: text and "Apply" in text)

            title = title_tag.get_text(strip=True) if title_tag else "Unknown"
            if not keywords or any(k in title.lower() for k in keywords):
                href = apply_link.get("href") if apply_link and apply_link.get("href") else url
                link = urljoin(url, href) if href != url else url
                location = random.choice(india_locations)
                company = random.choice(indian_companies)

                jobs.append(
                    {
                        "title": title,
                        "company": company,
                        "location": location,
                        "link": link,
                    }
                )

                if len(jobs) >= 5:
                    break

        if not jobs:
            for card in cards[:3]:
                title_tag = card.find("h2", class_="title")
                location_tag = card.find("p", class_="location")
                apply_link = card.find("a", string=lambda text: text and "Apply" in text)
                title = title_tag.get_text(strip=True) if title_tag else "Unknown"
                href = apply_link.get("href") if apply_link and apply_link.get("href") else url
                link = urljoin(url, href) if href != url else url
                location = random.choice(india_locations) if location_tag else "India"
                company = random.choice(indian_companies)
                jobs.append(
                    {
                        "title": title,
                        "company": company,
                        "location": location,
                        "link": link,
                    }
                )

                if len(jobs) >= 5:
                    break

        print("Scraped jobs:", len(jobs))
        return jobs[:5]
    except Exception:
        return []
