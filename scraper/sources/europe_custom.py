"""Egna hämtare för europeiska operahus vars webbplatser inte fungerar med den generella hämtaren."""
from __future__ import annotations

import json
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from datetime import datetime, timezone, timedelta
import time as _time

from common import Performance, get_text, get_json, clean, today_se
from generic import guess_genre

# ---------------------------------------------------------------- Oper Köln

KOELN = "https://www.oper.koeln"
_KOELN_START = re.compile(r"(\d{4}-\d{2}-\d{2})(?:CES?T|T)(\d{1,2}):(\d{2})")


def parse_koeln(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for li in soup.select("li.s-bko-activity"):
        a = li.select_one('a[href*="/produktion/"]') or li.select_one("a[href]")
        label = li.select_one(".s-js-production-label")
        title = clean(label.get_text()) if label else (clean(a.get_text()) if a else "")
        day = li.select_one("time.s-bko-activity__datetime")
        date = (day.get("datetime") or "")[:10] if day else ""
        time = ""
        for t in li.select("time[datetime]"):
            m = _KOELN_START.match(t.get("datetime", ""))
            if m and "CE" in t.get("datetime", ""):
                date, time = m.group(1), f"{int(m.group(2)):02d}:{m.group(3)}"
                break
        if not title or not re.match(r"\d{4}-\d{2}-\d{2}$", date):
            continue
        ticket = li.select_one('a[href*="shop.oper.koeln"]')
        subtitle = li.select_one(".field--name-text-2")
        ev = {"title": title, "desc": clean(subtitle.get_text()) if subtitle else "",
              "url": urljoin(KOELN, a["href"]) if a else ""}
        txt = clean(li.get_text(" ")).lower()
        out.append(Performance(
            house_id="oper-koeln", title=title, date=date, time=time, genre=guess_genre(ev),
            url=ev["url"] or KOELN, ticket_url=ticket["href"] if ticket else "",
            status="utsalt" if "ausverkauft" in txt else ("installt" if "abgesagt" in txt else ""),
        ))
    return out


def fetch_koeln() -> list[Performance]:
    today = today_se().isoformat()
    out, seen = [], set()
    for page in range(0, 12):
        html = get_text(f"{KOELN}/programm" + (f"?page={page}" if page else ""))
        rows = parse_koeln(html)
        if not rows:
            break
        new = [p for p in rows if (p.title, p.date, p.time) not in seen]
        if not new:
            break
        for p in new:
            seen.add((p.title, p.date, p.time))
        out += [p for p in new if p.date >= today]
    return out


# ---------------------------------------------------------------- Wiener Staatsoper

WSO = "https://www.wiener-staatsoper.at"
_DE_MONTHS = ["januar", "februar", "maerz", "april", "mai", "juni", "juli", "august", "september", "oktober",
              "november", "dezember"]
_SKIP_WSO = re.compile(r"workshop|führung|einführung|ballet class|probe|matinee zur|backstage", re.I)


def parse_wso(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for group in soup.select("div.event-group"):
        dc = group.select_one(".date-col")
        times = re.findall(r"(\d{1,2}):(\d{2})\s*[—–-]", dc.get_text(" ")) if dc else []
        items = group.select("div.event-list-item[id^=eventItem]")
        for i, it in enumerate(items):
            a = it.select_one('a[href*="/kalender/detail/"]')
            if not a:
                continue
            m = re.search(r"/(\d{4}-\d{2}-\d{2})/?$", a["href"])
            title_el = it.select_one(".event-title")
            title = clean(title_el.get_text()) if title_el else clean(a.get_text())
            genre_el = it.select_one(".event-genre")
            genre_txt = clean(genre_el.get_text()) if genre_el else ""
            if not m or not title or _SKIP_WSO.search(title + " " + genre_txt):
                continue
            time = f"{int(times[i][0]):02d}:{times[i][1]}" if i < len(times) else ""
            room = it.select_one(".event-room")
            txt = clean(it.get_text(" ")).lower()
            out.append(Performance(
                house_id="wiener-staatsoper", title=title, date=m.group(1), time=time,
                genre=guess_genre({"title": title, "genre": genre_txt, "url": a["href"]}),
                venue=clean(room.get_text()) if room else "", url=urljoin(WSO, a["href"]),
                status="installt" if "abgesagt" in txt else ("utsalt" if "ausverkauft" in txt else ""),
            ))
    return out


def fetch_wso() -> list[Performance]:
    t = today_se()
    out = []
    y, mo = t.year, t.month
    for _ in range(10):
        try:
            html = get_text(f"{WSO}/kalender/{y}/{_DE_MONTHS[mo - 1]}/")
        except Exception:
            if out:
                break
            raise
        out += [p for p in parse_wso(html) if p.date >= t.isoformat()]
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- Opéra national de Paris

PARIS = "https://www.operadeparis.fr"
_XHR = {"X-Requested-With": "XMLHttpRequest", "Accept": "application/json"}


def paris_rows(items: list[dict]) -> list[Performance]:
    out = []
    for x in items:
        dt = x.get("next_performance_date") or ""
        m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2})", dt)
        title = clean(x.get("title"))
        if not m or not title:
            continue
        tags = " ".join(clean(t.get("text")) for t in x.get("tags") or []).lower()
        status = "installt" if x.get("is_canceled") else ("utsalt" if "complet" in tags else
                                                          ("fa-biljetter" if "dernières places" in tags else ""))
        ticket = next((b.get("url") for b in x.get("buttons") or [] if "billetterie" in (b.get("url") or "")), "")
        sub = clean(x.get("sub_title"))
        out.append(Performance(
            house_id="opera-de-paris", title=title, date=m.group(1), time=f"{m.group(2)}:{m.group(3)}",
            genre=guess_genre({"title": title, "genre": x.get("genre") or "", "desc": sub}),
            venue=clean(x.get("venue")), url=x.get("full_url") or PARIS, ticket_url=ticket, status=status,
        ))
    return out


