"""Egna hämtare för europeiska operahus, omgång 2."""
from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from common import Performance, get_text, clean, today_se
from generic import guess_genre

_SKIP = re.compile(r"führung|fuehrung|workshop|einführung|backstage|gutschein|probe\b|guided tour|visite|visita guidata|"
                   r"экскурс|lecture|talk\b|class\b|publikumsgespräch|spielplanpräsentation", re.I)


# ---------------------------------------------------------------- Staatsoper Unter den Linden, Berlin
# Spelplanen visas vecka för vecka: /de/spielplan/<DD-MM-YYYY>/, där varje sida länkar till nästa.

SOB = "https://www.staatsoper-berlin.de"
_SKIP_SOB = re.compile(r"gastspiel in|premierengespräch|einblick|nach\(t\)", re.I)


def parse_sob(html: str) -> tuple[list[Performance], list[str]]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for art in soup.select("article.js-termin"):
        t = art.select_one("time[datetime]")
        a = art.select_one(".termin__title a")
        m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2})", t.get("datetime", "")) if t else None
        if not m or not a:
            continue
        title = clean(a.get_text())
        work = art.select_one(".termin__werkinfo")
        work = clean(work.get_text()) if work else ""
        if not title or _SKIP.search(title) or _SKIP_SOB.search(title):
            continue
        venue = art.select_one(".termin__spielstaette")
        ticket = art.select_one('a[href*="/spielplan/ticket/"]')
        txt = clean(art.get_text(" ")).lower()
        out.append(Performance(
            house_id="staatsoper-berlin", title=title, date=m.group(1), time=f"{m.group(2)}:{m.group(3)}",
            # Under titeln står tonsättaren för operorna ("Giacomo Puccini")
            genre=guess_genre({"title": title, "desc": work, "url": a["href"]}, "Opera" if work else ""),
            venue=clean(venue.get_text()) if venue else "", url=urljoin(SOB, a["href"]),
            ticket_url=urljoin(SOB, ticket["href"]) if ticket else "",
            status="installt" if "entfällt" in txt or "abgesagt" in txt else ("utsalt" if "ausverkauft" in txt else ""),
        ))
    links = sorted({h for h in re.findall(r'href="(/de/spielplan/\d{2}-\d{2}-\d{4}/)"', html)},
                   key=lambda h: h.split("/")[3][6:] + h.split("/")[3][3:5] + h.split("/")[3][:2])
    return out, links


def fetch_sob() -> list[Performance]:
    today = today_se().isoformat()
    out, seen_pages, seen = [], set(), set()
    url = f"{SOB}/de/spielplan/"
    for _ in range(60):
        rows, links = parse_sob(get_text(url))
        seen_pages.add(url)
        for p in rows:
            k = (p.title, p.date, p.time)
            if p.date >= today and k not in seen:
                seen.add(k)
                out.append(p)
        nxt = [urljoin(SOB, h) for h in links if urljoin(SOB, h) not in seen_pages]
        if not nxt:
            break
        url = nxt[0]  # tidigaste veckan som inte är hämtad än
    return out


# ---------------------------------------------------------------- Volksoper Wien
# Månadssidor /spielplan/<monat>-<jahr>.de.html; länkarna finns som data-url på /spielplan/.

VOLKSOPER = "https://www.volksoper.at"


