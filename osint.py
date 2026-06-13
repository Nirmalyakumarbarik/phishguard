import requests
from bs4 import BeautifulSoup
import re

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def scrape_osint(name: str, company: str) -> dict:
    """
    Gather public OSINT data about the target.
    Scrapes DuckDuckGo, Wikipedia hints, and builds a profile.
    In a real deployment you'd add LinkedIn, GitHub, Instagram scrapers.
    """
    profile = {
        "name": name,
        "company": company,
        "mentions": [],
        "possible_role": "",
        "location_hint": "",
        "interests": [],
        "emails_found": [],
        "social_hints": []
    }

    # --- DuckDuckGo HTML search ---
    try:
        query   = f'"{name}" {company}'
        url     = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(query)}"
        resp    = requests.get(url, headers=HEADERS, timeout=8)
        soup    = BeautifulSoup(resp.text, "html.parser")
        results = soup.select(".result__body")[:5]
        for r in results:
            text = r.get_text(" ", strip=True)
            profile["mentions"].append(text[:200])
            # Guess role
            for role in ["engineer","developer","manager","student","intern","analyst","designer","ceo","founder"]:
                if role in text.lower() and not profile["possible_role"]:
                    profile["possible_role"] = role.title()
            # Guess location
            loc_match = re.search(r'\b(Mumbai|Delhi|Bangalore|Hyderabad|Chennai|Bhubaneswar|Pune|Kolkata|India)\b', text, re.I)
            if loc_match and not profile["location_hint"]:
                profile["location_hint"] = loc_match.group(0)
            # Interests
            for interest in ["python","javascript","ai","machine learning","cybersecurity","photography","gaming","music","design"]:
                if interest in text.lower() and interest not in profile["interests"]:
                    profile["interests"].append(interest.title())
    except Exception:
        pass

    # --- GitHub public profile ---
    try:
        slug  = name.lower().replace(" ", "")
        ghurl = f"https://api.github.com/users/{slug}"
        gh    = requests.get(ghurl, timeout=5).json()
        if "login" in gh:
            profile["social_hints"].append(f"GitHub: @{gh['login']}")
            if gh.get("bio"):   profile["mentions"].append(f"GitHub bio: {gh['bio']}")
            if gh.get("company") and not company: profile["company"] = gh["company"]
            if gh.get("location") and not profile["location_hint"]:
                profile["location_hint"] = gh["location"]
    except Exception:
        pass

    # Fill fallbacks so the AI always has something to work with
    if not profile["possible_role"]:
        profile["possible_role"] = "Student / Developer"
    if not profile["location_hint"]:
        profile["location_hint"] = "India"
    if not profile["interests"]:
        profile["interests"] = ["Technology", "Programming"]

    return profile
