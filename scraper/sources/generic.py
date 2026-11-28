"""Generell hämtare för operahus som publicerar sina föreställningar i ett
standardformat på webbplatsen. Tre sätt prövas, i den här ordningen:

1. JSON-LD (schema.org Event, TheaterEvent, MusicEvent, DanceEvent ...)
2. Microdata (itemtype="https://schema.org/Event")
3. Kort med <time datetime="..."> och en rubrik eller länk i närheten

Hämtaren börjar på husets kalendersidor (CALENDARS i houses_europe.py). Hittas
inga föreställningar där letar den upp kalenderlänkar på startsidan, och som
sista utväg besöker den ett begränsat antal föreställningssidor och letar
efter JSON-LD där.
"""
from __future__ import annotations

import json
import re
import time as _time
from datetime import datetime, date
from urllib.parse import urljoin, urlparse
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from common import Performance, get_text, clean, today_se

EVENT_TYPES = {"event", "theaterevent", "musicevent", "danceevent", "childrensevent", "festival",
               "comedyevent", "screeningevent", "educationevent", "socialevent", "visualartsevent"}

# Ord i länkar/länktexter som tyder på en kalender eller ett spelschema, på många språk
CAL_WORDS = re.compile(
    r"spielplan|kalender|kalendar|calendar|calendrier|calendario|calendari\b|programm|programme|program|"
    r"programación|programmazione|programação|agenda|repertoire|repertoar|repertuar|repertoár|repertório|"
    r"what-?s-?on|whats_on|tickets-and-events|saison|season|stagione|temporada|seizoen|sezon|"
    r"afisha|афиша|playbill|műsor|musor|plakát|kalendarium|vorstellungen|spectacles|takvim|etkinlik|"
    r"raspored|repertoar|програма|программа|розклад",
    re.I,
)
# Länkar som inte är föreställningar
SKIP_LINK = re.compile(
    r"/(login|logout|account|konto|cart|warenkorb|panier|carrello|basket|search|suche|recherche|newsletter|"
    r"presse|press|jobs?|karriere|career|kontakt|contact|impressum|privacy|datenschutz|cookies?|faq|shop|"
    r"gutschein|voucher|gift|abonnement|abo|subscription|donat|spenden|friends|freunde)\b|"
    r"\.(pdf|jpe?g|png|gif|svg|zip|ics)$|^mailto:|^tel:|^javascript:",
    re.I,
)

MAX_DETAIL_PAGES = 30
POLITE_DELAY = 0.4
TIME_BUDGET = 150  # sekunder per hus


# ---------------------------------------------------------------- tolkning

def _types(obj: dict) -> set[str]:
    t = obj.get("@type")
    if isinstance(t, str):
        return {t.lower()}
    if isinstance(t, list):
        return {str(x).lower() for x in t}
    return set()


def _walk(obj):
    """Alla objekt i ett JSON-LD-träd (inkl. @graph, listor och itemListElement)."""
    if isinstance(obj, list):
        for x in obj:
            yield from _walk(x)
    elif isinstance(obj, dict):
        yield obj
        for k, v in obj.items():
            if isinstance(v, (dict, list)) and k not in ("location", "offers", "performer", "organizer", "image"):
                yield from _walk(v)


def jsonld_objects(html: str) -> list[dict]:
    out = []
    for m in re.finditer(r"<script[^>]*type\s*=\s*['\"]?application/ld\+json['\"]?[^>]*>(.*?)</script>", html, re.S | re.I):
        raw = m.group(1).strip()
        raw = re.sub(r"^\s*<!--|-->\s*$", "", raw)
        try:
            data = json.loads(raw)
        except Exception:
            try:  # vanliga fel: radbrytningar i strängar, avslutande komma
                data = json.loads(re.sub(r",\s*([}\]])", r"\1", raw.replace("\n", " ").replace("\t", " ")))
            except Exception:
                continue
        out.extend(_walk(data))
    return out


def _text(v) -> str:
    if isinstance(v, str):
        return clean(v)
    if isinstance(v, dict):
        return _text(v.get("name") or v.get("@value") or "")
    if isinstance(v, list) and v:
        return _text(v[0])
    return ""