def parse_volksoper(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for art in soup.select("article.event-list-item"):
        h2 = art.select_one("h2.event-title")
        t = art.select_one("time.event-date[datetime]")
        if not h2 or not t:
            continue
        title = clean(h2.get_text())
        tm = art.select_one(".event-date-time span")
        desc = art.select_one(".description-wrapper")
        desc = clean(desc.get_text(" ")) if desc else ""
        if not tm and not desc:  # t.ex. "Frohe Weihnachten!" (stängt)
            continue
        if _SKIP.search(title):
            continue
        a = art.select_one('a[href*="/produktion/"]')
        loc = art.select_one(".event-location")
        ticket = art.select_one('a[href*="shop"], a[href*="ticket"]')
        txt = clean(art.get_text(" ")).lower()
        out.append(Performance(
            house_id="volksoper-wien", title=title, date=t["datetime"][:10],
            time=clean(tm.get_text()) if tm else "",
            genre=guess_genre({"title": title, "genre": desc.split(" von ")[0], "desc": desc}),
            venue=clean(loc.get_text()) if loc else "", url=a["href"] if a else VOLKSOPER + "/spielplan/",
            ticket_url=ticket["href"] if ticket else "",
            status="utsalt" if "ausverkauft" in txt else ("installt" if "abgesagt" in txt else ""),
        ))
    return out


def fetch_volksoper() -> list[Performance]:
    t = today_se()
    first = get_text(VOLKSOPER + "/spielplan/")
    months = sorted(set(re.findall(r'data-url="(/spielplan/[^"/]+-(\d{4})\.de\.html)"', first)))
    out, seen = [], set()
    for path, _year in months:
        if "saison" in path:
            continue
        rows = parse_volksoper(get_text(urljoin(VOLKSOPER, path)))
        if rows and max(p.date for p in rows) < t.isoformat():
            continue
        for p in rows:
            k = (p.title, p.date, p.time)
            if p.date >= t.isoformat() and k not in seen:
                seen.add(k)
                out.append(p)
    return sorted(out, key=lambda p: (p.date, p.time))


# ---------------------------------------------------------------- Magyar Állami Operaház, Budapest
# Programmet månad för månad: /en/programme/?y=<år>&m=<månad>. Datum och klockslag står i länken.

OPERA_HU = "https://www.opera.hu"
_HU_GENRES = {"opera": "Opera", "singspiel": "Opera", "oratorio": "Konsert", "concert": "Konsert",
              "classical ballet": "Balett/dans", "contemporary": "Balett/dans", "ballet": "Balett/dans",
              "youth programme": "Barn & unga", "children": "Barn & unga", "operetta": "Operett", "musical": "Musikal"}


def parse_opera_hu(html: str) -> list[Performance]:
    # Posterna ligger i <template>, vars text BeautifulSoup annars hoppar över
    soup = BeautifulSoup(re.sub(r"</?template>", "", html), "lxml")
    out = []
    for art in soup.select("wt-event article.post, article.post"):
        a = art.select_one("a.post-title-link")
        m = re.search(r"-(\d{4}-\d{2}-\d{2})-(\d{2})(\d{2})/?$", a["href"]) if a else None
        if not m:
            continue
        title = clean(a.get_text())
        tags = [clean(t.get_text()).lower() for t in art.select(".post-category .tag:not(.tag--age)")]
        if not title or _SKIP.search(title):
            continue
        genre = next((_HU_GENRES[t] for t in tags if t in _HU_GENRES), "")
        loc = art.select_one(".post-location-name")
        author = art.select_one(".post-author")
        out.append(Performance(
            house_id="magyar-allami-operahaz", title=title, date=m.group(1), time=f"{m.group(2)}:{m.group(3)}",
            genre=genre or guess_genre({"title": title, "genre": " ".join(tags),
                                        "desc": clean(author.get_text()) if author else ""}),
            venue=clean(loc.get_text()) if loc else "", url=urljoin(OPERA_HU, a["href"]),
        ))
    return out


def fetch_opera_hu() -> list[Performance]:
    t = today_se()
    y, mo = t.year, t.month
    out, seen, empty = [], set(), 0
    for _ in range(12):
        rows = parse_opera_hu(get_text(f"{OPERA_HU}/en/programme/?y={y}&m={mo}"))
        empty = 0 if rows else empty + 1
        if empty >= 2:
            break
        for p in rows:
            k = (p.url,)
            if p.date >= t.isoformat() and k not in seen:
                seen.add(k)
                out.append(p)
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- Teatro Massimo, Palermo
# Kalendersidan har alla föreställningar sedan 2019 inbäddade som en JS-lista ("let events = [...]").

MASSIMO = "https://www.teatromassimo.it"
_MASSIMO_CATS = {"opere": "Opera", "balletti": "Balett/dans", "concerti": "Konsert", "formazioni-giovanili": "Konsert",
                 "educational": "Barn & unga", "altre-attivita": "Övrigt"}
_MASSIMO_SKIP = re.compile(r"laboratori|visita|incontro|conferenz|masterclass|prova aperta|guida all", re.I)


def parse_massimo(html: str) -> list[Performance]:
    import json
    m = re.search(r"let events = (\[)", html)
    if not m:
        return []
    events, _ = json.JSONDecoder().raw_decode(html[m.start(1):])
    out = []
    for e in events:
        cat = e.get("category_slug") or ""
        title = clean(e.get("title"))
        if cat not in _MASSIMO_CATS or not title or _SKIP.search(title) or _MASSIMO_SKIP.search(title):
            continue  # "Vi racconto l'opera" och "Invito all'ascolto" är introduktioner/föredrag
        try:
            date = f"{int(e['year']):04d}-{int(e['month']):02d}-{int(e['day']):02d}"
        except (KeyError, ValueError, TypeError):
            continue
        tm = e.get("time") or ""
        out.append(Performance(
            house_id="teatro-massimo", title=title, date=date, time=tm if re.match(r"\d{2}:\d{2}$", tm) else "",
            genre=_MASSIMO_CATS[cat], venue=clean(e.get("turn") or "").removesuffix(" ") if "Sala" in (e.get("turn") or "")
            else clean(e.get("place")), url=e.get("permalink") or MASSIMO + "/calendario/",
        ))
    return out


def fetch_massimo() -> list[Performance]:
    today = today_se().isoformat()
    return [p for p in parse_massimo(get_text(MASSIMO + "/calendario/")) if p.date >= today]


# ---------------------------------------------------------------- English National Opera, London
# "What's on" länkar till /events/<produktion>/; varje produktionssida har alla datum i <script id="json-data">.

ENO = "https://www.eno.org"


def parse_eno_event(html: str, url: str) -> list[Performance]:
    import json
    m = re.search(r'<script id="json-data"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return []
    try:
        rows = json.loads(m.group(1))
    except ValueError:
        return []
    if not isinstance(rows, list):  # produktioner utan datum har "false"
        return []
    soup = BeautifulSoup(html, "lxml")
    loc = soup.select_one(".event-title__venue-location") or soup.select_one(".event-title__venue")
    venue = clean(loc.get_text()) if loc else ""
    out = []
    for r in rows:
        dm = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2})", r.get("raw_date") or "")
        title = clean(r.get("event_name"))
        if not dm or not title:
            continue
        ticket = r.get("url") or ""
        out.append(Performance(
            house_id="english-national-opera", title=title, date=dm.group(1), time=f"{dm.group(2)}:{dm.group(3)}",
            genre=guess_genre({"title": title, "url": url}, "Opera"), venue=venue, url=url,
            ticket_url=("https:" + ticket) if ticket.startswith("//") else ticket,
            status="utsalt" if (r.get("availability") or "") in ("sold-out", "sold_out") else "",
        ))
    return out


