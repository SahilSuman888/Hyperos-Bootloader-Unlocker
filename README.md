# HyperOS Bootloader Unlocker

An automated, sub-millisecond precision tool to apply for Xiaomi HyperOS and MIUI bootloader unlock permissions via Xiaomi's global Community (BBS) API.

Xiaomi opens a strictly limited daily quota for bootloader unlock authorizations at **00:00:00 Beijing Time (CST, UTC+8)**:
- **16:00:00 UTC**
- **21:30:00 IST** (Indian Standard Time)

Due to high demand, the quota often exhausts within fractions of a second. This script synchronizes with world NTP time servers and applies transit latency compensation to submit your application payload at the precise microsecond the quota window opens.

---

## ⚡ Features

- **NTP Time Synchronization**: Connects to global NTP time servers (`time.google.com`, `pool.ntp.org`, `asia.pool.ntp.org`, `time.windows.com`) to calculate sub-millisecond local clock offset.
- **Network Transit Delay Compensation**: Automatically compensates for half-round-trip time (RTT/2) using an advance firing offset (default `100ms`).
- **Connection Pre-warming**: Initializes DNS lookup, TCP handshake, and TLS session keep-alive prior to triggering the payload, eliminating connection latency.
- **Precision Countdown**: High-frequency loop transitions to 5ms polling during the final 10 seconds before target execution.

---

## 📋 Prerequisites

- **Python 3.8+**
- A Xiaomi Account with bootloader unlock eligibility on the [Xiaomi Community](https://c.mi.com/) app/web.

---

## 📦 Installation

Clone the repository and install the required dependencies:

```bash
git clone https://github.com/SahilSuman888/Hyperos-Bootloader-Unlocker.git
cd Hyperos-Bootloader-Unlocker
pip install -r requirements.txt
```

---

## 🔑 How to Get Your Cookie (`new_bbs_serviceToken`)

1. Open your desktop web browser (Chrome, Edge, Brave, or Firefox).
2. Go to [c.mi.com](https://c.mi.com/) and sign in with your Xiaomi Account.
3. Open **Developer Tools** (`F12` or right-click anywhere and select **Inspect**).
4. Navigate to the **Application** tab (in Firefox, **Storage**) → **Cookies** → `https://c.mi.com`.
   > *Tip: You can also use the [Cookie-Editor](https://cookie-editor.com/) browser extension.*
5. Find the cookie named **`new_bbs_serviceToken`**.
6. Copy its entire value (a percent-encoded string starting with `Okx...`).

---

## ⚙️ Configuration

Open `unlock.py` in any text editor and edit the configuration block at the top:

```python
# ----------------- CONFIGURATION -----------------
# Replace with the new_bbs_serviceToken copied from Cookie-Editor on c.mi.com
BBS_SERVICE_TOKEN = "PASTE_YOUR_NEW_BBS_SERVICE_TOKEN_HERE"

# Advance offset in milliseconds to compensate for network transit delay (RTT/2)
# 80-120ms is standard for Asian / Indian broadband servers.
LATENCY_OFFSET_MS = 100
# -------------------------------------------------
```

### Tuning Latency Offset
The `LATENCY_OFFSET_MS` setting determines how early the request is dispatched before exact 00:00:00 Beijing time to account for ping:
- `Offset ≈ Ping to sgp-api.buy.mi.com / 2`
- Default is `100ms`, which works well for standard broadband connections. If you have an ultra-fast fiber connection, `60-80ms` may be optimal.

---

## 🚀 Running the Script

Start the script **5 to 15 minutes before the daily reset** (e.g., around 21:15 IST / 15:45 UTC):

```bash
python3 unlock.py
```

### Expected Output:
```text
[+] NTP synchronized via: time.google.com
[+] Target Reset: 16:00:00 UTC (21:30:00 IST / 00:00:00 Beijing Time)
[+] Latency advance compensation: 100ms
[*] Pre-warming connection socket...
[+] Keep-alive socket established.
[*] Waiting for quota window... 450s left
...
[!] Triggering application payload...
[+] Status Code: 200
[+] Server Response: {"code":0,"data":{"apply_result":1}}
```

---

## 📊 Response Codes Interpretation

| Code / Message | Meaning | What to do |
| :--- | :--- | :--- |
| `{"code": 0, ...}` | **Success!** Authorization granted. | Proceed to bind account in Developer Options on your device. |
| `The quota limit has been reached` | Quota exhausted for the day. | Try again tomorrow at 00:00 Beijing Time. Consider tuning `LATENCY_OFFSET_MS`. |
| `401` / `Unauthorized` / Cookie error | Token expired or invalid. | Log in again at [c.mi.com](https://c.mi.com/) and copy a fresh `new_bbs_serviceToken`. |
| Account age / eligibility warning | Account does not meet prerequisites. | Ensure your Xiaomi Community account meets the minimum age/activity requirements. |

---

## 🛡️ Security Best Practices

- **Never share your `new_bbs_serviceToken` publicly** or push it to GitHub. It grants access to your Xiaomi account session.
- Keep credentials local or use environment variables.

---

## 📄 License & Disclaimer

This project is released for educational and personal research purposes only. Bootloader unlocking is subject to Xiaomi's terms of service and device security policies.
