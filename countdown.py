import os
import datetime
import urllib.request

# CAF confirmed it: AFCON Pamoja 2027 kicks off 19th June 2027
KICKOFF = datetime.date(2027, 6, 19)

# The topic is kept secret, it comes from the environment
TOPIC = os.environ["NTFY_TOPIC"]

# Pictures are served straight from this public repo
RAW = "https://raw.githubusercontent.com/basajjabaka/afcon-countdown/main"

# We are counting in East African Time, not UTC
EAT = datetime.timezone(datetime.timedelta(hours=3))
now = datetime.datetime.now(EAT)

# Normally ntfy holds it and delivers at the next 09:20 sharp, GitHub can be late
send_now = os.environ.get("SEND_NOW", "").lower() == "true"
target = now.replace(hour=9, minute=20, second=0, microsecond=0)
if not send_now and target <= now:
    target += datetime.timedelta(days=1)
when = now if send_now else target
days = (KICKOFF - when.date()).days

# Choose the message depending on how many days are remaining
if days > 1:
    msg, tags = f"{days} days to AFCON 2027 Kick off", "soccer"
elif days == 1:
    msg, tags = "1 day to AFCON 2027 Kick off", "soccer"
elif days == 0:
    msg, tags = "AFCON 2027 kicks off today!", "trophy,tada"
else:
    # The tournament has already started, so we just keep quiet
    raise SystemExit(0)

headers = {
    "Title": "AFCON 2027 Countdown",
    "Tags": tags,
    "Priority": "high",
    "Attach": f"{RAW}/jpegz/{days}.jpg",
    "Filename": f"afcon-countdown-{days}.jpg",
    "Icon": f"{RAW}/icon/icon.png",
}
if not send_now:
    # Tell ntfy exactly when to ring the phones
    headers["At"] = str(int(target.timestamp()))
    # If tomorrow's one is already waiting at ntfy, don't queue it twice
    with urllib.request.urlopen(f"https://ntfy.sh/{TOPIC}/json?poll=1&sched=1", timeout=30) as r:
        waiting = r.read().decode("utf-8")
    if f'"time":{int(target.timestamp())},' in waiting:
        print("Already queued for", f"{target:%Y-%m-%d %H:%M} EAT", "so we rest")
        raise SystemExit(0)

# Now we push the message, with the day's picture and our icon
req = urllib.request.Request(f"https://ntfy.sh/{TOPIC}", data=msg.encode("utf-8"), headers=headers, method="POST")
with urllib.request.urlopen(req, timeout=30) as r:
    print(r.status, msg, "now" if send_now else f"at {target:%Y-%m-%d %H:%M} EAT")
