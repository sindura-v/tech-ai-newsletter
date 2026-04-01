# Tech & AI Morning Digest

A Python automation tool that fetches articles from 5 tech and AI 
news sources, summarises them using GPT-4o-mini, and emails a 
clean formatted digest every morning.

## What it does
- Fetches live articles from TechCrunch, The Verge, MIT Tech Review, 
  VentureBeat, and ArXiv
- Summarises 25 articles into a structured digest using OpenAI API
- Formats the digest as a clean HTML email
- Includes source attribution and clickable links back to every original article
- Sends it to your inbox automatically every morning at 7am


## Tech stack
- Python 3.13
- OpenAI API (gpt-4o-mini)
- feedparser — RSS feed parsing
- smtplib : email delivery
- schedule : task automation
- python-dotenv : secure API key management

## Setup
1. Clone the repo
2. Create a virtual environment: python -m venv venv
3. Install dependencies: pip install -r requirements.txt
4. Copy .env.example to .env and add your API keys
5. Run: python summariser.py

## Project structure
summariser.py     — main pipeline
.env.example      — environment variables template
README.md         — this file

## What I learned
- Calling and prompting LLM APIs
- Parsing and processing RSS feeds
- Building an end-to-end automation pipeline
- HTML email formatting
- Task scheduling in Python
