"""HMT restock monitor. Python 3.8+, no installs needed.
python hmt_monitor.py          check every 60 s until stopped
python hmt_monitor.py --once   single check (for schedulers)
python hmt_monitor.py --test   send a test notification
"""
import html, random, re, sys, time, urllib.request

URL = "https://www.hmtwatches.in/product-686-hmt-tareeq-quartz-turquoise-blue"
TOPIC = "hmt-tareeq-68413022261c"   # subscribe to this in the ntfy app
INTERVAL = 60         # seconds; don't go much lower

def notify(title, message):
    req = urllib.request.Request(
        "https://ntfy.sh/" + TOPIC, data=message.encode(),
        headers={"Title": title, "Priority": "urgent", "Click": URL})
    urllib.request.urlopen(req, timeout=20).close()

def status(page):
    page = re.sub(r"(?is)<(script|style|head)\b.*?</\1>|<!--.*?-->", " ", page)
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", page)).split())
    # Look only at the main product block, not related items.
    m = re.search(r"HMT Tareeq Quartz Turquoise Blue.{0,300}?MRP.{0,600}?Dial Color", text, re.I)
    if not m:
        raise ValueError("product block not found (error page or layout change)")
    return "out" if re.search(r"out\s*of\s*stock", m.group(), re.I) else "in"

def check():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return status(r.read().decode("utf-8", "replace"))

def main():
    if "--test" in sys.argv:
        notify("Test alert", "Notifications are working.")
        return
    once, failures = "--once" in sys.argv, 0
    while True:
        try:
            s = check()
            failures = 0
            print(time.strftime("%H:%M:%S"), "IN STOCK" if s == "in" else "out of stock", flush=True)
            if s == "in":
                notify("HMT Tareeq is IN STOCK", "Tap to open and buy now.")
        except Exception as e:
            failures += 1
            print(time.strftime("%H:%M:%S"), "check failed:", e, flush=True)
            if once:
                sys.exit(1)
            if failures == 10:
                notify("HMT monitor problem", "10 checks failed in a row. Check the script.")
        if once:
            return
        time.sleep(INTERVAL + random.uniform(0, 10))

if __name__ == "__main__":
    main()
