import os
import random
import time
import urllib.request

TARGET = os.environ.get("TARGET_URL", "http://demo-app:8000")

# Baseline traffic is deliberately HEALTHY: mostly fast /work with an
# occasional /slow. No /error in the mix, so the SLO error budget stays full
# until you inject errors by hand (see the SLO demo in guide.html). That is
# what makes the burn-rate alerts meaningful — they only fire when you break it.
ENDPOINTS = (
    ["/work"] * 19
    + ["/slow"] * 1
    + ["/error"] * 1
)


def hit(path):
    url = TARGET + path
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            resp.read()
    except Exception:
        # 5xx responses raise HTTPError; that's expected for /error.
        pass


def main():
    print(f"loadgen targeting {TARGET}", flush=True)
    while True:
        hit(random.choice(ENDPOINTS))
        time.sleep(random.uniform(0.05, 0.2))


if __name__ == "__main__":
    main()
