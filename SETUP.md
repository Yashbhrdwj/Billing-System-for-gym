# Setup & Installation Guide

## Requirements

| Item | Minimum |
|---|---|
| OS | Windows 10/11, macOS 11+, Ubuntu 20+ |
| Python | 3.9 or newer |
| Browser | Chrome, Edge, or Firefox |
| Network | Local Wi-Fi (for multi-device access) |

---

## Step 1 — Install Python

Download from https://www.python.org/downloads/

> **Windows:** During setup, tick **"Add python.exe to PATH"** — this is important.

Verify in terminal/CMD:
```bash
python --version
# Should show Python 3.9 or higher
```

---

## Step 2 — Install Dependencies

Open a terminal in the project root folder and run:

```bash
pip install -r requirements.txt
```

This installs:
- `flask` — web server
- `python-dateutil` — date calculations
- `reportlab` — PDF receipts
- `pywhatkit` — WhatsApp Web automation

---

## Step 3 — Run the App

### Windows — double-click
Double-click **`scripts/run.bat`**

### Any OS — terminal
```bash
cd app
python app.py
```

You should see:
```
==================================================
  FitZone Gym — Billing System
==================================================
  Open in browser:  http://localhost:5000
  Other devices:    http://<your-ip>:5000
  Default login:    admin / admin123
==================================================
```

---

## Step 4 — Open in Browser

Go to: **http://localhost:5000**

Log in with:
- Username: `admin`  Password: `admin123`
- Username: `staff1` Password: `staff123`

---

## Step 5 — First-Time Configuration

Open `app/app.py` and edit the top:

```python
GYM_NAME   = "FitZone Gym"      # ← change to your gym name
SECRET_KEY = "gym-secret-2024"  # ← change to any random string
                                #   (important for security)

STAFF_USERS = {
    "admin":  "admin123",       # ← change these passwords
    "staff1": "staff123",
}
```

Save the file and restart the app.

---

## Multi-Device Access (phones, tablets, other PCs)

The app runs on your PC and any device on the **same Wi-Fi** can access it.

1. Find your PC's local IP address:
   - **Windows:** open CMD → type `ipconfig` → find **IPv4 Address** under Wi-Fi (e.g. `192.168.1.100`)
   - **macOS/Linux:** open terminal → type `hostname -I`

2. On any device connected to the same Wi-Fi, open a browser:
   ```
   http://192.168.1.100:5000
   ```

3. It works on phones too — open Chrome on your phone and type the URL.

> The app only runs while `app.py` is running on your PC. If you close the terminal, the web app stops.

---

## Stopping the App

Press `Ctrl + C` in the terminal window where app.py is running.

---

## Data Location

| File | Location | Notes |
|---|---|---|
| `gym_data.db` | `app/` folder | Auto-created on first run. Back this up! |
| `whatsapp_template.txt` | `app/` folder | Auto-created when you save a template |

**Backup tip:** Copy `gym_data.db` to Google Drive or a USB drive weekly.

---

## Updating

To update to a newer version:
1. Replace `app/app.py` with the new file
2. Replace `app/templates/` with the new templates folder
3. Run `pip install -r requirements.txt` again
4. **Do NOT delete `gym_data.db`** — your member and payment data is safe

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `python` command not found | Install Python; tick "Add to PATH" during setup |
| `pip install` fails | Run as Administrator (Windows) or use `pip3` |
| `Address already in use` error | Another program is using port 5000. Either stop it or change port in `app.py`: `app.run(port=5001)` |
| Page not found on phone | Make sure your PC's firewall allows port 5000; try turning off firewall temporarily |
| App shows old data after update | Clear browser cache (Ctrl+Shift+R) |