def fetch_eno() -> list[Performance]:
    today = today_se().isoformat()
    hub = get_text(ENO + "/whats-on/")
    links = sorted(set(re.findall(r'href="(https://www\.eno\.org/events/[a-z0-9-]+/)"', hub)))
    out, seen = [], set()
    for url in links:
        if "relaxed-programme" in url:  # samlingssida för föreställningar som redan finns under sin produktion
            continue
        for p in parse_eno_event(get_text(url), url):
            k = (p.title, p.date, p.time)
            if p.date >= today and k not in seen:
                seen.add(k)
                out.append(p)
    return out


# ---------------------------------------------------------------- Salzburger Festspiele
# Kalendern hämtas från festspelens eget JSON-API (POST med tom fråga ger alla kommande evenemang).

SALZBURG = "https://www.salzburgerfestspiele.at"
_SF_TYPES = {"OPER": "Opera", "KONZERT": "Konzert", "TANZ": "Balett/dans", "SCHAUSPIEL": "Övrigt",
             "JUGEND": "Barn & unga", "KINDER": "Barn & unga", "SONDERVERANSTALTUNG": "Övrigt"}
_SF_ORGANISERS = re.compile(r"Salzburger Festspielfonds|Osterfestspiele|Stiftung Mozarteum", re.I)


def parse_salzburg(events: list[dict]) -> list[Performance]:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Vienna")
    out = []
    for e in events:
        typ = (e.get("type") or "").upper()
        title = clean(e.get("title"))
        if not title or typ == "FÜHRUNG" or e.get("rehearsal") or _SKIP.search(title):
            continue
        # Festspelhusen hyrs ut året runt; bara festspelen själva (sommar, pingst, påsk, Mozartwoche) tas med
        if not _SF_ORGANISERS.search(e.get("customer_entity_full_name") or ""):
            continue
        try:
            dt = datetime.fromisoformat((e.get("start") or "").replace("Z", "+00:00")).astimezone(tz)
        except ValueError:
            continue
        cats = e.get("categories") or []
        genre = _SF_TYPES.get(typ, "").replace("Konzert", "Konsert") or guess_genre({"title": title, "genre": typ})
        out.append(Performance(
            house_id="salzburger-festspiele", title=title, date=dt.date().isoformat(), time=dt.strftime("%H:%M"),
            genre=genre, venue=clean(e.get("location")),
            url=e.get("link") or f"{SALZBURG}/karten/kalender", note="premiere" if e.get("premiere") else "",
            status="utsalt" if cats and all(c.get("sold_out") for c in cats) else "",
        ))
    return out