def parse_start(value: str, tz: ZoneInfo) -> tuple[str, str] | None:
    """'2026-12-03T19:30:00+01:00' -> ('2026-12-03', '19:30') i husets lokala tid."""
    if not value or not isinstance(value, str):
        return None
    v = value.strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{1,2}):(\d{2}))?", v)
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if m.group(4) is None:
        return f"{y:04d}-{mo:02d}-{d:02d}", ""
    hh, mm = int(m.group(4)), int(m.group(5))
    tzm = re.search(r"(Z|[+-]\d{2}:?\d{2})$", v)
    if tzm:
        try:
            dt = datetime.fromisoformat(v.replace("Z", "+00:00").replace(" ", "T"))
            dt = dt.astimezone(tz)
            if dt.hour == 0 and dt.minute == 0 and hh == 0 and mm == 0:
                return dt.date().isoformat(), ""
            return dt.date().isoformat(), dt.strftime("%H:%M")
        except ValueError:
            pass
    if hh == 0 and mm == 0:
        return f"{y:04d}-{mo:02d}-{d:02d}", ""
    return f"{y:04d}-{mo:02d}-{d:02d}", f"{hh:02d}:{mm:02d}"


def _location(loc) -> tuple[str, str]:
    if isinstance(loc, list):
        loc = loc[0] if loc else {}
    if isinstance(loc, str):
        return clean(loc), ""
    if not isinstance(loc, dict):
        return "", ""
    name = _text(loc.get("name"))
    addr = loc.get("address")
    city = ""
    if isinstance(addr, dict):
        city = _text(addr.get("addressLocality"))
    return name, city


def _offers(offers) -> tuple[str, str]:
    """(biljettlänk, status)"""
    if isinstance(offers, list):
        offers = offers[0] if offers else {}
    if not isinstance(offers, dict):
        return "", ""
    url = offers.get("url") or ""
    avail = str(offers.get("availability") or "").lower()
    status = ""
    if "soldout" in avail:
        status = "utsalt"
    elif "limitedavailability" in avail:
        status = "fa-biljetter"
    return url if isinstance(url, str) else "", status


def events_from_jsonld(html: str, base: str, tz: ZoneInfo) -> list[dict]:
    out = []
    for o in jsonld_objects(html):
        if not (_types(o) & EVENT_TYPES):
            continue
        name = _text(o.get("name"))
        start = parse_start(o.get("startDate") or "", tz)
        if not name or not start:
            continue
        venue, city = _location(o.get("location"))
        ticket, status = _offers(o.get("offers"))
        es = str(o.get("eventStatus") or "").lower()
        if "cancelled" in es:
            status = "installt"
        url = o.get("url") or ""
        if not isinstance(url, str):
            url = ""
        out.append(dict(title=name, date=start[0], time=start[1], venue=venue, city=city,
                        url=urljoin(base, url) if url else "", ticket=urljoin(base, ticket) if ticket else "",
                        status=status, types=_types(o), desc=_text(o.get("description"))[:300],
                        genre=_text(o.get("genre"))))
    return out


def events_from_microdata(soup: BeautifulSoup, base: str, tz: ZoneInfo) -> list[dict]:
    out = []
    for el in soup.select('[itemscope][itemtype*="schema.org/"]'):
        it = el.get("itemtype", "").rsplit("/", 1)[-1].lower()
        if it not in EVENT_TYPES:
            continue
        def prop(name):
            p = el.select_one(f'[itemprop="{name}"]')
            if not p:
                return ""
            return p.get("content") or p.get("datetime") or p.get("href") or clean(p.get_text(" "))
        start = parse_start(prop("startDate"), tz)
        name = clean(prop("name"))
        if not name or not start:
            continue
        url = prop("url")
        out.append(dict(title=name, date=start[0], time=start[1], venue=clean(prop("location"))[:80], city="",
                        url=urljoin(base, url) if url else "", ticket="", status="", types={it}, desc="", genre=""))
    return out


_DT_FULL = re.compile(r"^\d{4}-\d{2}-\d{2}")


