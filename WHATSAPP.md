# WhatsApp Reminders — Guide

The **Reminders** page lets you send WhatsApp renewal reminders to members
whose memberships are expiring soon — directly from the billing system.

---

## How It Works

```
Gym Billing App (Reminders page)
          │
          │  pywhatkit opens WhatsApp Web in your browser
          ▼
  WhatsApp Web (web.whatsapp.com)
          │
          │  Message pre-filled — you click Send
          ▼
  Member's WhatsApp
```

- **Free** — uses your own WhatsApp account, no API key, no cost
- **No Meta Business account** needed
- Requires WhatsApp Web logged in on your default browser
- Works for any WhatsApp number worldwide

---

## Prerequisites

### 1. Install pywhatkit

```bash
pip install pywhatkit
```

(Included in `requirements.txt` — already installed if you followed SETUP.md)

### 2. Log in to WhatsApp Web

1. Open your default browser (Chrome recommended)
2. Go to https://web.whatsapp.com
3. Scan the QR code with your phone
4. Keep this tab open while sending reminders

---

## Using the Reminders Page

1. Go to **Reminders** in the navigation bar
2. You'll see three sections:
   - 🔴 **Expiring in 1–3 days** — urgent
   - 🟡 **Expiring in 4–7 days** — upcoming
   - ⚫ **Already expired** — follow up

3. Click **Send Reminder** next to a member → a WhatsApp Web tab opens with the message ready → click Send on WhatsApp Web
4. Click **Send All** → opens a tab per member in the group automatically

> **Note:** Your browser may block automatic tabs. If a popup-blocker warning appears, click "Allow" to let the app open multiple tabs.

---

## Customising the Message Template

The default template is:
```
Hi {name}! Your {plan} membership at {gym} expires in {days} days.
Please renew to continue your fitness journey. Thank you!
```

### Available placeholders

| Placeholder | Replaced with |
|---|---|
| `{name}` | Member's full name |
| `{plan}` | Member's current plan (e.g. Monthly Plan) |
| `{days}` | Days until expiry (or "already" if expired) |
| `{gym}` | Your gym name (set in `app.py` → `GYM_NAME`) |

### To change the template

1. Scroll to the **Message Template** section at the bottom of the Reminders page
2. Edit the message in the text box
3. Check the live preview below it
4. Click **Save Template**

The template is saved to `whatsapp_template.txt` next to `app.py` and persists across restarts.

---

## Fallback — Manual Link

If pywhatkit fails to open WhatsApp Web automatically (e.g. if it's not installed, or the browser blocks it), a clickable **"Click here to send manually →"** link appears.

Clicking it opens:
```
https://wa.me/91XXXXXXXXXX?text=<pre-filled message>
```

This works on any device and sends via WhatsApp without any library.

---

## Phone Number Format

- Members should have their 10-digit Indian mobile number stored (e.g. `9818561110`)
- The app automatically adds `+91` country code before sending
- Spaces, dashes, and brackets are stripped automatically

For **international members**, store the full number with country code but without `+` (e.g. `919818561110` for India, `447911123456` for UK).

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `pywhatkit not installed` error | Run `pip install pywhatkit` |
| WhatsApp Web tab opens but message doesn't send | Make sure you're logged into WhatsApp Web; increase `wait_time` in `app.py` → `send_whatsapp()` → change `wait_time=15` to `wait_time=25` |
| Browser blocks pop-ups | Click the pop-up blocked icon in the address bar → "Always allow pop-ups from localhost" |
| Wrong phone number | Check the member's phone number in the Members page — must be exactly 10 digits, no country code |
| "Send All" only opens a few tabs | Chrome limits simultaneous tab openings. Wait for the first batch to send, then send again for the rest |

---

## Limitations

| Limitation | Detail |
|---|---|
| Requires WhatsApp Web logged in | You must keep the browser open with WhatsApp Web active |
| No scheduling | Messages are sent immediately — if you want scheduled reminders, run the app and click send manually each day |
| No read receipts | pywhatkit can't track whether the message was read |
| One browser required | The PC running app.py must have a browser with WhatsApp Web open |