def fetch_salzburg() -> list[Performance]:
    import json
    from common import get  # noqa: F401  (samma session och User-Agent)
    import common
    resp = common._session.post(f"{SALZBURG}/vue/calendar/de/events", data="{}", timeout=common.TIMEOUT,
                                headers={"Content-Type": "application/json", "Accept": "application/json"})
    resp.raise_for_status()
    today = today_se().isoformat()
    return [p for p in parse_salzburg(json.loads(resp.text)) if p.date >= today]


# ---------------------------------------------------------------- Glyndebourne
# Webbplatsens kalender-JSON (datum → föreställningar). Den visar det som går att boka; festivalen
# kommer med när biljettsläppet öppnar.

GLYNDEBOURNE = "https://www.glyndebourne.com"


def parse_glyndebourne(data: dict) -> list[Performance]:
    out = []
    for day in (data or {}).values():
        for e in day or []:
            m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2})", e.get("date") or "")
            title = clean(e.get("title"))
            if not m or not title or _SKIP.search(title):
                continue
            composer = clean(e.get("composer"))
            out.append(Performance(
                house_id="glyndebourne", title=title, date=m.group(1), time=f"{m.group(2)}:{m.group(3)}",
                genre=guess_genre({"title": title, "desc": composer, "url": e.get("permalink") or ""},
                                  "Opera" if composer and len(composer.split()) <= 4 else ""),
                url=e.get("permalink") or GLYNDEBOURNE, ticket_url=e.get("booking_link") or "",
                status="" if str(e.get("sellable")).lower() == "true" else "utsalt",
            ))
    return out


def fetch_glyndebourne() -> list[Performance]:
    from common import get_json
    today = today_se().isoformat()
    data = get_json(GLYNDEBOURNE + "/wp-content/themes/glyndebourne/ajax/events-calendar.php")
    return [p for p in parse_glyndebourne(data) if p.date >= today]


# ---------------------------------------------------------------- Михайловский театр, Sankt Petersburg
# Månadssidor /afisha/performances/<år>/<månad>/ med sidnumrering ?PAGEN_1=<n> (20 kort per sida).

MIKHAILOVSKY = "https://mikhailovsky.ru"
_RU_GENRE = [("балет", "Balett/dans"), ("оперетт", "Operett"), ("опера", "Opera"), ("концерт", "Konsert"),
             ("мюзикл", "Musikal"), ("детск", "Barn & unga"), ("сказк", "Barn & unga")]


def _ru_genre(text: str) -> str:
    t = text.lower()
    return next((g for k, g in _RU_GENRE if k in t), "")


