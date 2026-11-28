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


# ---------------------------------------------------------------- Teatro Real, Madrid

TREAL = "https://www.teatroreal.es"
_TR_CAT = {"ópera": "Opera", "danza": "Balett/dans", "conciertos": "Konsert", "flamenco real": "Balett/dans",
           "el real junior": "Barn & unga"}


def parse_teatro_real(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for box in soup.select("div.item-box[id^=box]"):
        m = re.match(r"box(\d{1,2})-(\d{4})-(\d{1,2})$", box.get("id", ""))
        if not m:
            continue
        date = f"{m.group(2)}-{int(m.group(1)):02d}-{int(m.group(3)):02d}"
        for cb in box.select("div.contentbox"):
            h3a = cb.select_one("h3 a[hreflang]") or cb.select_one("h3 a")
            if not h3a or not clean(h3a.get_text()):
                continue
            title = clean(h3a.get_text())
            cat_el = cb.select_one(".item-box--premiere__text--title > a > span")
            cat = clean(cat_el.get_text()).lower() if cat_el else ""
            if cat == "también en el real" and re.search(r"visita|tour", title, re.I):
                continue
            times = [clean(a.get_text()) for a in cb.select(".item-box--premiere__text--btn a")]
            times = [t for t in times if re.fullmatch(r"\d{1,2}:\d{2}", t)] or [""]
            genre = _TR_CAT.get(cat) or guess_genre({"title": title})
            for t in times:
                key = (title, date, t)
                if key in seen:
                    continue
                seen.add(key)
                out.append(Performance(
                    house_id="teatro-real", title=title, date=date, time=t.zfill(5) if t else "",
                    genre=genre, url=urljoin(TREAL, h3a["href"]),
                ))
    return out


def fetch_teatro_real() -> list[Performance]:
    today = today_se().isoformat()
    return [p for p in parse_teatro_real(get_text(f"{TREAL}/es/calendario")) if p.date >= today]


# ---------------------------------------------------------------- Gran Teatre del Liceu, Barcelona

LICEU = "https://www.liceubarcelona.cat"


def parse_liceu(data: dict) -> list[Performance]:
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Madrid")
    out = []
    for p in (data.get("productions") or {}).values():
        titles = {k: clean(v) for k, v in (p.get("title") or {}).items() if isinstance(v, str) and v}
        title = titles.get("es") or titles.get("ca") or titles.get("en")
        if not title:
            continue
        cats = [clean(str((c or {}).get("en") or (c or {}).get("es") or (c or {}).get("ca") or ""))
                for c in (p.get("categories") or {}).values() if isinstance(c, dict)]
        cat_txt = " ".join(cats).lower()
        if re.search(r"exhibition|exposici|visit|tour", cat_txt):
            continue
        urls = {k: urljoin(LICEU, v) for k, v in (p.get("url") or {}).items() if isinstance(v, str) and v}
        comp = p.get("composer") or ""
        if isinstance(comp, dict):
            comp = comp.get("es") or comp.get("ca") or comp.get("en") or ""
        genre = guess_genre({"title": title, "genre": cat_txt, "desc": clean(comp if isinstance(comp, str) else "")})
        for sess in p.get("sessions") or []:
            ts = sess.get("date")
            if not isinstance(ts, (int, float)):
                continue
            dt = datetime.fromtimestamp(ts, tz)
            out.append(Performance(
                house_id="liceu", title=title, date=dt.date().isoformat(), time=dt.strftime("%H:%M"), genre=genre,
                url=urls.get("es") or LICEU,
                ticket_url=sess.get("sale_link") if isinstance(sess.get("sale_link"), str) else "",
                titles={k: v for k, v in titles.items() if k in ("es", "en", "ca")},
                urls={k: v for k, v in urls.items() if k in ("es", "en", "ca")},
            ))
    return out


def fetch_liceu() -> list[Performance]:
    today = today_se().isoformat()
    return [p for p in parse_liceu(get_json(f"{LICEU}/sites/default/files/programme.json")) if p.date >= today]


# ---------------------------------------------------------------- Teatro La Fenice, Venezia

FENICE = "https://www.teatrolafenice.it"
_FENICE_SKIP = re.compile(r"tournée|conferenz|presentazione libro|festival delle idee|archivio", re.I)


def parse_fenice(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for el in soup.select("[data-sn-calendar-event-start]"):
        start = el.get("data-sn-calendar-event-start", "")
        m = re.match(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})", start)
        title = clean(el.get("data-sn-calendar-event-title"))
        cat_el, place_el = el.select_one(".category"), el.select_one(".place")
        cat = clean(cat_el.get_text()) if cat_el else ""
        if not m or not title or _FENICE_SKIP.search(cat):
            continue
        key = (title, m.group(1), m.group(2) + m.group(3))
        if key in seen:
            continue
        seen.add(key)
        time = f"{m.group(2)}:{m.group(3)}"
        out.append(Performance(
            house_id="la-fenice", title=title, date=m.group(1), time="" if time == "00:00" else time,
            genre=guess_genre({"title": title, "genre": "" if cat.lower() in ("altri", "under 35") else cat}),
            venue=clean(place_el.get_text()) if place_el else "",
            url=el.get("data-sn-calendar-event-link") or FENICE,
        ))
    return out


def fetch_fenice() -> list[Performance]:
    today = today_se().isoformat()
    return [p for p in parse_fenice(get_text(f"{FENICE}/calendario/")) if p.date >= today]


# ---------------------------------------------------------------- Teatro dell'Opera di Roma

ROMA = "https://www.operaroma.it"
_IT_MONTHS = {"gennaio": 1, "febbraio": 2, "marzo": 3, "aprile": 4, "maggio": 5, "giugno": 6, "luglio": 7,
              "agosto": 8, "settembre": 9, "ottobre": 10, "novembre": 11, "dicembre": 12}


def parse_roma(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    year = month = None
    for el in soup.select("li.month, li.spettacolo-calendario"):
        if "month" in (el.get("class") or []):
            m = re.match(r"([a-zà-ù]+)\s+(\d{4})", clean(el.get_text()).lower())
            if m and m.group(1) in _IT_MONTHS:
                month, year = _IT_MONTHS[m.group(1)], int(m.group(2))
            continue
        a = el.select_one("a.title")
        day_el = el.select_one(".day")
        if not a or not day_el or not year:
            continue
        title = clean(a.get_text())
        day = int(re.sub(r"\D", "", day_el.get_text()) or 0)
        if not title or not day:
            continue
        hours = clean(el.select_one(".hours").get_text()) if el.select_one(".hours") else ""
        hm = re.search(r"(\d{1,2})[:.](\d{2})", hours)
        loc = el.select_one(".location")
        terms = clean(el.select_one(".terms").get_text()) if el.select_one(".terms") else ""
        out.append(Performance(
            house_id="opera-di-roma", title=title, date=f"{year:04d}-{month:02d}-{day:02d}",
            time=f"{int(hm.group(1)):02d}:{hm.group(2)}" if hm else "",
            genre=guess_genre({"title": title, "genre": terms, "url": a.get("href", "")}),
            venue=clean(loc.get_text()) if loc else "", url=a.get("href") or ROMA,
        ))
    return out


def fetch_roma() -> list[Performance]:
    t = today_se()
    first = t.year if t.month >= 8 else t.year - 1
    out = []
    for season in (f"{first}-{first + 1}", f"{first + 1}-{first + 2}"):
        data = {"viewtype": "calendario", "location": "tutti", "genre": "tutti", "s": "", "mesi": "tutti", "season": season}
        from common import _session
        r = _session.post(f"{ROMA}/wp-admin/admin-ajax.php?action=stagione&lang=it", data=data, timeout=30)
        r.raise_for_status()
        out += parse_roma(r.text)
    seen, uniq = set(), []
    for p in out:
        k = (p.title, p.date, p.time)
        if p.date >= t.isoformat() and k not in seen:
            seen.add(k)
            uniq.append(p)
    return uniq


# ---------------------------------------------------------------- Nationale Opera & Ballet, Amsterdam

NOB = "https://www.operaballet.nl"


def parse_nob(html: str, year: int, month: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for day in soup.select(".calendar__day"):
        d_el = day.select_one(".calendar__exact-day")
        dm = re.match(r"(\d{1,2})", clean(d_el.get_text())) if d_el else None
        if not dm:
            continue
        date = f"{year:04d}-{month:02d}-{int(dm.group(1)):02d}"
        for card in day.select("article.calendar-card"):
            t_el = card.select_one(".calendar-card__title")
            title = clean(t_el.get_text()) if t_el else clean(card.get("data-datalayer-item-name"))
            cat_el = card.select_one(".calendar-card__category")
            cat = clean(cat_el.get_text()) if cat_el else clean(card.get("data-datalayer-item-category"))
            if not title or re.search(r"rondleiding|tour|workshop|inleiding", cat + " " + title, re.I):
                continue
            tm = card.select_one(".calendar-card__time")
            hm = re.search(r"(\d{1,2})[:.](\d{2})", tm.get_text()) if tm else None
            loc = card.select_one(".calendar-card__location")
            a = card.select_one("a[href]")
            txt = clean(card.get_text(" ")).lower()
            out.append(Performance(
                house_id="nationale-opera-ballet", title=title, date=date,
                time=f"{int(hm.group(1)):02d}:{hm.group(2)}" if hm else "",
                genre=guess_genre({"title": title, "genre": cat}), venue=clean(loc.get_text()) if loc else "",
                url=urljoin(NOB, a["href"]) if a else NOB,
                status="utsalt" if "uitverkocht" in txt else ("installt" if "geannuleerd" in txt else ""),
            ))
    return out


def fetch_nob() -> list[Performance]:
    t = today_se()
    y, mo = t.year, t.month
    out = []
    for _ in range(12):
        out += [p for p in parse_nob(get_text(f"{NOB}/programma/kalender?month={y:04d}-{mo:02d}"), y, mo)
                if p.date >= t.isoformat()]
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- Národní divadlo, Praha (Atom-flöde, ca två veckor framåt)

ND = "https://www.narodni-divadlo.cz"
_ND_TITLE = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4}) (\d{1,2}):(\d{2}) - (.*?) - \"(.+)\"\s*$")
_ND_SKIP = re.compile(r"prohlídk|dílna|workshop|exkurz|beseda|tour", re.I)


