# Job Agent

A personal job-monitoring agent built to automate my own job search in Argentina's commercial and sales market.

## What it does

This script runs daily and:

- Scrapes job listings from GetOnBoard and Bumeran across sales and management categories
- Analyzes each listing using the Gemini API, scoring it against my professional profile (experience, skills, target roles, location)
- Sends a daily email report with only the listings that score above a relevance threshold, including a brief breakdown of strengths and gaps for each match

Built to save time during an active job search by filtering out noise and surfacing only genuinely relevant opportunities.

## Stack

- Python
- requests + BeautifulSoup for scraping
- Google Gemini API (gemini-2.0-flash) for job-fit analysis
- smtplib for automated email delivery
- Environment variables for credential management (see config.example.py)

## Setup

1. Copy config.example.py to config.py and fill in your own Gemini API key
2. Set GEMINI_API_KEY as an environment variable (recommended over storing it in a file)
3. Run with python3 agent.py

## Why I built this

I am a commercial executive, Country Manager background, 15 plus years in B2B sales leadership across LATAM, not a developer by trade. This project came out of wanting to apply AI tools practically to a real problem I was facing: filtering through dozens of job postings a day during an active search. It is a small example of using AI to automate and multiply personal impact, not a software engineering showcase.
