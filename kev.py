import requests
from datetime import datetime, timedelta

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
WEBHOOK_URL = "https://discord.com/api/webhooks/1518629282077741086/2ShGXWQHMBlQonYgtonSfdvfVreXJd3_J0lr-SHgeAOek4aMe-6QM-FV5p-QvooZYSgg"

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

def format_kev_message(vulns):
    if not vulns:
        return "**CISA KEV — Last 7 Days**\nNo new entries this week."

    lines = ["**CISA KEV — New Actively Exploited Vulnerabilities (Last 7 Days)**\n"]

    for v in vulns:
        lines.append(
            f"**{v['cve']}** — {v['vendor']} {v['product']}\n"
            f"Added: {v['date_added']} | CISA Due: {v['due_date']}\n"
            f"_{v['description']}_\n"
        )

    return "\n".join(lines)

def post_to_discord(message):
    response = requests.post(WEBHOOK_URL, json={"content": message})
    print(f"Status: {response.status_code}")

vulns = fetch_recent_kev(days=7)
message = format_kev_message(vulns)
post_to_discord(message)