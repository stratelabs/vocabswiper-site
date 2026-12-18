#!/usr/bin/env python3
"""Tells Bing, Yandex, Naver, Seznam and Yep which pages are new or changed (IndexNow), so they
crawl them within days. Google does not take part: it reads sitemap.xml, which Search Console has.

Run it after a push has gone live, because the engines check the key file on the live site
(https://vocabswiper.com/<KEY>.txt, which only holds the key):

    python3 _tools/indexnow.py                     # pages whose sitemap lastmod is today
    python3 _tools/indexnow.py --since 2026-12-01  # pages changed on or after a day
    python3 _tools/indexnow.py --all
    python3 _tools/indexnow.py --dry-run           # list them, send nothing

learn_pages.py keeps each page's lastmod at the day its content last changed (sitemap_state.json),
so the default sends only what this push changed.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HOST = "vocabswiper.com"
KEY = "6492cb1b4539277d50befd77e0b0b850"
KEY_URL = f"https://{HOST}/{KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
ANSWERS = {200: "accepted", 202: "accepted, key check pending", 400: "bad request",
           403: "key not accepted (is the key file live?)", 422: "a URL is not on this host",
           429: "too many requests, try again later"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", default=date.today().isoformat(), help="YYYY-MM-DD, default today")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(os.path.join(ROOT, f"{KEY}.txt")):
        sys.exit(f"{KEY}.txt is missing from the site root")
    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    pages = re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", sitemap)
    urls = [u for u, day in pages if a.all or day >= a.since]
    print(f"{len(urls)} of {len(pages)} pages" + ("" if a.all else f" changed since {a.since}"))
    if not urls or a.dry_run:
        for u in urls[:20]:
            print("  " + u)
        return
    try:
        live = urllib.request.urlopen(KEY_URL, timeout=20).read().decode().strip()
    except urllib.error.URLError as e:
        sys.exit(f"key file not live yet ({e}); wait for the site to deploy")
    if live != KEY:
        sys.exit("the live key file holds something else")
    for i in range(0, len(urls), 10000):  # the most one request may carry
        body = json.dumps({"host": HOST, "key": KEY, "keyLocation": KEY_URL, "urlList": urls[i:i + 10000]}).encode()
        for attempt in (1, 2):
            req = urllib.request.Request(ENDPOINT, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
            try:
                status = urllib.request.urlopen(req, timeout=30).status
            except urllib.error.HTTPError as e:
                status = e.code
            print(f"IndexNow: {status} {ANSWERS.get(status, '')}")
            if status != 403 or attempt == 2:
                break
            print("right after a deploy the engines can take a minute to see the key: trying again in 60 s")
            time.sleep(60)
        if status not in (200, 202):
            sys.exit(1)


if __name__ == "__main__":
    main()
