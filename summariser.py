import feedparser
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
import os
import smtplib
import markdown
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import schedule
import time

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


FEEDS = [
   {"name" : "TechCrunch AI","url" : "https://techcrunch.com/feed/","category":"AI"},
   {"name" : "The Verge","url" : "https://www.theverge.com/rss/index.xml","category":"Tech"},
   {"name" : "MIT Tech Review","url" : "https://www.technologyreview.com/feed/","category":"Tech"},
   {"name" : "VentureBeat AI","url" : "https://venturebeat.com/feed/","category":"Research"},
   {"name" : "ArXiv AI (daily)","url" : "https://rss.arxiv.org/rss/cs.AI","category":"AI"}
]   


def fetch_articles(feeds):
    articles = []

    for feed_config in feeds:
        try:
            feed = feedparser.parse(feed_config["url"])
            if len(feed.entries) == 0:
                print(f"Warning: no articles from {feed_config['name']}")

            for entry in feed.entries[:5]:
                article = {
                    "title":    entry.get("title",""),
                    "link":     entry.get("link",""),
                    "summary":  entry.get("summary","")[:300],
                    "source":   feed_config["name"],
                    "category": feed_config["category"]
                }
                articles.append(article)

        except Exception as e:
            print(f"Could not fetch {feed_config['name']}: {e}")

    return articles


def summarise_articles(articles):
    articles_text = ""
    for article in articles:
        articles_text += f"Source: {article['source']}\n"
        articles_text += f"title: {article['title']}\n"
        articles_text += f"summary: {article['summary']}\n"
        articles_text += f"Link: {article['link']}\n"
        articles_text += f"---\n"

    system_prompt = """You are a sharp, concise tech and AI analyst.
    Given a list of today's articles, produce a clean morning digest with these sections:

    1. TOP STORY - the single most important thing happening today (2-3 sentences).
    2. KEY THEMES - 3 bullet points on the main trends across all sources.
    3. AI RESEARCH - 2 interesting ArXiv papers explained in plain English.
    4. QUICK HITS - 3 other stories worth knowing in one line each.
    5. JOBS & HIRING - Any mention of AI roles and hiring trends in the AI field.
    6. TOOLS TO TRY - Any new AI tools launched today that are worth trying out.

    Rules:
    - Be direct, no fluff
    - Plain English, no jargon
    - If a story is not interesting, skip it
    - Always reference the source name when mentioning a story. 
    Example: "(TechCrunch)" or "(ArXiv)" at the end of each point.
     - After each story include the link in this format: [Read more](url)
"""

    response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": articles_text}
            ]
        )
    return response.choices[0].message.content

def format_email(digest):
    today = datetime.now().strftime("%d %B %Y")
    
    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        
        <h1 style="color: #1a1a1a;">Tech & AI Morning Digest</h1>
        <p style="color: #666;">Your daily briefing</p>
        <hr>
        
        <pre style="white-space: pre-wrap; font-family: Arial, sans-serif; line-height: 1.6;">
{markdown.markdown(digest)}
        </pre>
        
        <hr>
        <p style="color: #999; font-size: 12px;">
            Generated on {today} by your AI Newsletter Summariser
        </p>
        
    </body>
    </html>
    """
    return html

def send_email(html):
    sender   = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    recipient = os.getenv("EMAIL_RECIPIENT")
    today = datetime.now().strftime("%d %B %Y")

    # 1. Create the email object
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Tech & AI Morning Digest — {today}"
    msg["From"]    = sender
    msg["To"]      = recipient

    # 2. Attach the HTML content
    part = MIMEText(html, "html")
    msg.attach(part)

    # 3. Connect to Gmail and send
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender,password)
        server.sendmail(sender,recipient, msg.as_string())

    print("Email sent successfully!")

def run_pipeline():
    try:
        print(f"Running pipeline at {datetime.now().strftime('%H:%M')}")
        articles = fetch_articles(FEEDS)
        print(f"Fetched {len(articles)} articles")
        digest = summarise_articles(articles)
        html = format_email(digest)
        with open("preview.html", "w", encoding="utf-8") as f:
            f.write(html)
        send_email(html)
        print("Done!")
    except Exception as e:
        print(f"Pipeline failed: {e}")

if __name__ == "__main__":
    run_pipeline()