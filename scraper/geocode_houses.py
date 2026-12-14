#!/usr/bin/env python3
"""
Bygger data/hus-koordinater.json: en position per operahus, för appens karta och "Nära mig".

Källa: OpenStreetMap via Nominatim (ODbL), en fråga per hus med en dryg sekunds paus, enligt Nominatims regler
(https://operations.osmfoundation.org/policies/nominatim/). Husen flyttar inte, så filen görs bara om när hus läggs
till; run.py läser filen och frågar aldrig själv:

  python3 scraper/geocode_houses.py           # bara hus som saknas i filen
  python3 scraper/geocode_houses.py --all     # alla hus igen

Hittas inte huset (eller ligger träffen långt från orten) används ortens position, märkt approx.
Positioner kan rättas för hand i HAND nedan; de skrivs då över filens värden.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from houses import HOUSES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "hus-koordinater.json"
URL = "https://nominatim.openstreetmap.org/search"
UA = "european-opera-performances-geocoder/1.0 (+https://github.com/stalbin/european-opera-performances)"
MAX_KM = 25  # en träff längre bort från orten än så räknas som fel

# Rättelser för hand: id -> (lat, lon)
HAND: dict[str, tuple[float, float]] = {
    "den-norske-opera": (59.9075, 10.7531), "arena-di-verona": (45.4390, 10.9944),
    "bayreuther-festspiele": (49.9597, 11.5794), "narodni-divadlo": (50.0811, 14.4134),
    "greek-national-opera": (37.9406, 23.6918), "staatsoper-stuttgart": (48.7809, 9.1856),
    "aalto-essen": (51.4426, 7.0116), "bregenzer-festspiele": (47.5050, 9.7376),
    "capitole-toulouse": (43.6045, 1.4437), "opera-bordeaux": (44.8425, -0.5743),
    "opera-du-rhin": (48.5860, 7.7502), "opera-ballet-vlaanderen": (51.2173, 4.4130),
    "islenska-operan": (64.1504, -21.9325), "welsh-national-opera": (51.4650, -3.1631),
    "bergen-nasjonale-opera": (60.3886, 5.3283), "tso": (63.4335, 10.3990),
    "landestheater-linz": (48.2985, 14.2915), "rossini-opera-festival": (43.9105, 12.9128),
    "wexford-festival-opera": (52.3382, -6.4622), "dob-istanbul": (41.0373, 28.9867),
    "stanislavsky": (55.7652, 37.6100), "novat": (55.0310, 82.9235), "opera-lviv": (49.8441, 24.0263),
    "bolshoi-belarus": (53.9105, 27.5617), "opera-cluj": (46.7697, 23.5970), "tatar-opera": (55.7920, 49.1150),
    "ural-opera": (56.8386, 60.6160),
}

_last = 0.0


def search(q: str, country: str) -> tuple[float, float] | None:
    global _last
    wait = 1.2 - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    _last = time.time()
    cc = {"UK": "gb", "EL": "gr"}.get(country, country.lower())
    try:
        r = requests.get(URL, params={"q": q, "format": "jsonv2", "limit": 1, "countrycodes": cc},
                         headers={"User-Agent": UA, "Accept-Language": "en"}, timeout=30)
    except requests.RequestException as e:
        print(f"  fel: {e}", file=sys.stderr)
        return None
    if r.status_code in (403, 429):
        sys.exit(f"Nominatim svarade {r.status_code}: avbryter (försök igen senare)")
    if r.status_code != 200:
        return None
    hits = r.json()
    return (float(hits[0]["lat"]), float(hits[0]["lon"])) if hits else None


def km(a: tuple[float, float], b: tuple[float, float]) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def main() -> int:
    redo = "--all" in sys.argv
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    out: dict[str, dict] = {}
    cities: dict[tuple[str, str], tuple[float, float] | None] = {}
    for h in HOUSES:
        hid = h["id"]
        if hid in HAND:
            out[hid] = {"lat": HAND[hid][0], "lon": HAND[hid][1]}
            continue
        if hid in old and not redo:
            out[hid] = old[hid]
            continue
        ck = (h["city"], h["country"])
        if ck not in cities:
            cities[ck] = search(h["city"], h["country"])
        city = cities[ck]
        hit = search(f"{h['name']}, {h['city']}", h["country"])
        if hit and city and km(hit, city) > MAX_KM:
            print(f"  {hid}: träffen ligger {km(hit, city):.0f} km från {h['city']}, använder orten")
            hit = None
        if hit:
            out[hid] = {"lat": round(hit[0], 5), "lon": round(hit[1], 5)}
        elif city:
            out[hid] = {"lat": round(city[0], 5), "lon": round(city[1], 5), "approx": True}
        else:
            print(f"  {hid}: hittades inte")
            continue
        print(f"{hid:<32} {out[hid]}")
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    exact = sum(1 for v in out.values() if not v.get("approx"))
    print(f"{len(out)} av {len(HOUSES)} hus: {exact} på huset, {len(out) - exact} på orten -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
