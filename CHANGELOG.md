# Changelog

All notable changes to Gym Billing System are documented here.

---

## [2.0.0] — 2026-07-31

### Added
- **WhatsApp Reminders module** (`/reminders` route + `reminders.html`)
  - Members expiring in ≤ 3 days, ≤ 7 days, and already expired shown in separate tables
  - **Send Reminder** button per member: opens WhatsApp Web with pre-filled message
  - **Send All** button: opens a WhatsApp Web tab for every member in the group
  - Fallback `wa.me` link shown if pywhatkit is unavailable (click-to-send manually)
  - Editable message template with `{name}`, `{plan}`, `{days}`, `{gym}` placeholders
  - Template saved to `whatsapp_template.txt` (persists across restarts)
  - Live preview of template with sample data

### Changed
- `requirements.txt` updated to include `pywhatkit`
- Navbar updated to include Reminders link

---

## [1.0.0] — 2026-06-15

### Added
- **Authentication**: session-based login for admin and staff accounts
- **Dashboard**: active members, expired, today's revenue, monthly revenue, expiring-soon list
- **Members**: add, edit, delete, search by name / phone / ID, auto-generated member IDs
- **Plans**: create custom plans with duration, price, benefits; default Monthly / Quarterly / Annual plans seeded
- **Billing**: record payment, choose plan and payment method (Cash / UPI / Card / Net Banking), auto-renew expiry
- **Receipts**: print-friendly receipt page per payment
- **Expiry Tracker**: all members sorted by expiry with colour-coded status
- **Reports**: total revenue, today / month breakdown, by payment method, by plan, full payment history
- SQLite database (`gym_data.db`) auto-created on first run
- Multi-device access: `host="0.0.0.0"` allows phones and tablets on same Wi-Fi
