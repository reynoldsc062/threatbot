# ThreatBot

A self-hosted threat intelligence feed that delivers a daily security brief to a private Discord channel.

Every day at 9am EST, this bot automatically pulls from a specified set of security feeds, formats them, and posts it to Discord.

---

## Sources

| Source | Description |
|---|---|
| CISA KEV | Actively exploited vulnerabilities — highest priority signal |
| Bleeping Computer | Best general threat and vulnerability news coverage |
| Krebs on Security | Well-researched, breach and fraud focused |
| SANS Internet Storm Center | Practitioner-written daily diaries |
| Microsoft Security Blog | Direct from Microsoft — relevant to M365 and Azure environments |
| The Hacker News | Broad coverage of campaigns, TTPs, and emerging threats |

---

## How it works

```
CISA KEV API ──┐
RSS Feeds ─────┼──► Python script ──► Discord webhook
               │
         GitHub Actions
         (runs daily, 9am EST)
```

The script is straightforward Python. It fetches data from each source, formats it, and posts it to Discord via a webhook. GitHub Actions handles the scheduling — the script runs in the cloud on a free GitHub account with no infrastructure to maintain.

---

## Setup

If you want to run your own version:

### Prerequisites
- Python 3.9+
- A Discord server you own or administrate
- A free GitHub account

### 1. Clone the repository

```bash
git clone https://github.com/reynoldsc062/threatbot.git
cd threatbot
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Create a Discord webhook

In your Discord server, go to the channel you want to use → Edit Channel → Integrations → Webhooks → New Webhook. Copy the webhook URL.

### 4. Create a Discord bot

Go to the [Discord Developer Portal](https://discord.com/developers/applications), create a new application, and go to the Bot page. Generate a token and enable Message Content Intent. Invite the bot to your server via OAuth2 with the following permissions: View Channels, Send Messages, Manage Messages, Read Message History.

### 5. Get your channel ID

In Discord, enable Developer Mode under Settings → Advanced. Right-click your target channel and copy the channel ID.

### 6. Configure environment variables

Create a `.env` file in the project root:

```
DISCORD_WEBHOOK_URL=your_webhook_url
DISCORD_BOT_TOKEN=your_bot_token
DISCORD_CHANNEL_ID=your_channel_id
```

### 7. Run locally

```bash
python threatbot.py
```

### 8. Deploy to GitHub Actions

Add the three values above as repository secrets under Settings → Secrets and Variables → Actions. The included workflow file will handle the rest, running automatically at 9am EST every day.

To trigger a manual run, go to Actions → ThreatBot Daily Brief → Run workflow.

---

## Project background

Built as part of a broader effort to stay current across the threat landscape without spending time hunting across multiple websites each morning. The stack was kept intentionally simple — standard Python libraries, no paid APIs, no infrastructure — so it's easy to maintain, modify, and understand.

---

## License

MIT