def parse_mikhailovsky(html: str, year: int, month: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for c in soup.select("div.card.js-card"):
        day = c.select_one(".card__day")
        a = c.select_one(".card__title-wrap h2 a")
        if not day or not a or not day.get_text(strip=True).isdigit():
            continue
        tm = re.search(r"(\d{1,2}):(\d{2})", c.select_one(".card__time").get_text(" ") if c.select_one(".card__time") else "")
        title = clean(a.get_text())
        if _SKIP.search(title):
            continue
        items = [clean(li.get_text(" ")) for li in c.select(".card__list")[0].select(".card__item")] if c.select(".card__list") else []
        ticket = c.select_one('a[href*="/buy_now/"]')
        txt = clean(c.get_text(" ")).lower()
        out.append(Performance(
            house_id="mikhailovsky", title=title, date=f"{year:04d}-{month:02d}-{int(day.get_text(strip=True)):02d}",
            time=f"{int(tm.group(1)):02d}:{tm.group(2)}" if tm else "",
            genre=_ru_genre(" ".join(items[:1])) or guess_genre({"title": title, "desc": " ".join(items)}),
            url=urljoin(MIKHAILOVSKY, a["href"]), ticket_url=urljoin(MIKHAILOVSKY, ticket["href"]) if ticket else "",
            status="installt" if "отмен" in txt else ("utsalt" if "продан" in txt else ""),
        ))
    return out


def fetch_mikhailovsky() -> list[Performance]:
    t = today_se()
    y, mo = t.year, t.month
    out, seen = [], set()
    for _ in range(8):
        found = False
        for page in range(1, 10):
            url = f"{MIKHAILOVSKY}/afisha/performances/{y}/{mo}/" + (f"?PAGEN_1={page}" if page > 1 else "")
            rows = [p for p in parse_mikhailovsky(get_text(url), y, mo) if p.url not in seen]
            if not rows:
                break
            found = True
            for p in rows:
                seen.add(p.url)
                if p.date >= t.isoformat():
                    out.append(p)
        if not found and out:
            break
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- НОВАТ, Novosibirsk
# Afischan per månad /afisha/performances/<år>/<månad>/: varje föreställning är ett .info-day-block
# ("02 Ср, 19:00 декабря") följt av ett .poster-item.

NOVAT = "https://novat.ru"
_RU_MONTHS_GEN = ["январ", "феврал", "март", "апрел", "ма", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"]


_EN_MON_ABBR = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9,
                "oct": 10, "nov": 11, "dec": 12}


def _ru_month(word: str) -> int:
    w = word.lower()
    if w[:3] in _EN_MON_ABBR:  # engelska versionen av sidan
        return _EN_MON_ABBR[w[:3]]
    for i, stem in sorted(enumerate(_RU_MONTHS_GEN), key=lambda x: -len(x[1])):
        if w.startswith(stem):
            return i + 1
    return 0


def parse_novat(html: str, today) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for info in soup.select(".info-day"):
        item = info.find_next(class_="poster-item")
        a = item.select_one("a.poster-item__title") if item else None
        m = re.search(r"(\d{1,2})\D+?(\d{1,2}):(\d{2})\s+([A-Za-zА-Яа-яё]+)", info.get_text(" ", strip=True))
        if not a or not m:
            continue
        mo = _ru_month(m.group(4))
        if not mo:
            continue
        y = today.year + (1 if mo < today.month - 1 else 0)
        title = clean(a.get_text())
        place = info.select_one(".info-item--right")
        place = clean(place.get_text()) if place else ""
        if place.lower().startswith("экскурс") or _SKIP.search(title):
            continue
        desc = item.select_one(".actors")
        desc = clean(desc.get_text(" ")) if desc else ""
        out.append(Performance(
            house_id="novat", title=title, date=f"{y:04d}-{mo:02d}-{int(m.group(1)):02d}",
            time=f"{int(m.group(2)):02d}:{m.group(3)}",
            genre=_ru_genre(desc.split(" музыка")[0]) or guess_genre({"title": title, "desc": desc}),
            venue=place, url=urljoin(NOVAT, a["href"]),
        ))
    return out


def fetch_novat() -> list[Performance]:
    t = today_se()
    y, mo = t.year, t.month
    out, seen = [], set()
    for _ in range(8):
        rows = parse_novat(get_text(f"{NOVAT}/afisha/performances/{y}/{mo}/"), t)
        new = [p for p in rows if p.url not in seen]
        if not new and out:
            break
        for p in new:
            seen.add(p.url)
            if p.date >= t.isoformat():
                out.append(p)
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- Teatro Regio Torino
# Kalenderns JSON per år: /data/c/<år>?_format=json, en post per dag ("MM-DD-YYYY") med HTML där
# varje föreställning är "<tid><br/> <div class=category-label>…</div> <a href=…>Titel</a> [biljettlänk]".

REGIO = "https://www.teatroregio.torino.it"
_REGIO_CATS = [("opera", "Opera"), ("ballett", "Balett/dans"), ("danza", "Balett/dans"), ("concert", "Konsert"),
               ("famigli", "Barn & unga"), ("ragazzi", "Barn & unga"), ("scuol", "Barn & unga")]
_REGIO_SKIP = re.compile(r"visit|incontr|conferenz|laborator|prova aperta|anteprima giovani", re.I)


def parse_regio(days: list[dict]) -> list[Performance]:
    out = []
    for d in days or []:
        dm = re.match(r"(\d{2})-(\d{2})-(\d{4})$", d.get("date") or "")
        if not dm:
            continue
        date = f"{dm.group(3)}-{dm.group(1)}-{dm.group(2)}"
        html = d.get("content") or ""
        # En dag kan ha flera föreställningar: dela vid varje klockslag i början av ett block
        for part in re.split(r"(?=(?:^|<br />\s*)\d{1,2}[:.]\d{2}<br)", html):
            tm = re.search(r"(\d{1,2})[:.](\d{2})<br", part)
            frag = BeautifulSoup(part, "lxml")
            a = next((x for x in frag.select("a[href]") if "calendar-activity-tickets" not in (x.get("class") or [])), None)
            if not tm or not a:
                continue
            title = clean(a.get_text())
            cat_el = frag.select_one(".category-label")
            cat = clean(cat_el.get_text()) if cat_el else clean(d.get("category"))
            if not title or _SKIP.search(title) or _REGIO_SKIP.search(title + " " + cat):
                continue
            ticket = frag.select_one("a.calendar-activity-tickets")
            # Kategorin är ofta "Opera e balletto": titeln avgör först, sedan kategorin
            genre = guess_genre({"title": title})
            if genre == "Övrigt":
                genre = next((g for k, g in _REGIO_CATS if k in cat.lower()), "") or guess_genre({"title": title, "genre": cat})
            out.append(Performance(
                house_id="teatro-regio-torino", title=title, date=date, time=f"{int(tm.group(1)):02d}:{tm.group(2)}",
                genre=genre, url=urljoin(REGIO, a["href"]), ticket_url=ticket["href"] if ticket else "",
            ))
    return out


def fetch_regio() -> list[Performance]:
    from common import get_json
    t = today_se()
    out = []
    for y in (t.year, t.year + 1):
        try:
            out += parse_regio(get_json(f"{REGIO}/data/c/{y}?_format=json"))
        except Exception:
            if y == t.year:
                raise
    return [p for p in out if p.date >= t.isoformat()]


# ---------------------------------------------------------------- Татарский театр оперы и балета им. Джалиля, Kazan
# Afischan /playbill/ (Bitrix, sidnumrering ?PAGEN_1=<n>): kort .poster-item med dag, månad (genitiv) och tid.

KAZAN = "https://kazan-opera.ru"


def parse_kazan(html: str, today) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select("div.poster-item"):
        a = it.select_one("a.poster-item__info-name")
        num = it.select_one(".poster-item__date-number")
        mon = it.select_one(".poster-item__date-month")
        day = it.select_one(".poster-item__date-day")
        if not a or not num or not mon or not num.get_text(strip=True).isdigit():
            continue
        mo = _ru_month(clean(mon.get_text()))
        if not mo:
            continue
        ym = re.search(r"-\d{1,2}-(\d{2})-(\d{4})/?$", a["href"])
        y = int(ym.group(2)) if ym and int(ym.group(1)) == mo else today.year + (1 if mo < today.month - 1 else 0)
        tm = re.search(r"(\d{1,2}):(\d{2})", day.get_text(" ") if day else "")
        title = clean(a.get_text())
        kind = it.select_one(".poster-item__footer-top")
        kind = clean(kind.get_text()) if kind else ""
        if not title or _SKIP.search(title) or re.search(r"репетиц|экскурс|лекци|встреч", title + " " + kind, re.I):
            continue
        tick = it.select_one(".poster-item__footer-ticket")
        tick = clean(tick.get_text()).lower() if tick else ""
        out.append(Performance(
            house_id="tatar-opera", title=title, date=f"{y:04d}-{mo:02d}-{int(num.get_text(strip=True)):02d}",
            time=f"{int(tm.group(1)):02d}:{tm.group(2)}" if tm else "",
            genre=_ru_genre(kind) or guess_genre({"title": title, "desc": kind}),
            url=urljoin(KAZAN, a["href"]), status="utsalt" if "нет" in tick else "",
        ))
    return out


def fetch_kazan() -> list[Performance]:
    t = today_se()
    out, seen = [], set()
    for page in range(1, 15):
        rows = [p for p in parse_kazan(get_text(f"{KAZAN}/playbill/" + (f"?PAGEN_1={page}" if page > 1 else "")), t)
                if p.url not in seen]
        if not rows:
            break
        for p in rows:
            seen.add(p.url)
            if p.date >= t.isoformat():
                out.append(p)
    return out


CUSTOM2 = {
    "tatar-opera": fetch_kazan,
    "teatro-regio-torino": fetch_regio,
    "novat": fetch_novat,
    "mikhailovsky": fetch_mikhailovsky,
    "glyndebourne": fetch_glyndebourne,
    "salzburger-festspiele": fetch_salzburg,
    "english-national-opera": fetch_eno,
    "teatro-massimo": fetch_massimo,
    "magyar-allami-operahaz": fetch_opera_hu,
    "volksoper-wien": fetch_volksoper,
    "staatsoper-berlin": fetch_sob,
}
