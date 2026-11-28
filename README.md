# HyperOS Bootloader Unlocker

An automated, sub-millisecond precision Python tool to apply for Xiaomi HyperOS and MIUI bootloader unlock permissions via Xiaomi's global Community (BBS) API.

Xiaomi releases a strictly limited daily quota for bootloader unlock authorizations at **00:00:00 Beijing Time (CST, UTC+8)**:
- **16:00:00 UTC**
- **21:30:00 IST** (Indian Standard Time)

Due to high demand, quotas often deplete within fractions of a second. This script synchronizes with world NTP time servers and applies early transit latency compensation to submit your application payload at the precise microsecond the quota window opens.

---

## 📖 Complete Guide: How to Unlock Bootloader on Xiaomi HyperOS

Unlocking the bootloader on Xiaomi HyperOS involves **5 main steps**:

```
[1. Community Setup] ➔ [2. Get Cookie] ➔ [3. Run Script (Quota)] ➔ [4. Bind Device] ➔ [5. Fastboot Unlock]
```

---

### Step 1: Xiaomi Account & Community App Setup

Before running the script, verify that your account meets Xiaomi's prerequisites:

1. **Account Age**: Your Xiaomi Account must be registered and active for **at least 30 days**.
2. **Community App Region**:
   - Install the official **Xiaomi Community** app on your phone.
   - Go to **Me** (profile icon in bottom-right) → **Set up** (gear icon) → **Change region**.
   - Set the region to **Global**.
   *(Unlocking permissions are administered through the Global community endpoint).*
3. **Log in on Device**: Ensure the exact same Xiaomi Account is logged into the phone you want to unlock.

---

### Step 2: Extract Your `new_bbs_serviceToken`

The script needs your session cookie to authenticate the quota application request:

1. Open your desktop web browser (Chrome, Edge, Brave, or Firefox).
2. Go to **[https://c.mi.com/](https://c.mi.com/)** and sign in with your Xiaomi Account.
3. Open **Developer Tools**:
   - Press `F12` (or right-click anywhere and click **Inspect**).
4. Navigate to the **Application** tab *(in Firefox: **Storage**)* → expand **Cookies** → select `https://c.mi.com`.
   > *Tip: You can also use the browser extension [Cookie-Editor](https://cookie-editor.com/).*
5. Find the cookie named:
   ```
   new_bbs_serviceToken
   ```
6. Copy its entire value (a long percent-encoded string starting with `Okx...`).

---

### Step 3: Configure and Run the Script

1. **Clone the repository and install requirements**:
   ```bash
   git clone https://github.com/SahilSuman888/Hyperos-Bootloader-Unlocker.git
   cd Hyperos-Bootloader-Unlocker
   pip install -r requirements.txt
   ```

2. **Configure `unlock.py`**:
   Open `unlock.py` in your code editor and paste your copied token into `BBS_SERVICE_TOKEN`:
   ```python
   # ----------------- CONFIGURATION -----------------
   # Replace with the new_bbs_serviceToken copied from Cookie-Editor on c.mi.com
   BBS_SERVICE_TOKEN = "PASTE_YOUR_COPIED_TOKEN_HERE"

   # Advance offset in milliseconds to compensate for network transit delay (RTT/2)
   # 80-120ms is standard for Asian / Indian broadband servers.
   LATENCY_OFFSET_MS = 100
   # -------------------------------------------------
   ```

3. **Tune Latency Offset (Optional)**:
   - `LATENCY_OFFSET_MS` fires the request milliseconds before midnight to counteract ping:
     $$\text{Offset} \approx \frac{\text{Ping to sgp-api.buy.mi.com}}{2}$$
   - **Standard Broadband**: `100ms` (default)
   - **Low Latency Fiber**: `60ms - 80ms`

4. **Launch the script before the daily reset**:
   Start the script **5 to 15 minutes before 00:00:00 Beijing Time** (around **21:15 IST / 15:45 UTC**):
   ```bash
   python3 unlock.py
   ```

5. **Wait for confirmation**:
   The script pre-warms the TLS keep-alive connection, syncs with world NTP time servers, and counts down. At the target time, it sends the request:
   ```text
   [+] Status Code: 200
   [+] Server Response: {"code":0,"data":{"apply_result":1}}
   ```
   When you receive `"code": 0`, permission has been granted to your account!

---

### Step 4: Bind Your Account on Your Phone

Once your account has received the authorization from Step 3, you must bind your device within developer options:

1. **Enable Developer Options**:
   - Go to **Settings** → **About phone**.
   - Tap **OS version** (or **MIUI version**) **7 times** repeatedly until it says *"You are now a developer!"*.
2. **Enable OEM Unlocking & USB Debugging**:
   - Go to **Settings** → **Additional settings** → **Developer options**.
   - Turn **ON** **OEM unlocking**.
   - Turn **ON** **USB debugging**.
3. **Bind Account under Mi Unlock Status**:
   - ⚠️ **Disconnect from Wi-Fi** and **turn ON Mobile Data** (using the SIM card associated with your Xiaomi Account).
   - In Developer options, tap on **Mi Unlock status**.
   - Tap the button at the bottom: **"Add account and device"**.
   - Wait for the popup:
     > *"Added successfully. Mi Account is associated with this device now."*

---

### Step 5: Unlock via Official Mi Unlock Tool on PC

1. **Backup Your Phone**:
   - ⚠️ **WARNING**: Unlocking the bootloader will completely factory reset and wipe all data on your phone! Back up all files, photos, and messages before proceeding.
2. **Download Mi Unlock Tool**:
   - Download the official tool from Xiaomi: [https://en.miui.com/unlock/download_en.html](https://en.miui.com/unlock/download_en.html).
   - Extract the ZIP archive and run `miflash_unlock.exe`.
3. **Sign In**:
   - Log in with the **same Xiaomi Account** used in the previous steps.
4. **Boot Phone into Fastboot Mode**:
   - Power off your phone completely.
   - Press and hold **Volume Down (-) + Power** buttons together until the Fastboot logo (or orange FASTBOOT text) appears.
   - Connect the phone to your PC using an original USB cable.
5. **Execute Unlock**:
   - The Mi Unlock tool will detect your connected device.
   - Click **Unlock** and confirm the prompts.
   - **Waiting Period**: Xiaomi will display a required waiting period (typically **72 hours** or **168 hours / 7 days**).
   - Once the timer expires, simply reconnect in Fastboot mode and click **Unlock** again to complete the unlock.

---

## 📊 Server Response Codes Reference

| Response Code / Message | Meaning | Resolution |
| :--- | :--- | :--- |
| `{"code": 0, "data": ...}` | **Success!** Authorization approved. | Proceed directly to Step 4 (bind account on phone). |
| `The quota limit has been reached` | Today's quota exhausted. | Run the script again tomorrow at 00:00 Beijing time. Consider fine-tuning `LATENCY_OFFSET_MS`. |
| `401` / `Unauthorized` / Cookie expired | Token expired or invalid. | Log in again at [c.mi.com](https://c.mi.com/) and copy a fresh `new_bbs_serviceToken`. |
| `Account not qualified` / Age error | Account is newer than 30 days. | Wait until your Xiaomi account has been active for 30+ days. |
| `Change region to Global` | Community region incorrect. | Change Xiaomi Community app region to Global under Me → Set up → Change region. |

---

## ⚡ Technical Features of `unlock.py`

- **NTP Clock Synchronization**: Queries high-accuracy time servers (`time.google.com`, `pool.ntp.org`, `asia.pool.ntp.org`, `time.windows.com`) to determine local clock drift down to milliseconds.
- **Latency Offset Compensation**: Pre-fires requests by an adjustable offset (default 100ms) to counteract network transit time (RTT/2).
- **Socket Pre-warming**: Performs TLS handshakes and DNS lookups in advance to avoid connection latency at firing time.
- **Microsecond Precision Wait Loop**: Switches from 1-second sleeps to 5ms polling during the final 10 seconds.

---

## ⚠️ Important Rules & Tips

- **Do NOT log out of your Mi Account** on the phone while waiting for the timer to count down (it will reset the timer).
- **Do NOT factory reset** your phone or change SIM cards during the waiting period.
- **Keep using the phone normally** with the SIM card active during the countdown.

---

## 🛡️ Security Disclaimer

This project is intended strictly for personal research and educational purposes. Bootloader unlocking is subject to Xiaomi's terms of service and warranty policies. Never share your active `new_bbs_serviceToken` publicly.