def parse_nd_feed(xml: str) -> list[Performance]:
    soup = BeautifulSoup(xml, "xml")
    out = []
    for e in soup.find_all("entry"):
        t = e.find("title")
        m = _ND_TITLE.match(clean(t.get_text())) if t else None
        if not m:
            continue
        title = m.group(7)
        if _ND_SKIP.search(title):
            continue
        parts = [x.strip() for x in m.group(6).split(" - ")]
        venue = parts[0] if parts else ""
        link = e.find("link")
        summary = clean(e.find("summary").get_text())[:300] if e.find("summary") else ""
        out.append(Performance(
            house_id="narodni-divadlo", title=title,
            date=f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}", time=f"{int(m.group(4)):02d}:{m.group(5)}",
            genre=guess_genre({"title": title, "desc": summary}), venue=venue,
            url=link.get("href") if link else ND,
        ))
    return out


def fetch_nd() -> list[Performance]:
    today = today_se().isoformat()
    return [p for p in parse_nd_feed(get_text(f"{ND}/eventfeed")) if p.date >= today]


# ---------------------------------------------------------------- Deutsche Oper Berlin (culturebase-kalendern)

DOB = "https://deutscheoperberlin.de"
_DOB_SKIP = re.compile(r"guided tour|führung|workshop|einführung", re.I)