def events_from_time_cards(soup: BeautifulSoup, base: str, tz: ZoneInfo) -> list[dict]:
    """Kort som innehåller <time datetime="2026-12-03T19:30"> och en rubrik/länk."""
    out = []
    host = urlparse(base).netloc
    for t in soup.select("time[datetime]"):
        dtv = t.get("datetime", "")
        if not _DT_FULL.match(dtv):
            continue
        start = parse_start(dtv, tz)
        if not start:
            continue
        card, title, link = t, "", ""
        for _ in range(5):
            card = card.parent
            if card is None:
                break
            h = card.find(["h2", "h3", "h4", "h5"])
            if h and clean(h.get_text(" ")):
                title = clean(h.get_text(" "))
                a = h.find("a", href=True) or card.find("a", href=True)
                link = a["href"] if a else ""
                break
        if not title or len(title) > 150:
            continue
        if link:
            link = urljoin(base, link)
            if urlparse(link).netloc not in ("", host) and "ticket" not in link and "billet" not in link:
                pass
        txt = clean(card.get_text(" ")).lower() if card is not None else ""
        status = "installt" if re.search(r"abgesagt|annulé|annullato|cancelad|cancelled|odwołan|zrušen|elmarad|отмен|iptal", txt) \
            else ("utsalt" if re.search(r"ausverkauft|complet|esaurito|agotad|sold out|wyprzedan|vyprodáno|telt ház|продан|tükendi", txt) else "")
        out.append(dict(title=title, date=start[0], time=start[1], venue="", city="", url=link, ticket="",
                        status=status, types=set(), desc="", genre=""))
    return out


def extract(html: str, base: str, tz: ZoneInfo) -> list[dict]:
    evs = events_from_jsonld(html, base, tz)
    if evs:
        return evs
    soup = BeautifulSoup(html, "lxml")
    evs = events_from_microdata(soup, base, tz)
    if evs:
        return evs
    return events_from_time_cards(soup, base, tz)


# ---------------------------------------------------------------- genre

# Ordningen spelar roll: det specifika före det allmänna
_GENRE_WORDS = [
    ("Operett", r"operett|operette|operetta|opereta|operetka|opérette|оперетт|\boperet\b|zarzuela"),
    ("Musikal", r"musical|musikal|comédie musicale|мюзикл|müzikal|muzikál|musicale\b"),
    ("Barn & unga", r"kinder|famil|enfant|jeune public|bambin|ragazz|niños|infantil|dzieci|děti|dětsk|gyerek|"
                    r"детск|çocuk|children|kids|young people|junge oper|jugend|для детей"),
    ("Balett/dans", r"ballet|ballett|balletto|balet|balé|балет|\bbale\b|danse|danza|tanz|dance|taniec|tanec|tánc|dans\b"),
    ("Konsert", r"konzert|concert|concerto|concierto|koncert|концерт|konser|recital|liederabend|sinfoni|symphon|"
                r"kammermusik|chamber music|gala\b|matinée musicale"),
    ("Opera", r"\boper\b|\bopern\b|opéra|\bopera\b|ópera|опера|\bopery\b|operá\b"),
]


def guess_genre(ev: dict, default: str = "") -> str:
    if "danceevent" in ev.get("types", set()):
        return "Balett/dans"
    if "childrensevent" in ev.get("types", set()):
        return "Barn & unga"
    for field in (ev.get("genre", ""), urlparse(ev.get("url", "")).path.replace("-", " ").replace("/", " "),
                  ev.get("title", ""), ev.get("desc", "")):
        f = (field or "").lower()
        if not f:
            continue
        for g, rx in _GENRE_WORDS:
            if re.search(rx, f):
                return g
    return default or "Övrigt"


# ---------------------------------------------------------------- hämtning

def _same_site(a: str, b: str) -> bool:
    ha, hb = urlparse(a).netloc.lower().removeprefix("www."), urlparse(b).netloc.lower().removeprefix("www.")
    return ha == hb or ha.endswith("." + hb) or hb.endswith("." + ha)


def _links(html: str, base: str) -> list[tuple[str, str]]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for a in soup.find_all("a", href=True):
        href = urljoin(base, a["href"].strip()).split("#")[0]
        if href in seen or SKIP_LINK.search(href) or not href.startswith("http"):
            continue
        seen.add(href)
        out.append((href, clean(a.get_text(" "))))
    return out


