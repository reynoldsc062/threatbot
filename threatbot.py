import requests
import feedparser
from datetime import datetime, timezone, timedelta
import time
import os
from dotenv import load_dotenv

load_dotenv()

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID")

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

FEEDS = {
    "Bleeping Computer": "https://www.bleepingcomputer.com/feed/",
    "Krebs on Security": "https://krebsonsecurity.com/feed/",
    "SANS ISC": "https://isc.sans.edu/rssfeed_full.xml",
    "MS Security Blog": "https://www.microsoft.com/en-us/security/blog/feed/",
    "The Hacker News": "https://feeds.feedburner.com/TheHackersNews",
}

SANS_NOISE = ["ISC Stormcast", "podcast", "Podcasts"]

def delete_channel_messages():
    headers = {"Authorization": f"Bot {BOT_TOKEN}"}
    while True:
        response = requests.get(
            f"https://discord.com/api/v10/channels/{CHANNEL_ID}/messages?limit=100",
            headers=headers
        )
        messages = response.json()
        if not messages:
            break
        for msg in messages:
            requests.delete(
                f"https://discord.com/api/v10/channels/{CHANNEL_ID}/messages/{msg['id']}",
                headers=headers
            )
            time.sleep(0.5)
        if len(messages) < 100:
            break

def fetch_recent_kev(days=7):
    response = requests.get(KEV_URL)
    data = response.json()
    cutoff = datetime.now() - timedelta(days=days)
    recent = []
    for vuln in data["vulnerabilities"]:
        date_added = datetime.strptime(vuln["dateAdded"], "%Y-%m-%d")
        if date_added >= cutoff:
            recent.append({
                "cve": vuln["cveID"],
                "product": vuln["product"],
                "vendor": vuln["vendorProject"],
                "description": vuln["shortDescription"],
                "due_date": vuln["dueDate"],
                "date_added": vuln["dateAdded"]
            })
    return recent

def fetch_rss_entries(days=1):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    results = []
    for source, url in FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries:
            try:
                published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            except Exception:
                continue
            if published >= cutoff:
                if any(noise in entry.title for noise in SANS_NOISE):
                    continue
                results.append({
                    "source": source,
                    "title": entry.title,
                    "link": entry.link,
                    "published": published.strftime("%Y-%m-%d %H:%M UTC")
                })
    results.sort(key=lambda x: x["published"], reverse=True)
    return results

def format_message(vulns, entries):
    today = datetime.now().strftime("%B %d, %Y")
    sections = [f"**THREATBOT — {today}**\n"]

    sections.append("**CISA KEV — Actively Exploited (Last 7 Days)**")
    if vulns:
        for v in vulns:
            sections.append(
                f"**{v['cve']}** — {v['vendor']} {v['product']}\n"
                f"Added: {v['date_added']} | CISA Due: {v['due_date']}\n"
                f"_{v['description']}_"
            )
    else:
        sections.append("No new KEV entries in the last 7 days.")

    sections.append("\n**Security News — Last 24 Hours**")
    if entries:
        for e in entries:
            sections.append(
                f"**{e['source']}** | {e['published']}\n"
                f"{e['title']}\n"
                f"<{e['link']}>"
            )
    else:
        sections.append("Nothing new across monitored feeds.")

    return "\n\n".join(sections)

def post_to_discord(message):
    if len(message) <= 2000:
        requests.post(WEBHOOK_URL, json={"content": message})
    else:
        chunks = []
        current = ""
        for line in message.split("\n\n"):
            if len(current) + len(line) + 2 > 2000:
                chunks.append(current)
                current = line
            else:
                current += "\n\n" + line if current else line
        if current:
            chunks.append(current)
        for chunk in chunks:
            requests.post(WEBHOOK_URL, json={"content": chunk})
            time.sleep(0.5)

print("Clearing channel...")
delete_channel_messages()
print("Fetching data...")
vulns = fetch_recent_kev(days=7)
entries = fetch_rss_entries(days=1)
message = format_message(vulns, entries)
print("Posting to Discord...")
post_to_discord(message)
print("Done.")