def parse_dob(items: list[dict]) -> list[Performance]:
    out = []
    for e in items:
        title = clean(e.get("Title"))
        cats = f"{e.get('FormalCategory') or ''} {e.get('ContentCategory') or ''}"
        if not title or _DOB_SKIP.search(cats + " " + title):
            continue
        ym = re.search(r"(\d{4})", e.get("DateMonthYear") or "")
        day, mon = e.get("DateDayNum") or e.get("DateDay"), e.get("DateMonthNum") or e.get("DateMonth")
        if not (ym and str(day).isdigit() and str(mon).isdigit()):
            continue
        tm = re.search(r"(\d{1,2}):(\d{2})", e.get("DateTimeStart") or "")
        slug = e.get("Slug") or ""
        out.append(Performance(
            house_id="deutsche-oper-berlin", title=title, date=f"{ym.group(1)}-{int(mon):02d}-{int(day):02d}",
            time=f"{int(tm.group(1)):02d}:{tm.group(2)}" if tm else "",
            genre=guess_genre({"title": title, "genre": e.get("ContentCategory") or "", "desc": clean(e.get("OpusInfo") or "")}),
            venue=clean(e.get("Location")), url=urljoin(DOB, slug) if slug else DOB,
            ticket_url=e.get("PriceUrl") or "", status="utsalt" if e.get("IsSoldOut") else "",
            note="premiere" if e.get("StatusIsPremiere") else "",
        ))
    return out