def discover_calendars(home_html: str, home: str, limit: int = 4) -> list[str]:
    found = []
    for href, text in _links(home_html, home):
        if not _same_site(href, home):
            continue
        path = urlparse(href).path
        if CAL_WORDS.search(path) or (text and len(text) < 40 and CAL_WORDS.search(text)):
            found.append(href)
    # kortast först (oftast huvudkalendern)
    found.sort(key=lambda u: (len(urlparse(u).path), u))
    return found[:limit]


def _detail_candidates(html: str, base: str, detail_rx: re.Pattern | None) -> list[str]:
    out = []
    for href, text in _links(html, base):
        if not _same_site(href, base) or href.rstrip("/") == base.rstrip("/"):
            continue
        path = urlparse(href).path
        if detail_rx is not None:
            if detail_rx.search(href):
                out.append(href)
        elif path.count("/") >= 2 and not CAL_WORDS.fullmatch(path.strip("/").split("/")[-1] or "x") and len(text) > 2:
            out.append(href)
    return out


def fetch_house(house: dict, cfg: dict) -> list[Performance]:
    tz = ZoneInfo(house["tz"])
    home = house["web"]
    today = today_se().isoformat()
    pages_seen: set[str] = set()
    events: list[dict] = []
    errors: list[str] = []

    started = _time.monotonic()

    def load(url: str) -> str | None:
        if url in pages_seen or _time.monotonic() - started > TIME_BUDGET:
            return None
        pages_seen.add(url)
        try:
            html = get_text(url)
            _time.sleep(POLITE_DELAY)
            return html
        except Exception as e:  # noqa: BLE001
            errors.append(f"{url}: {type(e).__name__}")
            return None

    starts = list(cfg.get("calendar") or [])
    htmls: dict[str, str] = {}
    for url in starts:
        h = load(url)
        if h:
            htmls[url] = h
            events += extract(h, url, tz)
            # sidnumrering: ?page=2 osv. om sidan har en "nästa"-länk
            for p in range(2, cfg.get("pages", 1) + 1):
                pu = cfg["page_fmt"].format(url=url, page=p) if cfg.get("page_fmt") else None
                if not pu:
                    break
                ph = load(pu)
                if not ph:
                    break
                more = extract(ph, pu, tz)
                if not more:
                    break
                events += more

    if not events:  # leta efter kalendersidor från startsidan
        home_html = htmls.get(home) or load(home)
        if home_html:
            htmls[home] = home_html
            events += extract(home_html, home, tz)
            for url in discover_calendars(home_html, home):
                h = load(url)
                if h:
                    htmls[url] = h
                    events += extract(h, url, tz)

    if not events:  # sista utväg: JSON-LD på föreställningssidorna
        detail_rx = re.compile(cfg["detail"], re.I) if cfg.get("detail") else None
        cands: list[str] = []
        for url, h in htmls.items():
            for c in _detail_candidates(h, url, detail_rx):
                if c not in cands and c not in htmls:
                    cands.append(c)
        for url in cands[:MAX_DETAIL_PAGES]:
            h = load(url)
            if h:
                events += events_from_jsonld(h, url, tz)

    if not events and errors and len(errors) >= len(pages_seen):
        raise RuntimeError("; ".join(errors[:3]))

    exclude = re.compile(cfg["exclude"], re.I) if cfg.get("exclude") else None
    only = re.compile(cfg["only"], re.I) if cfg.get("only") else None
    out, seen = [], set()
    for ev in events:
        if ev["date"] < today:
            continue
        if exclude and (exclude.search(ev["title"]) or exclude.search(ev.get("url", ""))):
            continue
        if only and not only.search(" ".join([ev["title"], ev["venue"], ev["city"], ev.get("url", "")])):
            continue
        key = (ev["title"].lower(), ev["date"], ev["time"])
        if key in seen:
            continue
        seen.add(key)
        city = ev["city"] if ev["city"] and len(ev["city"]) < 40 else ""
        out.append(Performance(
            house_id=house["id"], title=ev["title"], date=ev["date"], time=ev["time"],
            genre=guess_genre(ev, cfg.get("genre", "")), venue=ev["venue"][:80],
            city="" if city.lower() == house["city"].lower() else city,
            url=ev["url"] or ev["ticket"] or home, ticket_url=ev["ticket"], status=ev["status"],
        ))
    return out
