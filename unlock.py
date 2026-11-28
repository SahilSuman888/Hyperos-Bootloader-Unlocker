import datetime
import time
import ntplib
import requests

# ----------------- CONFIGURATION -----------------
# Replace with the new_bbs_serviceToken copied from Cookie-Editor on c.mi.com
BBS_SERVICE_TOKEN = "YOUR_BBS_SERVICE_TOKEN_HERE"

# Advance offset in milliseconds to compensate for network transit delay (RTT/2)
# 80-120ms is standard for India/Asian servers over broadband.
LATENCY_OFFSET_MS = 100
# -------------------------------------------------

URL = "https://sgp-api.buy.mi.com/bbs/api/global/apply/bl-auth"

HEADERS = {
    "User-Agent": (
        "Dalvik/2.1.0 (Linux; U; Android 14; 23076RN4BI Build/UP1A.231005.007)"
    ),
    "Content-Type": "application/json; charset=utf-8",
    "Origin": "https://c.mi.com",
    "Referer": "https://c.mi.com/",
}

COOKIES = {
    "new_bbs_serviceToken": BBS_SERVICE_TOKEN,
}


def get_ntp_offset():
  client = ntplib.NTPClient()
  servers = [
      "time.google.com",
      "pool.ntp.org",
      "asia.pool.ntp.org",
      "time.windows.com",
  ]
  for s in servers:
    try:
      response = client.request(s, version=3)
      print(f"[+] NTP synchronized via: {s}")
      return response.offset
    except Exception:
      continue
  print("[-] NTP sync failed. Defaulting to local clock.")
  return 0.0


def calculate_target_utc_timestamp():
  # Midnight Beijing (CST, UTC+8) is strictly 16:00:00 UTC (21:30:00 IST)
  now_utc = datetime.datetime.now(datetime.timezone.utc)
  target_utc = now_utc.replace(hour=16, minute=0, second=0, microsecond=0)

  # If run after 16:00 UTC, advance to the next day's reset
  if now_utc >= target_utc:
    target_utc += datetime.timedelta(days=1)

  return target_utc.timestamp()


def main():
  ntp_offset = get_ntp_offset()
  target_ts = calculate_target_utc_timestamp()

  # Apply the early-fire transit offset (subtracting offset from target timestamp)
  effective_fire_ts = target_ts - (LATENCY_OFFSET_MS / 1000.0)

  print(
      "[+] Target Reset: 16:00:00 UTC (21:30:00 IST / 00:00:00 Beijing Time)"
  )
  print(f"[+] Latency advance compensation: {LATENCY_OFFSET_MS}ms")

  # Pre-warm session, DNS, and TLS handshake
  print("[*] Pre-warming connection socket...")
  session = requests.Session()
  try:
    session.options(
        "https://sgp-api.buy.mi.com", timeout=5
    )  # Initializes TLS keep-alive
    print("[+] Keep-alive socket established.")
  except Exception as e:
    print(f"[-] Pre-warm notice: {e}")

  # Precision countdown loop
  while True:
    current_time = time.time() + ntp_offset
    remaining = effective_fire_ts - current_time

    if remaining > 10:
      print(f"[*] Waiting for quota window... {int(remaining)}s left", end="\r")
      time.sleep(1)
    elif remaining > 0.05:
      time.sleep(0.005)
    else:
      print("\n[!] Triggering application payload...")
      try:
        res = session.post(
            URL, headers=HEADERS, cookies=COOKIES, json={}, timeout=10
        )
        print(f"[+] Status Code: {res.status_code}")
        print(f"[+] Server Response: {res.text}")
      except Exception as e:
        print(f"[-] Request error: {e}")
      break


if __name__ == "__main__":
  main()