def fetch_dob() -> list[Performance]:
    today = today_se().isoformat()
    out = []
    for page in range(1, 40):
        j = get_json(f"{DOB}/de_DE/event.json?current_page=calendar&date_from={today}&location=alle&category=alle&status=&p={page}",
                     headers=_XHR)
        out += parse_dob(j.get("EventOverview") or [])
        if (j.get("Pager") or {}).get("IsLastPage", True):
            break
        _time.sleep(0.2)
    return [p for p in out if p.date >= today]


# ---------------------------------------------------------------- Hamburgische Staatsoper

HHSO = "https://www.die-hamburgische-staatsoper.de"


def parse_hamburg(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for b in soup.select("div.block--event--calendar"):
        d_el = b.select_one(".event__date")
        dm = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{2,4})", d_el.get_text()) if d_el else None
        a = b.select_one(".event__title a")
        if not dm or not a:
            continue
        y = int(dm.group(3))
        y = y + 2000 if y < 100 else y
        tm = None
        for sp in b.select("span.event__datetime"):
            tm = re.search(r"(\d{1,2}):(\d{2})", sp.get_text()) or tm
        cat_el = b.select_one(".event__category")
        cat = clean(cat_el.get_text()) if cat_el else ""
        title = clean(a.get_text()).lstrip("?").strip() or clean(a.get_text())
        sub = b.select_one(".event__subtitle")
        if re.search(r"führung|workshop|einführung", cat + " " + title, re.I):
            continue
        loc = b.select_one(".event__location")
        ticket = b.select_one('a[href*="webshop"]')
        st = (b.get("data-ticket-status") or "").lower()
        out.append(Performance(
            house_id="staatsoper-hamburg", title=title, date=f"{y:04d}-{int(dm.group(2)):02d}-{int(dm.group(1)):02d}",
            time=f"{int(tm.group(1)):02d}:{tm.group(2)}" if tm else "",
            genre=guess_genre({"title": title, "genre": cat, "desc": clean(sub.get_text()) if sub else ""}),
            venue=clean(loc.get_text()) if loc else "", url=urljoin(HHSO, a["href"]),
            ticket_url=ticket["href"] if ticket else "",
            status="utsalt" if "sold" in st or "ausverkauft" in st else ("installt" if "cancel" in st else ""),
        ))
    return out


def fetch_hamburg() -> list[Performance]:
    today = today_se().isoformat()
    return [p for p in parse_hamburg(get_text(f"{HHSO}/de/kalender")) if p.date >= today]


# ---------------------------------------------------------------- Oper Frankfurt

FFM = "https://oper-frankfurt.de"