def fetch_paris() -> list[Performance]:
    t = today_se()
    start = int(datetime(t.year, t.month, t.day, tzinfo=timezone.utc).timestamp())
    end = start + 86400 * 400
    days = get_json(f"{PARIS}/ajax/agenda/schedule/dates-{start}+{end}", headers=_XHR)
    out = []
    for d in days:
        day = d.get("date") if isinstance(d, dict) else None
        if not day:
            continue
        ts = int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())
        page = 1
        while True:
            j = get_json(f"{PARIS}/ajax/agenda/details/dates-{ts}+{ts}?page={page}", headers=_XHR)
            out += [p for p in paris_rows(j.get("data") or []) if p.date == day]
            pg = (j.get("meta") or {}).get("pagination") or {}
            if page >= int(pg.get("total_page") or 1) or page >= 5:
                break
            page += 1
        _time.sleep(0.2)
    return out


# ---------------------------------------------------------------- Royal Opera House (Royal Ballet and Opera)

ROH = "https://www.rbo.org.uk"
_ROH_SKIP_TAGS = {"Tours", "Rehearsals", "Workshops and activities", "Cinema broadcasts", "Talks and conversations",
                  "Talks", "Friends Rehearsals"}


def _dehydrated(html: str) -> dict:
    i = html.find("__REACT_QUERY_DEHYDRATED_STATE__")
    if i < 0:
        return {}
    j = html.find("{", i)
    obj, _ = json.JSONDecoder().raw_decode(html[j:])
    return obj


def parse_roh(html: str) -> list[Performance]:
    state = _dehydrated(html)
    out = []
    for q in state.get("queries", []):
        data = ((q.get("state") or {}).get("data") or {}).get("events") or {}
        if not isinstance(data, dict) or "events" not in data:
            continue
        tag_names = {t.get("id"): t.get("title", "") for t in data.get("tags") or []}
        loc_names = {l.get("id"): l.get("title", "") for l in data.get("locations") or []}
        for e in data["events"]:
            if e.get("isHiddenFromTicketsAndEvents"):
                continue
            tags = {tag_names.get(t, "") for t in e.get("tags") or []}
            locs = [loc_names.get(l, "") for l in e.get("locations") or []]
            title = clean(e.get("title"))
            if not title or tags & _ROH_SKIP_TAGS or "Cinema" in locs or re.search(r"rehearsal|tour\b", title, re.I):
                continue
            if "Ballet and dance" in tags:
                genre = "Balett/dans"
            elif "Family events" in tags:
                genre = "Barn & unga"
            elif "Opera and music" in tags:
                genre = guess_genre({"title": title}, "Opera")
            else:
                genre = guess_genre({"title": title, "desc": clean(e.get("description"))})
            path = e.get("productionPageUrl") or (f"/event/{e['slug']}" if e.get("slug") else "")
            venue = next((l for l in locs if l and l != "Royal Opera House"), "")
            for perf in e.get("performances") or []:
                m = re.match(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})", perf.get("date") or "")
                if not m:
                    continue
                out.append(Performance(
                    house_id="royal-opera-house", title=title, date=m.group(1), time=f"{m.group(2)}:{m.group(3)}",
                    genre=genre, venue=venue, url=urljoin(ROH, path) if path else ROH + "/tickets-and-events",
                    status="installt" if e.get("isCancelled") else "",
                ))
    return out


def fetch_roh() -> list[Performance]:
    today = today_se().isoformat()
    out, seen = [], set()
    for page in range(1, 6):
        rows = parse_roh(get_text(f"{ROH}/tickets-and-events" + (f"?page={page}" if page > 1 else "")))
        new = [p for p in rows if (p.title, p.date, p.time) not in seen]
        if not new:
            break
        for p in new:
            seen.add((p.title, p.date, p.time))
        out += [p for p in new if p.date >= today]
    return out


CUSTOM = {
    "royal-opera-house": fetch_roh,
    "opera-de-paris": fetch_paris,
    "oper-koeln": fetch_koeln,
    "wiener-staatsoper": fetch_wso,
}
