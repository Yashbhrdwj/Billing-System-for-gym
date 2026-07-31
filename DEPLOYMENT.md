# Deployment Guide

## Local (Single PC)

Default setup — app runs on one PC and is accessed only from that PC:

```bash
cd app
python app.py
# → open http://localhost:5000
```

---

## Local Network (Multiple Devices on Same Wi-Fi)

The app already runs in network mode by default (`host="0.0.0.0"` in `app.py`).

Any device on the same Wi-Fi can access it:

```
http://<your-pc-ip>:5000
```

### Finding your PC's IP address

**Windows:**
```
Open CMD → type: ipconfig
Look for "IPv4 Address" under "Wireless LAN adapter Wi-Fi"
Example: 192.168.1.100
```

**Linux/macOS:**
```bash
hostname -I
# or
ip addr show
```

### Making it permanent

If your PC's IP changes (common on home networks), set a **static IP**:
- Windows: Network Settings → Change adapter options → IPv4 → "Use the following IP address"

---

## Auto-Start on Windows Boot

So staff don't need to manually start the app every morning:

1. Press `Win + R` → type `shell:startup` → press Enter
2. Copy `scripts/run.bat` into that folder (or create a shortcut to it)
3. The app will start automatically when the PC boots

---

## Changing the Port

Default port is `5000`. If something else uses it, change in `app.py`:

```python
app.run(host="0.0.0.0", port=5001, debug=True)
# Then access via http://localhost:5001
```

---

## Firewall (if devices can't connect)

Windows Firewall may block port 5000 from other devices.

**Quick fix:** Allow Flask through the firewall:
```
Control Panel → Windows Defender Firewall
→ Allow an app through firewall
→ Add Python
```

Or temporarily disable the firewall to test connectivity.

---

## Production Notes

This app is designed for **local/offline use** within a single gym location.

If you ever need internet-facing deployment:
- Set `debug=False` in `app.run()`
- Replace the `STAFF_USERS` dict with a proper hashed-password database
- Use a production WSGI server: `pip install gunicorn` → `gunicorn app:app`
- Add HTTPS via a reverse proxy (nginx + Let's Encrypt)

For most gyms, local network deployment is sufficient and much simpler.