def parse_frankfurt(html: str, year: int, month: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for el in soup.select("div.repertoire-element"):
        a = el.select_one("a.season-hover-text") or el.select_one("a[href]")
        dcol = el.select_one(".col-date span")
        h3 = el.select_one("h3")
        if not a or not dcol or not h3:
            continue
        title = clean(h3.get_text())
        if re.search(r"workshop|führung|einführung", title + " " + a.get("href", ""), re.I):
            continue
        meta = clean(el.select_one(".meta").get_text()) if el.select_one(".meta") else ""
        tm = re.search(r"(\d{1,2})[.:](\d{2})\s*Uhr", meta)
        venue = clean(meta.split(",", 1)[1]) if "," in meta else ""
        h4 = el.select_one("h4")
        ticket = el.select_one('a[href*="webshop"]')
        out.append(Performance(
            house_id="oper-frankfurt", title=title, date=f"{year:04d}-{month:02d}-{int(dcol.get_text().strip()):02d}",
            time=f"{int(tm.group(1)):02d}:{tm.group(2)}" if tm else "",
            genre=guess_genre({"title": title, "desc": clean(h4.get_text()) if h4 else "", "url": a.get("href", "")}, "Opera"),
            venue=venue, url=urljoin(FFM + "/de/spielplan/", a["href"]), ticket_url=ticket["href"] if ticket else "",
        ))
    return out


def fetch_frankfurt() -> list[Performance]:
    t = today_se()
    y, mo = t.year, t.month
    out = []
    for _ in range(10):
        out += [p for p in parse_frankfurt(get_text(f"{FFM}/de/spielplan/?datum={y:04d}-{mo:02d}&lang=100"), y, mo)
                if p.date >= t.isoformat()]
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return out


# ---------------------------------------------------------------- Opéra national de Lyon (API Platform)

LYON = "https://www.opera-lyon.com"
LYON_API = "https://api.opera-lyon.com/api/event_dates"
_LYON_TYPES = {"opera": "Opera", "dance": "Balett/dans", "danse": "Balett/dans", "concert": "Konsert",
               "young_audience": "Barn & unga", "family": "Barn & unga"}


def parse_lyon(members: list[dict]) -> list[Performance]:
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Paris")
    out = []
    for m in members:
        ev = m.get("event") or {}
        typ = str(ev.get("type") or "").lower()
        title = clean(ev.get("name"))
        if not title or re.search(r"tour|visit|workshop|atelier|conference|talk", typ) or re.search(r"visite", title, re.I):
            continue
        try:
            dt = datetime.fromisoformat(m.get("startDate", "")).astimezone(tz)
        except ValueError:
            continue
        offers = ((m.get("offers") or {}).get("offers") or [])
        sold = any("SoldOut" in str(o.get("availability")) for o in offers) and offers
        ticket = next((o.get("url") for o in offers if o.get("url")), "")
        place = (m.get("place") or {}).get("name") or ""
        out.append(Performance(
            house_id="opera-de-lyon", title=title, date=dt.date().isoformat(), time=dt.strftime("%H:%M"),
            genre=_LYON_TYPES.get(typ) or guess_genre({"title": title, "genre": typ, "desc": clean(ev.get("subtitle") or "")}),
            venue=clean(place), url=urljoin(LYON, ev.get("url") or "/fr"), ticket_url=ticket or "",
            status="utsalt" if sold else "",
        ))
    return out


def fetch_lyon() -> list[Performance]:
    today = today_se().isoformat()
    out = []
    for page in range(1, 20):
        j = get_json(f"{LYON_API}?startDate%5Bafter%5D={today}&order%5BstartDate%5D=asc&itemsPerPage=50&page={page}&_locale=fr",
                     headers={"Accept": "application/ld+json"})
        members = j.get("hydra:member") or j.get("member") or []
        out += parse_lyon(members)
        if len(members) < 50:
            break
        _time.sleep(0.2)
    return out


CUSTOM = {
    "opera-de-lyon": fetch_lyon,
    "oper-frankfurt": fetch_frankfurt,
    "staatsoper-hamburg": fetch_hamburg,
    "deutsche-oper-berlin": fetch_dob,
    "narodni-divadlo": fetch_nd,
    "nationale-opera-ballet": fetch_nob,
    "opera-di-roma": fetch_roma,
    "la-fenice": fetch_fenice,
    "liceu": fetch_liceu,
    "teatro-real": fetch_teatro_real,
    "royal-opera-house": fetch_roh,
    "opera-de-paris": fetch_paris,
    "oper-koeln": fetch_koeln,
    "wiener-staatsoper": fetch_wso,
}
