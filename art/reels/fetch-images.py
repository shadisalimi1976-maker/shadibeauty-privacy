#!/usr/bin/env python3
"""Download the real images listed in bio/<artist>/manifest.json into bio/<artist>/img/.

usage: python3 fetch-images.py bio/day08-hossein-zenderoudi

source kinds:
  https://...            direct image link (Christie's lot images, museum images)
  commons-file:NAME      a Wikimedia Commons file, fetched at up to 2400 px
  commons:SEARCH WORDS   first matching photo on Wikimedia Commons (check it is the right person!)
  page:URL               a museum page: open it, copy its image link into "source", run again
Needs a session with open internet (the "shadibeauty-privacy" environment).
"""
import json, os, sys, urllib.parse, urllib.request

UA = {"User-Agent": "artdxb-reel-builder/1.0 (image fetch for art history reels)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def commons_api(params):
    q = urllib.parse.urlencode({"format": "json", "action": "query", **params})
    return json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))


def commons_file_url(title):
    if not title.startswith("File:"):
        title = "File:" + title
    r = commons_api({"titles": title, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 2400})
    page = next(iter(r["query"]["pages"].values()))
    info = page["imageinfo"][0]
    meta = info.get("extmetadata", {})
    lic = meta.get("LicenseShortName", {}).get("value", "?")
    artist = meta.get("Artist", {}).get("value", "?")
    return info.get("thumburl") or info["url"], f"{title} · {lic} · {artist}"


def main(d):
    m = json.load(open(os.path.join(d, "manifest.json")))
    os.makedirs(os.path.join(d, "img"), exist_ok=True)
    notes = []
    for s in m["shots"]:
        out = os.path.join(d, s["image"])
        src = s["source"]
        if os.path.exists(out):
            continue
        try:
            if src.startswith("page:"):
                notes.append(f"{s['image']}: open {src[5:]} and put its image link in 'source'")
                continue
            if src.startswith("commons-file:"):
                url, credit = commons_file_url(src[13:])
            elif src.startswith("commons:"):
                r = commons_api({"list": "search", "srnamespace": 6, "srlimit": 5, "srsearch": src[8:]})
                hits = [h["title"] for h in r["query"]["search"] if h["title"].lower().endswith((".jpg", ".jpeg", ".png"))]
                if not hits:
                    notes.append(f"{s['image']}: nothing on Commons for '{src[8:]}', find a portrait by hand")
                    continue
                url, credit = commons_file_url(hits[0])
                notes.append(f"{s['image']}: picked {credit}  (CHECK it is really the artist)")
            else:
                url, credit = src, src
            open(out, "wb").write(get(url))
            print("ok ", s["image"], credit[:120])
        except Exception as e:
            notes.append(f"{s['image']}: failed ({e}) from {src}")
    for n in notes:
        print("!! ", n)


if __name__ == "__main__":
    for d in sys.argv[1:]:
        main(d)
