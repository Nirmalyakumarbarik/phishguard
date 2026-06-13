# 🛡 PhishGuard — Human Behavior Hacking Lab

> The most unique cybersecurity awareness project of 2026.
> AI + OSINT + Live Tracking + PDF Reports in one platform.

---

## 🚀 Quick Start (5 minutes)

### 1. Clone / download the project
```bash
cd hacking-lab
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your API key
```bash
cp .env.example .env
# Open .env and add your Anthropic API key
# Get one free at: https://console.anthropic.com
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://localhost:5000
```

---

## 📁 Project Structure

```
hacking-lab/
├── app.py              ← Flask backend (routes, DB, logic)
├── osint.py            ← OSINT scraper (DuckDuckGo, GitHub)
├── ai_engine.py        ← Claude API (email gen + report gen)
├── pdf_report.py       ← PDF awareness report generator
├── requirements.txt    ← Python dependencies
├── .env.example        ← Environment variable template
├── data/               ← SQLite database (auto-created)
├── reports/            ← Generated PDF reports (auto-created)
└── templates/
    ├── base.html       ← Base layout (dark theme)
    ├── home.html       ← Landing page
    ├── simulate.html   ← Attack simulation form
    ├── fake_login.html ← The phishing trap page
    ├── reveal.html     ← Post-attack education page
    └── dashboard.html  ← Live tracking dashboard
```

---

## 🎯 How to Demo (60 seconds)

1. Open `/simulate`
2. Enter your own name + college
3. Click **Run OSINT + Generate Attack**
4. Watch it scrape your public data and generate a personalised phishing email
5. Copy the phishing link → open in another tab
6. Submit fake credentials
7. See the reveal page with red flags
8. Download your PDF awareness report
9. Open `/dashboard` to see live event tracking

**The room goes silent every single time.**

---

## ⚠️ Ethical Use Policy

This platform is for **cybersecurity awareness and education only**.
- Always get explicit consent before sending a phishing simulation to anyone
- Never use this to compromise real accounts or steal real credentials
- All data is stored locally and never transmitted externally
- Built for college demos, security awareness training, and academic projects

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python + Flask |
| AI Engine | Anthropic Claude API |
| OSINT | BeautifulSoup + DuckDuckGo + GitHub API |
| Database | SQLite (zero config) |
| PDF Reports | ReportLab |
| Frontend | HTML/CSS/JS (no framework needed) |

---

## 📈 Features

- [x] OSINT profiler (name, role, location, interests, GitHub)
- [x] AI-generated personalised phishing emails
- [x] Real-time live tracking dashboard
- [x] Fake login page (credential trap)
- [x] Reveal + education page with annotated red flags
- [x] AI-generated PDF awareness report
- [x] SQLite campaign history
- [x] Auto-refresh dashboard (every 5s)

---

Built with ❤️ for cybersecurity awareness education.
