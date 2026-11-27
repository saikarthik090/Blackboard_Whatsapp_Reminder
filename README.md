# 📚 Blackboard → WhatsApp Assignment Reminder Bot

[![Tests](https://github.com/Sai_Karthik_Atla/blackboard-whatsapp-reminder/actions/workflows/tests.yml/badge.svg)](https://github.com/YOUR-USERNAME/blackboard-whatsapp-reminder/actions/workflows/tests.yml)

A serverless bot that watches my **Blackboard** course calendar and sends me **WhatsApp reminders** so I never miss a deadline.
It runs every hour on **GitHub Actions**, so there's no server to host and it costs nothing.

> **Why I built it:** I once missed an assignment submission because the deadline slipped my mind between classes and work shifts. Checking Blackboard by hand wasn't reliable, so I automated it to message me on the app I already check all day.

---

## ✨ Features

| Message | When |
|---|---|
| 🆕 **New assignment alert** | A new assignment, quiz or test appears on Blackboard |
| 📅 **Reschedule alert** | An instructor changes a due date |
| ⏰ **Countdown reminders** | 3 days, 1 day, 6 hours and 2 hours before each deadline |
| ☀️ **Morning digest** | Every day at 8 AM, a list of everything due in the next 7 days |

- **No password sharing.** It uses Blackboard's read-only calendar feed (iCal), not my login.
- **No duplicate spam.** It keeps a small state file so each reminder is sent once. If a new item shows up with only 5 hours left, it sends only the most urgent reminder.
- **Timezone-aware.** Times are converted from UTC to America/Toronto, and all-day items are treated as due at 11:59 PM.
- **Unit-tested.** The decision logic is a pure function covered by pytest, which runs in CI on every push.

## 🏗️ Architecture

```mermaid
flowchart LR
    A[GitHub Actions<br/>hourly cron] --> B[reminder.py]
    B -->|HTTPS GET| C[(Blackboard<br/>iCal feed)]
    B <-->|read / commit| D[(state.json)]
    B -->|plan_messages| E{New? Changed?<br/>Due soon? 8 AM?}
    E -->|messages| F[CallMeBot API]
    F --> G[📱 WhatsApp]
```

1. **Fetch:** download the `.ics` calendar feed from Blackboard.
2. **Parse:** `icalendar` turns it into items with a title, due date and unique ID.
3. **Decide:** `plan_messages()` compares the items with the saved state and works out which alerts to send.
4. **Notify:** send each message to WhatsApp through the CallMeBot API.
5. **Persist:** commit the updated `state.json` back to the repo so the next run remembers what was already sent.

## 🛠️ Tech Stack
Python 3.12 · icalendar · requests · GitHub Actions (cron + CI) · pytest · CallMeBot WhatsApp API

## 🚀 Setup

1. **Calendar feed:** in Blackboard, go to Calendar → ⚙️ → *Get calendar feed* and copy the link.
2. **WhatsApp key:** save `+34 644 66 32 62` as a contact and send it the WhatsApp message `I allow callmebot to send me messages`. It replies with your API key.
3. **Secrets:** in the repo, go to *Settings → Secrets and variables → Actions* and add:
   - `BB_ICS_URL`: the calendar link
   - `WA_PHONE`: your number with country code (e.g. `+14165551234`)
   - `WA_APIKEY`: the CallMeBot key
4. **Test:** go to *Actions → Assignment reminders → Run workflow* and tick **test**.

### Run locally
```bash
pip install -r requirements.txt
export BB_ICS_URL="..." DRY_RUN=1   # DRY_RUN prints messages instead of sending
python reminder.py
pytest -q
```

## 🔮 Future Improvements
- Use an LLM to summarize long course announcements into a single WhatsApp line
- Priority scoring based on assignment weight and how much time is left
- Two-way commands (e.g. reply "done" to stop reminders for an item)
- Support for other LMSs (Canvas, Moodle, D2L), which also export iCal

## 📄 License
MIT
