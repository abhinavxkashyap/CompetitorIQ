# ⚡ CompetitorIQ — AI Content Strategy Agent

AI-powered competitor analysis agent that scrapes competitor content across Instagram, LinkedIn, X, YouTube, and TikTok, identifies content gaps, and generates hyper-personalised content ideas with complete execution plans.

![Powered by Groq](https://img.shields.io/badge/Powered%20by-Groq-orange?style=for-the-badge)
![LLaMA 3.3 70B](https://img.shields.io/badge/Model-LLaMA%203.3%2070B-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-green?style=for-the-badge)

## 🚀 Features

- **Multi-Platform Scraping** — Analyses competitor content across 5 major social platforms
- **AI-Powered Analysis** — Uses Groq's LLaMA 3.3 70B to identify content gaps and opportunities
- **20 Hyper-Personalised Ideas** — Generates content ideas tailored to your brand's unique positioning
- **Ready-to-Post Captions** — Complete captions with hooks, CTAs, and hashtag strategies
- **Week-by-Week Execution Plan** — 4-week calendar with daily posting schedule
- **Premium Dashboard** — Glassmorphic web dashboard to visualise all results

## 📁 Project Structure

```
competitoriq-agent/
├── agent.py              # Main orchestrator
├── brand_intel.py         # Brand profile analysis
├── competitor_scraper.py  # Multi-platform scraper
├── content_generator.py   # AI content idea generator
├── llm_engine.py          # Groq LLM integration
├── config.py              # Configuration & constants
├── utils.py               # Utility functions
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
└── dashboard/             # Web dashboard (deployable to Vercel)
    ├── index.html
    ├── style.css
    └── app.js
```

## ⚙️ Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/abhinavxkashyap/CompetitorIQ.git
   cd CompetitorIQ
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Add your GROQ_API_KEY to .env
   ```

4. **Run the agent**
   ```bash
   python agent.py
   ```

5. **View results** — Open `dashboard/index.html` and load the generated JSON output.

## 🌐 Live Dashboard

The dashboard is deployed on Vercel. Load your `competitoriq_output.json` to visualise the analysis.

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Groq API
- **LLM**: LLaMA 3.3 70B Versatile (via Groq)
- **Frontend**: Vanilla HTML/CSS/JS with glassmorphic design
- **Deployment**: Vercel (dashboard)

## 📝 License

MIT © 2026 [abhinavxkashyap](https://github.com/abhinavxkashyap)
