import os, json, requests

ANTHROPIC_API = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-20250514"

def _call_claude(system: str, user: str, max_tokens=1200) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    body = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}]
    }
    try:
        r = requests.post(ANTHROPIC_API, headers=headers, json=body, timeout=30)
        data = r.json()
        return data["content"][0]["text"]
    except Exception as e:
        return f"[AI unavailable: {e}]"

# ── Phishing email generator ───────────────────────────────────────────────

def generate_phishing_email(name: str, company: str, osint: dict) -> str:
    role      = osint.get("possible_role", "")
    location  = osint.get("location_hint", "")
    interests = ", ".join(osint.get("interests", []))
    mentions  = " | ".join(osint.get("mentions", [])[:2])

    system = (
        "You are a cybersecurity awareness trainer writing SIMULATED phishing emails "
        "for educational purposes only. Your goal is to show how realistic and personalized "
        "phishing attacks look so people learn to recognise them. "
        "Write realistic but clearly educational phishing emails. "
        "Return ONLY the email HTML body — no preamble, no explanation."
    )
    user = f"""
Write a hyper-realistic phishing email targeting:
- Name: {name}
- Company/College: {company}
- Role: {role}
- Location: {location}
- Known interests: {interests}
- Public info found: {mentions}

The email should:
1. Pretend to be from IT Security / HR / Admin of "{company}"
2. Create urgency (account expiry, mandatory verification, prize, etc.)
3. Include a convincing call-to-action button/link (use placeholder href="#phish-link")
4. Look professional with a proper email layout using inline HTML/CSS
5. Include a believable sender name and signature

Make it dangerously realistic so people understand the threat. Return only the email HTML.
"""
    return _call_claude(system, user, max_tokens=1500)


# ── Awareness report generator ────────────────────────────────────────────

def generate_awareness_report(name: str, company: str, osint: dict, events: list) -> dict:
    clicked   = any(e[2] == "link_clicked"          for e in events)
    submitted = any(e[2] == "credentials_submitted" for e in events)

    if submitted:
        risk = "Critical"
    elif clicked:
        risk = "High"
    else:
        risk = "Low"

    system = (
        "You are a cybersecurity awareness expert writing personalized training reports. "
        "Return ONLY valid JSON — no markdown, no backticks, no preamble."
    )
    user = f"""
Create a personalized cybersecurity awareness report for:
- Name: {name}
- Organization: {company}
- Simulation result: Clicked link = {clicked}, Submitted credentials = {submitted}
- Risk level: {risk}

Return JSON with exactly these keys:
{{
  "risk_level": "{risk}",
  "risk_score": <integer 0-100>,
  "summary": "<2-sentence personalized summary>",
  "red_flags_missed": ["<flag1>", "<flag2>", "<flag3>"],
  "attack_type": "<name of attack type used>",
  "how_it_works": "<2-sentence explanation of how this attack works>",
  "top_tips": ["<tip1>", "<tip2>", "<tip3>", "<tip4>", "<tip5>"],
  "future_attacks_to_watch": ["<attack1>", "<attack2>", "<attack3>"]
}}
"""
    raw = _call_claude(system, user, max_tokens=1000)
    try:
        clean = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        return json.loads(clean)
    except Exception:
        return {
            "risk_level": risk,
            "risk_score": 80 if submitted else 50 if clicked else 20,
            "summary": f"{name} participated in a simulated phishing test.",
            "red_flags_missed": ["Suspicious sender domain", "Urgent language", "Unexpected link"],
            "attack_type": "Spear Phishing",
            "how_it_works": "Attackers personalise emails using public data to make them believable.",
            "top_tips": [
                "Always verify the sender's email domain",
                "Never click links in unexpected emails",
                "Check for urgency tactics",
                "Use multi-factor authentication",
                "Report suspicious emails to IT"
            ],
            "future_attacks_to_watch": ["Vishing", "Smishing", "Business Email Compromise"]
        }
