# Gym Billing System 🏋️

> **A lightweight, offline-first web app for gym membership management and billing.**  
> Runs on your local PC — any device on the same Wi-Fi can use it in a browser.  
> Built with Python (Flask + SQLite). No cloud. No subscription. No server fees.

---

## Features

| Module | What it does |
|---|---|
| **Dashboard** | Live stats — active members, today's revenue, monthly revenue, memberships expiring within 7 days |
| **Members** | Add, edit, delete members. Search by name, phone or ID. Auto-generates member ID |
| **Plans** | Create custom membership plans (Monthly, Quarterly, Annual…) with price and benefits |
| **Billing** | Record payments, choose payment method (Cash / UPI / Card / Net Banking), auto-renew expiry date |
| **Receipts** | Print-ready receipt page per payment |
| **Expiry Tracker** | See all members sorted by expiry — colour-coded: expired / expiring soon / active |
| **Reports** | Total & monthly revenue, breakdown by payment method and plan |
| **WhatsApp Reminders** | Send renewal reminders to members expiring in 3 or 7 days via WhatsApp Web (free, no API key) |

---

## Project Structure

```
GymBilling/
│
├── app/
│   ├── app.py                  ← main Flask application (all logic)
│   ├── templates/
│   │   ├── base.html           ← shared layout (navbar, styles)
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── members.html
│   │   ├── member_form.html
│   │   ├── plans.html
│   │   ├── billing.html
│   │   ├── generate_bill.html
│   │   ├── receipt.html
│   │   ├── expiry.html
│   │   ├── reports.html
│   │   └── reminders.html
│   └── static/                 ← CSS / JS / images (add here as needed)
│
├── docs/
│   ├── SETUP.md                ← installation & first-run guide
│   ├── WHATSAPP.md             ← WhatsApp reminders guide
│   └── DEPLOYMENT.md           ← running on a network / other devices
│
├── scripts/
│   ├── run.bat                 ← one-click launch on Windows
│   └── run.sh                  ← one-click launch on Linux/macOS
│
├── README.md                   ← this file
├── CHANGELOG.md                ← version history
├── requirements.txt            ← pip dependencies
├── .gitignore                  ← excludes database, venv, secrets
└── LICENSE                     ← MIT
```

---

## Quick Start

### 1. Install Python

Download from https://www.python.org/downloads/ — tick **"Add python.exe to PATH"** during setup (Windows).

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
cd app
python app.py
```

Or double-click **`scripts/run.bat`** on Windows.

### 4. Open in browser

```
http://localhost:5000
```

### 5. Log in

| Username | Password |
|---|---|
| admin | admin123 |
| staff1 | staff123 |
| staff2 | staff123 |

> Change these in `app.py` → `STAFF_USERS` dict.

---

## Access from Other Devices (phones, tablets, other PCs)

1. Find your PC's IP address:
   - **Windows:** open CMD → type `ipconfig` → look for **IPv4 Address** (e.g. `192.168.1.5`)
   - **Linux/macOS:** open terminal → type `hostname -I`
2. On any device on the **same Wi-Fi**, open a browser and go to:
   ```
   http://192.168.1.5:5000
   ```
   (replace with your actual IP)

---

## WhatsApp Reminders

The **WhatsApp Reminders** page shows members expiring in 3 days, 7 days, or already expired.

- Click **Send Reminder** next to any member → WhatsApp Web opens in your browser with the message pre-filled → you click Send
- Click **Send All** → opens a tab per member automatically
- Customise the message template (uses `{name}`, `{plan}`, `{days}`, `{gym}` placeholders)

See [`docs/WHATSAPP.md`](docs/WHATSAPP.md) for full setup.

---

## Configuration

Open `app/app.py` and edit the top section:

```python
GYM_NAME   = "FitZone Gym"      # ← your gym name
SECRET_KEY = "gym-secret-2024"  # ← change to any random string

STAFF_USERS = {
    "admin":  "admin123",
    "staff1": "staff123",
}
```

---

## Data & Backup

| File | Contains | Back up? |
|---|---|---|
| `gym_data.db` | All members, plans, payments | **Yes — weekly to USB / Google Drive** |
| `whatsapp_template.txt` | Your saved message template | Optional |

> **The database is created automatically** in the `app/` folder on first run.

---

## Tech Stack

| Component | Technology |
|---|---|
| Web framework | Flask (Python) |
| Database | SQLite (`sqlite3` stdlib) |
| Templates | Jinja2 (built into Flask) |
| Date handling | python-dateutil |
| PDF receipts | ReportLab |
| WhatsApp | pywhatkit (opens WhatsApp Web — free, no API key) |
| Styling | Bootstrap 5 (via CDN in `base.html`) |

---

## License

MIT — see [`LICENSE`](LICENSE).
