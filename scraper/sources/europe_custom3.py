"""Egna hämtare för europeiska operahus, omgång 3."""
from __future__ import annotations

import json
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from common import Performance, get_text, get_json, clean, today_se
from generic import guess_genre
from europe_custom2 import _SKIP, _ru_genre, _ru_month

_DMY = re.compile(r"\b(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4})")
_HM = re.compile(r"\b(\d{1,2})[:.](\d{2})\b")


def _date(text: str) -> str:
    m = _DMY.search(text or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else ""


def _time(text: str) -> str:
    m = _HM.search(text or "")
    return f"{int(m.group(1)):02d}:{m.group(2)}" if m and int(m.group(1)) < 24 else ""


def _future(rows: list[Performance]) -> list[Performance]:
    today = today_se().isoformat()
    seen, out = set(), []
    for p in rows:
        k = (p.title, p.date, p.time, p.venue)
        if p.date >= today and k not in seen:
            seen.add(k)
            out.append(p)
    return sorted(out, key=lambda p: (p.date, p.time))


# ---------------------------------------------------------------- Oper Graz
# Kalendersidan listar hela säsongen: <article class="event"> med genre, titel och "Mo. 30.11.2026 <br> 19:30 … <br> Spielort".

GRAZ = "https://oper-graz.buehnen-graz.com"


def parse_graz(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for art in soup.select("article.event"):
        h3 = art.select_one("h3")
        data = art.select_one("p.data")
        if not h3 or not data:
            continue
        lines = [clean(x) for x in data.get_text("\n").split("\n") if clean(x)]
        date = _date(" ".join(lines))
        title = clean(h3.get_text())
        pre = art.select_one(".pre__title")
        pre = clean(pre.get_text()) if pre else ""
        if not date or not title or _SKIP.search(title + " " + pre):
            continue
        a = art.select_one("a[href]")
        ticket = art.select_one('a[href*="ticketzentrum"]')
        venue = lines[2] if len(lines) > 2 else ""
        out.append(Performance(
            house_id="oper-graz", title=title, date=date, time=_time(lines[1] if len(lines) > 1 else ""),
            genre=guess_genre({"title": title, "genre": pre}), venue=venue,
            url=urljoin(GRAZ, a["href"]) if a else GRAZ, ticket_url=ticket["href"] if ticket else "",
            note="premiere" if "premiere" in (art.get("class") or []) else "",
        ))
    return out


def fetch_graz() -> list[Performance]:
    return _future(parse_graz(get_text(GRAZ + "/spielplan/kalender/")))


def _months(n: int = 10):
    t = today_se()
    y, m = t.year, t.month
    for _ in range(n):
        yield y, m
        m += 1
        if m > 12:
            y, m = y + 1, 1


# ---------------------------------------------------------------- Slovenské národné divadlo, Bratislava
# /program-opera/<år>/<månad> och /program-balet/<år>/<månad> (skådespelet tas inte med).

SND = "https://snd.sk"


def parse_snd(html: str, genre: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for perf in soup.select("div.performance"):
        t = perf.select_one(".title .value")
        d = perf.select_one(".on-date")
        if not t or not d:
            continue
        title = clean(t.get_text())
        tf = perf.select_one(".time-from")
        place = perf.select_one(".place .value")
        state = perf.select_one(".state .value")
        state = clean(state.get_text()).lower() if state else ""
        link = perf.select_one(".detail-link a[href]")
        desc = perf.select_one(".description")
        if _SKIP.search(title):
            continue
        out.append(Performance(
            house_id="snd-bratislava", title=title, date=_date(d.get_text()), time=_time(tf.get_text() if tf else ""),
            genre=guess_genre({"title": title, "desc": clean(desc.get_text(" ")) if desc else ""}, genre),
            venue=clean(place.get_text()) if place else "", url=urljoin(SND, link["href"]) if link else SND + "/program",
            status="utsalt" if "vypredan" in state else ("installt" if "zrušen" in state else ""),
        ))
    return out


def fetch_snd() -> list[Performance]:
    out = []
    for y, m in _months(10):
        for path, g in (("program-opera", "Opera"), ("program-balet", "Balett/dans")):
            out += parse_snd(get_text(f"{SND}/{path}/{y}/{m}"), g)
    return _future(out)


# ---------------------------------------------------------------- Teatr Wielki – Opera Narodowa, Warszawa
# Månadssidor /kalendarium/data/<år>/<MM>/; länken till varje föreställning har datum och tid (termin/2026-12-02_14-00).

WIELKI = "https://teatrwielki.pl"
_PL_GENRES = [("opera", "Opera"), ("balet", "Balett/dans"), ("koncert", "Konsert"), ("dla dzieci", "Barn & unga"),
              ("dla małych", "Barn & unga"), ("rodzin", "Barn & unga")]
_PL_SKIP = re.compile(r"zwiedzan|warsztat|spotkani|wykład|akademia teatru|wystaw|próba otwarta", re.I)


def parse_wielki(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for li in soup.select("li.data-event"):
        a = li.select_one(".event-in h3 a")
        m = re.search(r"/termin/(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})", a["href"]) if a else None
        if not m:
            continue
        title = clean(a.get_text())
        cat = li.select_one(".category")
        cat = clean(cat.get_text()) if cat else ""
        teaser = li.select_one(".teaser")
        teaser = clean(teaser.get_text()) if teaser else ""
        if _SKIP.search(title) or _PL_SKIP.search(title + " " + cat):
            continue
        hall = li.select_one(".hall")
        ticket = li.select_one('a[href*="butik.teatrwielki"]')
        genre = next((g for k, g in _PL_GENRES if k in cat.lower()), "") or guess_genre({"title": title, "desc": teaser})
        out.append(Performance(
            house_id="teatr-wielki", title=title.title() if title.isupper() else title, date=m.group(1),
            time=f"{m.group(2)}:{m.group(3)}", genre=genre, venue=clean(hall.get_text()) if hall else "",
            url=urljoin(WIELKI, a["href"]), ticket_url=ticket["href"] if ticket else "",
        ))
    return out


def fetch_wielki() -> list[Performance]:
    out = []
    for y, m in _months(10):
        try:
            out += parse_wielki(get_text(f"{WIELKI}/kalendarium/data/{y}/{m:02d}/"))
        except Exception:
            if not out:
                raise
            break
    return _future(out)


# ---------------------------------------------------------------- Oper Leipzig
# Operans eget JSON-API /de/api/events/?page=<n> (alla kommande föreställningar, sidnumrerat via "next").

LEIPZIG = "https://www.oper-leipzig.de"
_LEIPZIG_BRANCH = {"oper": "Opera", "leipziger ballett": "Balett/dans", "ballett": "Balett/dans",
                   "musikalische komödie": "Operett", "junge oper": "Barn & unga", "konzert": "Konsert"}


def parse_leipzig(results: list[dict]) -> list[Performance]:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Berlin")
    out = []
    for e in results:
        title = clean(e.get("title"))
        cat = clean((e.get("activitycategory_obj") or {}).get("name"))
        if not title or _SKIP.search(title) or re.search(r"führung|einführung|probe|workshop|gespräch|hinter den kulissen", cat + " " + title, re.I):
            continue
        try:
            dt = datetime.fromisoformat(e.get("start") or "").astimezone(tz)
        except ValueError:
            continue
        branch = clean(e.get("branch_name")).lower()
        genre = _LEIPZIG_BRANCH.get(branch) or guess_genre({"title": title, "genre": branch, "desc": clean(e.get("writer"))})
        if e.get("is_junge_oper_leipzig"):
            genre = "Barn & unga"
        st = (e.get("ticket_status") or "").lower()
        slug = (e.get("slug") or {}).get("de") or ""
        out.append(Performance(
            house_id="oper-leipzig", title=title, date=dt.date().isoformat(), time=dt.strftime("%H:%M"), genre=genre,
            venue=clean((e.get("stage_obj") or {}).get("display_name")),
            url=f"{LEIPZIG}/de/programm/{slug}/{e.get('production')}" if slug else LEIPZIG + "/de/programm",
            ticket_url=e.get("ticket_link") or "", note="premiere" if e.get("is_premiere") else "",
            status="utsalt" if "sold" in st else ("installt" if "cancel" in st else ""),
        ))
    return out


def fetch_leipzig() -> list[Performance]:
    url, out = LEIPZIG + "/de/api/events/?page=1", []
    for _ in range(40):
        d = get_json(url)
        out += parse_leipzig(d.get("results") or [])
        url = d.get("next")
        if not url:
            break
    return _future(out)


# ---------------------------------------------------------------- Національна опера України, Kyiv
# /afisha?month=01-<MM>-<YYYY>&page=<n> (Drupal-vy); datum "03/12", tid "Початок: 18:00", genre i första raden.

KYIV = "https://opera.com.ua"


def parse_kyiv(html: str, year: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".view-afisha .item"):
        d = it.select_one(".left_part .date")
        a = it.select_one(".title a[href]")
        m = re.match(r"(\d{1,2})/(\d{1,2})", clean(d.get_text())) if d else None
        if not m or not a:
            continue
        title = clean(a.get_text())
        rows = [clean(r.get_text(" ")) for r in it.select(".left_part .row")]
        tm = it.select_one(".row_date b")
        author = it.select_one(".author")
        ticket = it.select_one(".bay a[href]")
        if _SKIP.search(title):
            continue
        out.append(Performance(
            house_id="opera-kyiv", title=title, date=f"{year:04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}",
            time=_time(tm.get_text() if tm else ""),
            genre=_ru_genre(rows[0] if rows else "") or guess_genre({"title": title, "desc": " ".join(rows)}),
            url=urljoin(KYIV, a["href"]), ticket_url=ticket["href"] if ticket else "",
            note=clean(author.get_text()) if False and author else "",
        ))
    return out


def fetch_kyiv() -> list[Performance]:
    out = []
    for y, m in _months(6):
        for page in range(0, 6):
            html = get_text(f"{KYIV}/afisha?month=01-{m:02d}-{y}" + (f"&page={page}" if page else ""))
            rows = parse_kyiv(html, y)
            if not rows:
                break
            out += rows
            if f"page={page + 1}" not in html:
                break
    return _future(out)


# ---------------------------------------------------------------- SNG Opera in balet Ljubljana
# Webbplatsens GraphQL (/graphql), samma fråga som kalendern på /sl/program/koledar använder.

LJUBLJANA = "https://www.opera.si"
_LJ_QUERY = """query ReadEventShows($startDate: String!, $endDate: String!, $limit: Int) {
  readEventShows(filter: {startDate: {gte: $startDate, lte: $endDate}}, limit: $limit, sort: {startDate: ASC}) {
    nodes { id startDate startTime location premiere soldout ticketUrl
            event { title eventAuthor eventTypeName subtitle link ticketUrl } }
  }
}"""


def parse_ljubljana(nodes: list[dict]) -> list[Performance]:
    out = []
    for n in nodes:
        ev = n.get("event") or {}
        title = clean(ev.get("title"))
        date = (n.get("startDate") or "")[:10]
        if not title or not re.match(r"\d{4}-\d{2}-\d{2}$", date) or _SKIP.search(title):
            continue
        typ = clean(ev.get("eventTypeName"))
        if re.search(r"vodstv|delavnic|pogovor|predavanj", typ + " " + title, re.I):
            continue
        tl = (typ + " " + clean(ev.get("subtitle"))).lower()
        genre = ("Balett/dans" if "balet" in tl else "Opera" if "opera" in tl else "Konsert" if "koncert" in tl
                 else "Barn & unga" if "otro" in tl or "mlad" in tl else guess_genre({"title": title, "genre": typ}))
        link = ev.get("link") or ""
        out.append(Performance(
            house_id="sng-ljubljana", title=title, date=date, time=_time(n.get("startTime") or ""), genre=genre,
            venue=clean(n.get("location")), url=urljoin(LJUBLJANA, link) if link else LJUBLJANA + "/sl/program/koledar",
            ticket_url=n.get("ticketUrl") or ev.get("ticketUrl") or "", note="premiere" if n.get("premiere") else "",
            status="utsalt" if n.get("soldout") else "",
        ))
    return out


def fetch_ljubljana() -> list[Performance]:
    import common
    t = today_se()
    end = t.replace(year=t.year + 1).isoformat()
    resp = common._session.post(LJUBLJANA + "/graphql", timeout=common.TIMEOUT, json={
        "query": _LJ_QUERY, "variables": {"startDate": t.isoformat(), "endDate": end, "limit": 1000}},
        headers={"Accept": "application/json"})
    resp.raise_for_status()
    nodes = (((resp.json().get("data") or {}).get("readEventShows") or {}).get("nodes")) or []
    return _future(parse_ljubljana(nodes))


# ---------------------------------------------------------------- Bayreuther Festspiele
# Spelplanen: "Sonntag, 25. Juli 2027, 16:00 Uhr" + titel med länk.

BAYREUTH = "https://www.bayreuther-festspiele.de"
_DE_MON = {m: i + 1 for i, m in enumerate(["januar", "februar", "märz", "april", "mai", "juni", "juli", "august",
                                            "september", "oktober", "november", "dezember"])}


def _de_long_date(text: str) -> str:
    m = re.search(r"(\d{1,2})\.\s*([A-Za-zäÄ]+)\s+(\d{4})", text or "")
    mo = _DE_MON.get(m.group(2).lower()) if m else None
    return f"{m.group(3)}-{mo:02d}-{int(m.group(1)):02d}" if mo else ""


def parse_bayreuth(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for li in soup.select("li.fsdb__performances--item"):
        dt = li.select_one(".fsdb__performances--datetime")
        a = li.select_one(".fsdb__performances--title a") or li.select_one(".fsdb__performances--title")
        if not dt or not a:
            continue
        txt = clean(dt.get_text())
        title = clean(a.get_text())
        date = _de_long_date(txt)
        if not date or not title or _SKIP.search(title):
            continue
        info = li.select_one(".fsdb__performances--info")
        out.append(Performance(
            house_id="bayreuther-festspiele", title=title, date=date, time=_time(txt.split(",")[-1]),
            genre=guess_genre({"title": title}, "Opera"), url=a.get("href") or BAYREUTH + "/programm/spielplan/",
            note=clean(info.get_text()) if info else "",
        ))
    return out


def fetch_bayreuth() -> list[Performance]:
    return _future(parse_bayreuth(get_text(BAYREUTH + "/programm/spielplan/")))


# ---------------------------------------------------------------- Staatsoper Hannover
# Statsteaterns kalender-JSON /de_DE/event.json (kräver X-Requested-With), per kategori och sida (20 per sida).
# Skådespelet tas inte med.

HANNOVER = "https://staatstheater-hannover.de"
_HANN_CATS = {"oper": "Opera", "ballett": "Balett/dans", "konzert": "Konsert", "musical": "Musikal",
              "junge oper": "Barn & unga", "operette": "Operett"}


def parse_hannover(rows: list[dict], genre: str) -> list[Performance]:
    out = []
    for e in rows:
        title = clean(e.get("Title"))
        # För en "Terminserie" är DateFrom seriens första dag; den här föreställningens dag står i DateDayNum m.fl.
        y = re.search(r"\d{4}", e.get("DateMonthYear") or "")
        try:
            date = f"{y.group(0)}-{int(e['DateMonthNum']):02d}-{int(e['DateDayNum']):02d}" if y else ""
        except (KeyError, ValueError, TypeError):
            date = ""
        if not title or not date or _SKIP.search(title):
            continue
        cat = clean(e.get("ContentCategory"))
        genre = _HANN_CATS.get(cat.lower())
        if not genre or re.search(r"führung|einführung|gespräch|offenes training", title, re.I):
            continue  # skådespel, läsningar och "Special" (foajéprogram m.m.) tas inte med
        st = clean(e.get("Status")).lower()
        slug = (e.get("Slug") or "").replace("&event_date=", "?event_date=")
        out.append(Performance(
            house_id="staatsoper-hannover", title=title, date=date, time=_time(e.get("DateTimeStart") or ""),
            genre=guess_genre({"title": title, "genre": cat}, genre), venue=clean(e.get("Location")),
            url=urljoin(HANNOVER, slug) if slug else HANNOVER + "/de_DE/kalender",
            note="premiere" if e.get("IsPremiere") else "",
            status="utsalt" if "ausverkauft" in st else ("installt" if "abgesagt" in st or "entfällt" in st else ""),
        ))
    return out


def fetch_hannover() -> list[Performance]:
    t = today_se().isoformat()
    hdr = {"X-Requested-With": "XMLHttpRequest"}
    out = []
    for page in range(1, 60):
        d = get_json(f"{HANNOVER}/de_DE/event.json?current_page=kalender&current_language=&keyword=&status="
                     f"&location=alle&category=alle&date_from={t}&q=&p={page}", headers=hdr)
        out += parse_hannover(d.get("EventOverview") or [], "")
        if (d.get("Pager") or {}).get("IsLastPage", True):
            break
    return _future(out)


# ---------------------------------------------------------------- Biljettsystemet Secutix (flera hus)
# /list/events listar produkterna; en produkt med ett datum har det i listan, en med flera datum har dem
# på /selection/event/date?productId=<id> (div.performance med data-date="YYYY-MM-DD" och .time).

_MONTHS_ANY = {}
for _i, _names in enumerate([
        "janvier january januar enero gennaio januari", "février fevrier february februar febrero febbraio februari",
        "mars march märz marzo maart", "avril april abril aprile", "mai may mayo maggio mei",
        "juin june juni junio giugno", "juillet july juli julio luglio", "août aout august agosto augustus",
        "septembre september septiembre settembre", "octobre october oktober octubre ottobre",
        "novembre november noviembre", "décembre decembre december dezember diciembre dicembre"]):
    for _n in _names.split():
        _MONTHS_ANY[_n] = _i + 1


def _long_date(text: str) -> str:
    m = re.search(r"(\d{1,2})\.?\s+(?:de\s+)?([A-Za-zÀ-ÿ]+)\.?\s+(?:de\s+)?(\d{4})", text or "")
    mo = _MONTHS_ANY.get(m.group(2).lower()) if m else None
    return f"{m.group(3)}-{mo:02d}-{int(m.group(1)):02d}" if mo else ""


_SX_TOPIC_GENRE = [("oper", "Opera"), ("ballett", "Balett/dans"), ("danse", "Balett/dans"), ("dance", "Balett/dans"),
                   ("concert", "Konsert"), ("konzert", "Konsert"), ("recital", "Konsert"), ("jeun", "Barn & unga"),
                   ("famil", "Barn & unga"), ("thm", "Musikal")]


def fetch_secutix(house_id: str, base: str, genre: str = "", skip: str = "", lang: str = "",
                  skip_topics: tuple = ()) -> list[Performance]:
    """skip_topics: Secutix-ämnen (klassen product_topic_<x>) som inte tas med, t.ex. skådespel."""
    skip_rx = re.compile(r"visite|visita|führung|tour\b|abonnement|gutschein|bon cadeau|carte cadeau|membership"
                         + ("|" + skip if skip else ""), re.I)
    lst = get_text(f"{base}/list/events" + (f"?lang={lang}" if lang else ""))
    soup = BeautifulSoup(lst, "lxml")
    out = []
    for prod in soup.select("section.product"):
        a = prod.select_one("a.title")
        pid = (prod.get("id") or "").removeprefix("prod_")
        if not a or not pid:
            continue
        title = clean(a.get_text())
        title = title.title() if title.isupper() and len(title) > 3 else title
        desc = prod.select_one(".description")
        desc = clean(desc.get_text(" "))[:300] if desc else ""
        site = prod.select_one(".location .site")
        venue = clean(site.get_text()) if site else ""
        topic = next((c[len("product_topic_"):] for c in prod.get("class") or [] if c.startswith("product_topic_")), "")
        if _SKIP.search(title) or skip_rx.search(title) or topic in skip_topics:
            continue
        sel_url = f"{base}/selection/event/date?productId={pid}"
        tg = next((g for k, g in _SX_TOPIC_GENRE if k in topic.lower()), "")
        # Ämnet i biljettsystemet väger tyngst; beskrivningen nämner ofta andra genrer
        g = tg or guess_genre({"title": title}, "") or genre
        if g == "Övrigt":
            g = guess_genre({"title": title, "desc": desc}, genre)
        uniq = prod.select_one("p.date .unique")
        if uniq:
            day = uniq.select_one(".day")
            tm = uniq.select_one(".time")
            date = _long_date(clean(day.get_text()) if day else "")
            if date:
                out.append(Performance(house_id=house_id, title=title, date=date, time=_time(tm.get_text() if tm else ""),
                                       genre=g, venue=venue, url=sel_url, ticket_url=sel_url))
            continue
        try:
            sel = BeautifulSoup(get_text(sel_url + (f"&lang={lang}" if lang else "")), "lxml")
        except Exception:
            continue
        for perf in sel.select(".performance"):
            dtv = perf.select_one(".date_time_venue[data-date]")
            if not dtv:
                continue
            tm = perf.select_one(".time")
            cls = perf.get("class") or []
            out.append(Performance(
                house_id=house_id, title=title, date=dtv["data-date"], time=_time(tm.get_text() if tm else ""),
                genre=g, venue=venue, url=sel_url, ticket_url=sel_url, status="utsalt" if "sold_out" in cls else "",
            ))
    return _future(out)


# ---------------------------------------------------------------- Biljettsystemet Koobin (flera hus)
# Startsidan i biljettkassan listar kommande evenemang som kort: .gTitSpan (titel), .nomEspai (sal),
# .dataE ("sábado, 28/11/2026 19:00 h"), länk med Ev_id. Ett kort med flera datum har ett intervall.

def _koobin_event_days(html: str) -> list[tuple[str, str]]:
    """Speldagarna i evenemangssidans (dolda) månadskalendrar: .dia.con / .dia.seleccionado med d="dd/mm/yyyy".
    Klockslag finns bara för den valda dagen (.horaSessio)."""
    soup = BeautifulSoup(html, "lxml")
    sel_time = ""
    hs = soup.select_one(".horaSessio")
    if hs:
        sel_time = _time(hs.get_text())
    out = []
    for d in soup.select(".dia[d]"):
        cls = d.get("class") or []
        if "con" not in cls and "seleccionado" not in cls:
            continue
        m = re.match(r"(\d{2})/(\d{2})/(\d{4})$", d["d"])
        if m:
            out.append((f"{m.group(3)}-{m.group(2)}-{m.group(1)}", sel_time if "seleccionado" in cls else ""))
    return out


def fetch_koobin(house_id: str, base: str, genre: str = "", skip: str = "", expand_ranges: bool = False) -> list[Performance]:
    skip_rx = re.compile(r"visita|abono|tarjeta regalo|ekskursij|ekskursioon|gift|vale regalo" + ("|" + skip if skip else ""), re.I)
    soup = BeautifulSoup(get_text(base.rstrip("/") + "/"), "lxml")
    out = []
    for t in soup.select(".gTitSpan"):
        card = t
        for _ in range(8):
            card = card.parent
            if card is None or card.select_one(".dataE"):
                break
        if card is None:
            continue
        title = clean(t.get_text())
        title = title.title() if title.isupper() and len(title) > 3 else title
        sub = card.select_one(".gSubtitol")
        sub = clean(sub.get_text(" ")) if sub else ""
        if not title or _SKIP.search(title) or skip_rx.search(title + " " + sub):
            continue
        dtxt = clean(card.select_one(".dataE").get_text(" "))
        # Ett kort är en föreställning ("28/11/2026 19:00" eller "2026-12-02 11:15"). Kort med ett intervall
        # ("2. detsember – 31. jaanuar") har sina datum bara i JS-kalendern på evenemangssidan och tas inte med.
        dates = re.findall(r"(\d{1,2})[/.](\d{1,2})[/.](\d{4})(?:\D{0,3}(\d{1,2}[:.]\d{2}))?", dtxt)
        if not dates:
            dates = [(d, mth, y, tm) for y, mth, d, tm in
                     re.findall(r"(\d{4})-(\d{2})-(\d{2})(?:\D{0,3}(\d{1,2}[:.]\d{2}))?", dtxt)]
        sala = card.select_one(".nomEspai")
        box = card
        for _ in range(4):  # köpknappen ligger ibland bredvid textblocket
            if box.select_one("a.buttonGrid[href]") or box.parent is None:
                break
            box = box.parent
        a = (box.select_one("a.buttonGrid[href]") or card.find("a", href=re.compile(r"Ev_id=\d+"))
             or card.find_parent("a", href=re.compile(r"Ev_id=\d+")))
        url = urljoin(base, a["href"]) if a and not a["href"].startswith("javascript") else base
        if len(dates) != 1:
            if not expand_ranges or url == base:
                continue
            try:
                days = _koobin_event_days(get_text(url))
            except Exception:
                continue
            for date, tm in days:
                out.append(Performance(
                    house_id=house_id, title=title, date=date, time=tm,
                    genre=guess_genre({"title": title, "desc": sub}, genre), venue=clean(sala.get_text()) if sala else "",
                    url=url, ticket_url=url,
                ))
            continue
        for d, mth, y, tm in dates:
            out.append(Performance(
                house_id=house_id, title=title, date=f"{y}-{int(mth):02d}-{int(d):02d}", time=_time(tm or ""),
                genre=guess_genre({"title": title, "desc": sub}, genre), venue=clean(sala.get_text()) if sala else "",
                url=url, ticket_url=url,
            ))
    return _future(out)


# ---------------------------------------------------------------- Lietuvos nacionalinis operos ir baleto teatras, Vilnius
# Kalendersidan har alla kommande föreställningar inbäddade: var calendarEvent={..., "shows":[...]}.

LNOBT = "https://www.opera.lt"
_LT_CATS = [("opera", "Opera"), ("balet", "Balett/dans"), ("koncert", "Konsert"), ("vaik", "Barn & unga"),
            ("operet", "Operett"), ("miuzikl", "Musikal")]


def parse_lnobt(html: str) -> list[Performance]:
    m = re.search(r"var calendarEvent=(\{.*?\});", html)
    if not m:
        return []
    out = []
    for sh in json.loads(m.group(1)).get("shows") or []:
        dt = sh.get("date_time") or {}
        title = clean(sh.get("title"))
        cat = clean(sh.get("category_title"))
        try:
            date = f"{int(dt['y']):04d}-{int(dt['m']):02d}-{int(dt['d']):02d}"
        except (KeyError, ValueError, TypeError):
            continue
        if not title or _SKIP.search(title) or re.search(r"edukacij|ekskursij|repeticij|paskait", cat + " " + title, re.I):
            continue
        tk = sh.get("ticket") or {}
        out.append(Performance(
            house_id="lnobt", title=title, date=date, time=f"{int(dt.get('h24') or 0):02d}:{dt.get('i') or '00'}",
            genre=next((g for k, g in _LT_CATS if k in cat.lower()), "") or guess_genre({"title": title, "genre": cat}),
            venue=clean(sh.get("location_title")), url=urljoin(LNOBT, sh.get("view_url") or "/repertuaras/kalendorius/11"),
            ticket_url=tk.get("status_url") or "",
            status="utsalt" if "sold" in str(tk.get("status")).lower() or "parduota" in str(tk.get("status_title")).lower() else "",
        ))
    return out


def fetch_lnobt() -> list[Performance]:
    return _future(parse_lnobt(get_text(LNOBT + "/repertuaras/kalendorius/11")))


# ---------------------------------------------------------------- Opera Națională București
# Månadskalendern /calendar/?luna=<M>&anul=<YYYY>: .calendar-day med "Luni, 16/11/2026" och .calendar-event.

BUCURESTI = "https://operanb.ro"
_RO_LABEL = [("oper", "Opera"), ("balet", "Balett/dans"), ("concert", "Konsert"), ("copii", "Barn & unga"),
             ("operet", "Operett"), ("musical", "Musikal")]


def parse_bucuresti(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for day in soup.select(".calendar-day"):
        ds = day.select_one(".calendar-date-small")
        m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", ds.get_text() if ds else "")
        if not m:
            continue
        date = f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
        for ev in day.select(".calendar-event"):
            a = ev.select_one("a.calendar-event-title")
            if not a:
                continue
            title = clean(a.get_text())
            title = title.title() if title.isupper() and len(title) > 3 else title
            label = ev.select_one(".calendar-event-label")
            label = clean(label.get_text()) if label else ""
            if _SKIP.search(title) or re.search(r"tur ghidat|vizit|atelier", title + " " + label, re.I):
                continue
            tm = ev.select_one(".calendar-event-time")
            buy = ev.select_one("a.calendar-event-buy[href]")
            sold = ev.select_one(".calendar-selling")
            out.append(Performance(
                house_id="opera-nationala-bucuresti", title=title, date=date, time=_time(tm.get_text() if tm else ""),
                genre=next((g for k, g in _RO_LABEL if k in label.lower()), "") or guess_genre({"title": title, "genre": label}),
                url=a["href"].split("#")[0], ticket_url=buy["href"] if buy else "",
                status="utsalt" if sold and "sold out" in sold.get_text().lower() else "",
            ))
    return out


def fetch_bucuresti() -> list[Performance]:
    out = []
    for y, m in _months(8):
        rows = parse_bucuresti(get_text(f"{BUCURESTI}/calendar/?luna={m}&anul={y}"))
        if not rows and out:
            break
        out += rows
    return _future(out)


# ---------------------------------------------------------------- Софийска опера и балет
# Månadssidor /calendar/<YYYY-MM>: .section per dag (dagnummer), article.item med ikonklass för genren.

SOFIA = "https://www.operasofia.bg"
_BG_ICON = {"opera": "Opera", "ballet": "Balett/dans", "concert": "Konsert", "operetta": "Operett",
            "musical": "Musikal", "children": "Barn & unga", "kids": "Barn & unga"}


def parse_sofia(html: str, year: int, month: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for sec in soup.select(".section"):
        dn = sec.select_one(".calendar-date .day-number")
        if not dn or not dn.get_text(strip=True).isdigit():
            continue
        date = f"{year:04d}-{month:02d}-{int(dn.get_text(strip=True)):02d}"
        for it in sec.select("article.item"):
            nm = it.select_one(".item__description__name")
            if not nm:
                continue
            title = clean(nm.get_text())
            title = title.capitalize() if title.isupper() else title
            icon = " ".join(it.select_one(".item__icon-wrapper i").get("class", [])) if it.select_one(".item__icon-wrapper i") else ""
            author = it.select_one(".item__description__author")
            author = clean(author.get_text()) if author else ""
            if _SKIP.search(title) or "behind" in icon or re.search(r"екскурз|обиколк", title, re.I):
                continue  # "behind the scenes"-program och rundturer tas inte med
            tm = it.select_one(".start-time__hour")
            a = it.select_one(".item__description a[href]")
            scene = it.select_one(".item__location__scene")
            btns = clean(it.select_one(".item__buttons").get_text(" ")).lower() if it.select_one(".item__buttons") else ""
            genre = next((g for k, g in _BG_ICON.items() if f"performance-{k}" in icon), "") or _ru_genre(author)
            out.append(Performance(
                house_id="sofia-opera", title=title, date=date, time=_time(tm.get_text() if tm else ""),
                genre=genre or guess_genre({"title": title, "desc": author}), venue=clean(scene.get_text()) if scene else "",
                url=a["href"] if a else SOFIA + "/calendar", status="utsalt" if "разпродаден" in btns else "",
            ))
    return out


def fetch_sofia() -> list[Performance]:
    out = []
    for y, m in _months(8):
        rows = parse_sofia(get_text(f"{SOFIA}/calendar/{y}-{m:02d}"), y, m)
        if not rows and out:
            break
        out += rows
    return _future(out)


# ---------------------------------------------------------------- Εθνική Λυρική Σκηνή, Athína
# Månadskalendern (k2pro, ajax) länkar varje speldag till en sökning ?view=search&from=D&to=D som listar
# produktionerna den dagen. Klockslag finns inte i listan.

GNO = "https://www.nationalopera.gr"
_GR_CATS = [("όπερα", "Opera"), ("μπαλέτο", "Balett/dans"), ("χορ", "Balett/dans"), ("συναυλ", "Konsert"),
            ("ρεσιτάλ", "Konsert"), ("παιδ", "Barn & unga"), ("οπερέτ", "Operett"), ("μιούζικαλ", "Musikal")]


def parse_gno_day(html: str, date: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".genericItemView"):
        a = it.select_one(".genericItemTitle a")
        if not a:
            continue
        title = clean(a.get_text())
        cat = it.select_one(".sinfoUpTitle")
        cat = clean(cat.get_text()) if cat else ""
        comp = it.select_one(".cf_dimiourgos")
        if _SKIP.search(title) or re.search(r"ξενάγ|εργαστ|ομιλί|διάλεξ|^ημέρες ", title.lower() + " " + cat.lower()):
            continue
        out.append(Performance(
            house_id="greek-national-opera", title=title, date=date,
            genre=next((g for k, g in _GR_CATS if k in cat.lower()), "") or guess_genre({"title": title, "genre": cat}),
            venue="", url=urljoin(GNO, a["href"]),
        ))
    return out


def fetch_gno() -> list[Performance]:
    import time as _t
    out = []
    for y, m in _months(9):
        cal = get_text(f"{GNO}/component/k2pro/?view=calendar&task=ajax&month={m}&year={y}&display=compact&Itemid=193")
        for d in sorted(set(re.findall(r"view=search&amp;from=(\d{4}-\d{2}-\d{2})&amp;to=\1", cal))):
            out += parse_gno_day(get_text(f"{GNO}/component/k2pro/?view=search&from={d}&to={d}"), d)
            _t.sleep(0.1)
    return _future(out)


def _infer_year(month: int) -> int:
    t = today_se()
    return t.year + (1 if month < t.month - 1 else 0)


# ---------------------------------------------------------------- Hrvatsko narodno kazalište u Zagrebu
# /hr/raspored/: .item med typ (Opera, Balet, Drama, Ostalo) och länk ".../#28.11.15.00" (dag.månad.tim.min).

HNK = "https://www.hnk.hr"
_HR_TYPES = {"opera": "Opera", "balet": "Balett/dans", "koncert": "Konsert", "opereta": "Operett", "mjuzikl": "Musikal"}


def parse_hnk(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".item"):
        a = it.select_one(".title a[href]")
        m = re.search(r"#(\d{1,2})\.(\d{1,2})\.(\d{1,2})\.(\d{2})", a["href"]) if a else None
        typ = it.select_one(".type")
        typ = clean(typ.get_text()).lower() if typ else ""
        if not m or typ not in _HR_TYPES:
            continue  # drama och "ostalo" (rundvisningar m.m.) tas inte med
        h3 = it.select_one(".title h3")
        title = clean(h3.get_text()) if h3 else clean(a.get_text())
        mo = int(m.group(2))
        btn = it.select_one(".tickets button")
        out.append(Performance(
            house_id="hnk-zagreb", title=title, date=f"{_infer_year(mo):04d}-{mo:02d}-{int(m.group(1)):02d}",
            time=f"{int(m.group(3)):02d}:{m.group(4)}", genre=_HR_TYPES[typ], url=urljoin(HNK, a["href"].split("#")[0]),
            status="utsalt" if btn and "rasprodano" in btn.get_text().lower() else "",
        ))
    return out


def fetch_hnk() -> list[Performance]:
    return _future(parse_hnk(get_text(HNK + "/hr/raspored/")))


# ---------------------------------------------------------------- Narodno pozorište u Beogradu
# /repertoar: article.np-agenda-item med typ (Опера, Балет, Драма …), "28." + "нов · Суб", tid och scen.

NP_BG = "https://www.narodnopozoriste.rs"
_SR_MON = {"јан": 1, "феб": 2, "мар": 3, "апр": 4, "мај": 5, "јун": 6, "јул": 7, "авг": 8, "сеп": 9, "окт": 10,
           "нов": 11, "дец": 12}
_SR_TYPES = [("опер", "Opera"), ("балет", "Balett/dans"), ("концерт", "Konsert"), ("оперет", "Operett"), ("мјузикл", "Musikal")]


_SR_LAT = dict(zip("абвгдђежзијклљмнњопрстћуфхцчџш",
                   ["a", "b", "v", "g", "d", "đ", "e", "ž", "z", "i", "j", "k", "l", "lj", "m", "n", "nj", "o", "p", "r",
                    "s", "t", "ć", "u", "f", "h", "c", "č", "dž", "š"]))


def _sr_latin(text: str) -> str:
    """Serbisk kyrilliska -> serbisk latinsk skrift (officiell; 'Крцко Орашчић' -> 'Krcko Oraščić')."""
    out = []
    for ch in text:
        r = _SR_LAT.get(ch.lower())
        out.append(ch if r is None else (r if ch.islower() else r[:1].upper() + r[1:]))
    return "".join(out)


def parse_np_bg(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select("article.np-agenda-item"):
        typ = it.select_one(".np-agenda-type")
        typ = clean(typ.get_text()).lower() if typ else ""
        genre = next((g for k, g in _SR_TYPES if k in typ), "")
        d = it.select_one(".np-agenda-date")
        a = it.select_one("h2 a[href]")
        if not genre or not d or not a:
            continue  # drama tas inte med
        dm = re.search(r"(\d{1,2})\.", d.get_text())
        mo = next((v for k, v in _SR_MON.items() if k in d.get_text().lower()), 0)
        if not dm or not mo:
            continue
        tm = it.select_one(".np-agenda-time")
        stage = it.select_one(".np-agenda-stage")
        sold = it.select_one(".np-ticket-button--sold")
        cyr = clean(a.get_text())
        out.append(Performance(
            house_id="narodno-pozoriste-beograd", title=_sr_latin(cyr), titles={"sr": cyr} if cyr != _sr_latin(cyr) else {},
            date=f"{_infer_year(mo):04d}-{mo:02d}-{int(dm.group(1)):02d}", time=_time(tm.get_text() if tm else ""),
            genre=genre, venue=clean(stage.get_text()) if stage else "", url=urljoin(NP_BG, a["href"].split("?")[0]),
            status="utsalt" if sold else "",
        ))
    return out


def fetch_np_bg() -> list[Performance]:
    return _future(parse_np_bg(get_text(NP_BG + "/repertoar")))


# ---------------------------------------------------------------- Opera Wrocławska
# /en/repertuar listar hela säsongen; varje föreställning länkar till "<produktion>?date=2026-12-02T16:30".

WROCLAW = "https://www.opera.wroclaw.pl"
_WRO_LABEL = [("opera", "Opera"), ("ballet", "Balett/dans"), ("concert", "Konsert"), ("children", "Barn & unga"),
              ("family", "Barn & unga"), ("musical", "Musikal"), ("operetta", "Operett")]


def parse_wroclaw(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".performance-item"):
        a = it.select_one(".performance-item__title a[href]")
        m = re.search(r"\?date=(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})", a["href"]) if a else None
        if not m:
            continue
        title = clean(a.get_text())
        label = it.select_one(".performance-item__label")
        label = clean(label.get_text()) if label else ""
        meta = it.select_one(".performance-item__meta")
        meta = clean(meta.get_text()) if meta else ""
        if _SKIP.search(title) or re.search(r"tour|workshop|lecture|exhibition", label + " " + meta, re.I):
            continue
        acts = clean(it.select_one(".performance-item__actions").get_text(" ")).lower() if it.select_one(".performance-item__actions") else ""
        out.append(Performance(
            house_id="opera-wroclawska", title=title, date=m.group(1), time=f"{m.group(2)}:{m.group(3)}",
            genre=next((g for k, g in _WRO_LABEL if k in (label + " " + meta).lower()), "") or guess_genre({"title": title}),
            url=a["href"], status="utsalt" if "no seats" in acts else "",
        ))
    return out


def fetch_wroclaw() -> list[Performance]:
    return _future(parse_wroclaw(get_text(WROCLAW + "/en/repertuar")))


# ---------------------------------------------------------------- Opera Bałtycka, Gdańsk
# POST /repertuar/filterAjax {"page": n, "filters": {"yearMonth": "YYYY-MM"}} ger HTML-listan för månaden;
# varje föreställning länkar till /wydarzenie/<produktion>/<YYYY-MM-DD_HH:MM>.

GDANSK = "https://operabaltycka.pl"


def parse_gdansk(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".repertoire-list-item"):
        a = it.find("a", href=re.compile(r"/wydarzenie/[^/]+/\d{4}-\d{2}-\d{2}_\d{2}:\d{2}"))
        t = it.select_one(".repertoire-list-item__title")
        if not a or not t:
            continue
        m = re.search(r"/(\d{4}-\d{2}-\d{2})_(\d{2}):(\d{2})", a["href"])
        title = clean(t.get_text())
        tags = " ".join(clean(x.get_text()) for x in it.select(".tag")).lower()
        author = it.select_one(".repertoire-list-item__author")
        author = clean(author.get_text()) if author else ""
        if _SKIP.search(title) or _PL_SKIP.search(title + " " + tags):
            continue
        out.append(Performance(
            house_id="opera-baltycka", title=title, date=m.group(1), time=f"{m.group(2)}:{m.group(3)}",
            genre=next((g for k, g in _PL_GENRES if k in tags), "") or guess_genre({"title": title, "desc": author}),
            url=urljoin(GDANSK, a["href"]),
        ))
    return out


def fetch_gdansk() -> list[Performance]:
    import common
    out = []
    for y, m in _months(9):
        for page in range(1, 6):
            r = common._session.post(GDANSK + "/repertuar/filterAjax", timeout=common.TIMEOUT,
                                     json={"page": str(page), "filters": {"yearMonth": f"{y}-{m:02d}"}},
                                     headers={"Accept": "application/json"})
            r.raise_for_status()
            d = r.json()
            rows = parse_gdansk(d.get("entitiesHtml") or "")
            out += rows
            pages = d.get("pages")
            if not rows or not isinstance(pages, int) or page >= pages:
                break
    return _future(out)


# ---------------------------------------------------------------- Latvijas Nacionālā opera un balets, Riga
# Biljettsajtens månadsvy /lv/from/<Y>/<M>/1/to/<Y>/<M>/<sista dagen>: article[data-role=calendar-block-event].

RIGA = "https://biletes.opera.lv"


def parse_riga(html: str, year: int, month: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select('article[data-role="calendar-block-event"]'):
        fig = it.select_one(".calendar-list-entry__date figure")
        a = it.select_one(".calendar-list-entry__title a[href]")
        if not fig or not a or not fig.get_text(strip=True).isdigit():
            continue
        title = clean(a.get_text())
        title = title.capitalize() if title.isupper() else title
        info = clean(it.select_one(".calendar-list-entry__info").get_text(" ")) if it.select_one(".calendar-list-entry__info") else ""
        if _SKIP.search(title) or re.search(r"ekskursij|lekcij|meistarklas", title + " " + info, re.I):
            continue
        tm = it.select_one(".calendar-list-entry__day time")
        tk = clean(it.select_one(".calendar-list-entry__tickets").get_text(" ")).lower() if it.select_one(".calendar-list-entry__tickets") else ""
        t = (title + " " + info).lower()
        genre = ("Balett/dans" if "balet" in t else "Opera" if "opera" in t else "Konsert" if "koncert" in t
                 else guess_genre({"title": title, "desc": info}))
        out.append(Performance(
            house_id="latvijas-nacionala-opera", title=title,
            date=f"{year:04d}-{month:02d}-{int(fig.get_text(strip=True)):02d}", time=_time(tm.get_text() if tm else ""),
            genre=genre, url=urljoin(RIGA, a["href"]), ticket_url=urljoin(RIGA, a["href"]),
            status="utsalt" if "izpārdots" in tk else "",
        ))
    return out


_RIGA_TYPES = {"opera": "Opera", "balets": "Balett/dans", "koncerts": "Konsert", "visai-gimenei": "Barn & unga",
               "izglitiba": "Barn & unga"}


def _riga_genres() -> dict:
    """Titel (gemener) -> genre, från repertoarsidorna på opera.lv (biljettsajten saknar genre)."""
    out = {}
    for path, genre in _RIGA_TYPES.items():
        try:
            soup = BeautifulSoup(get_text(f"https://www.opera.lv/lv/repertuars/{path}/"), "lxml")
        except Exception:
            continue
        for t in soup.select(".performance__title"):
            out.setdefault(clean(t.get_text()).lower(), genre)
    return out


def fetch_riga() -> list[Performance]:
    import calendar
    genres = _riga_genres()
    out = []
    for y, m in _months(9):
        last = calendar.monthrange(y, m)[1]
        rows = parse_riga(get_text(f"{RIGA}/lv/from/{y}/{m}/1/to/{y}/{m}/{last}"), y, m)
        if not rows and out:
            break
        out += rows
    for p in out:
        g = genres.get(p.title.lower())
        if g:
            p.genre = g
    return _future(out)


# ---------------------------------------------------------------- Геликон-опера, Moskva
# /ru/playbill: tabell, en rad per föreställning (datum, titel+anteckning, tonsättare, tid, sal, biljettlänk).

HELIKON = "https://www.helikon.ru"


def parse_helikon(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for tr in soup.select("tr"):
        td = tr.find_all("td")
        a = tr.select_one("a.title[href]")
        if len(td) < 5 or not a:
            continue
        date = _date(td[0].get_text())
        title = clean(a.get_text())
        rest = clean(td[1].get_text(" "))[len(title):].strip()
        if not date or _SKIP.search(title) or re.search(r"экскурс|лекци|мастер-класс", title + " " + rest, re.I):
            continue
        comp = clean(td[2].get_text())
        buy = tr.select_one('a[href*="buy-tickets"]')
        out.append(Performance(
            house_id="helikon-opera", title=title, date=date, time=_time(td[3].get_text()),
            genre=_ru_genre(rest) or guess_genre({"title": title, "desc": rest}, "Opera" if comp else ""),
            venue=clean(td[4].get_text()), url=urljoin(HELIKON, a["href"]), ticket_url=buy["href"] if buy else "",
            note="premiere" if rest.lower().startswith("премьера") else "",
        ))
    return out


def fetch_helikon() -> list[Performance]:
    return _future(parse_helikon(get_text(HELIKON + "/ru/playbill")))


# ---------------------------------------------------------------- Новая Опера, Moskva
# /playbill/: .playbill-tmb-group per föreställning – dag, månad ("ноя") och "Сб, 12:00" – med .afisha-list-item.

NOVAYA = "https://novayaopera.ru"
_RU_ABBR = {"янв": 1, "фев": 2, "мар": 3, "апр": 4, "май": 5, "мая": 5, "июн": 6, "июл": 7, "авг": 8, "сен": 9,
            "окт": 10, "ноя": 11, "дек": 12}


def parse_novaya(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for g in soup.select(".playbill-tmb-group"):
        num = g.select_one(".playbill-tmb-group-date-num")
        desc = g.select_one(".playbill-tmb-group-date-desc")
        if not num or not desc or not num.get_text(strip=True).isdigit():
            continue
        dtxt = clean(desc.get_text(" ")).lower()
        mo = next((v for k, v in _RU_ABBR.items() if dtxt.startswith(k)), 0)
        if not mo:
            continue
        date = f"{_infer_year(mo):04d}-{mo:02d}-{int(num.get_text(strip=True)):02d}"
        for it in g.select(".afisha-list-item"):
            t = it.select_one(".afisha-list-item-ttl")
            a = it.select_one("a[href]")
            if not t:
                continue
            title = clean(t.get_text())
            info = it.select_one(".afisha-list-item-info")
            info = clean(info.get_text(" ")) if info else ""
            if _SKIP.search(title) or re.search(r"экскурс|лекци|мастер-класс|встреча", title + " " + info, re.I):
                continue
            tags = " ".join(clean(x.get_text()) for x in it.select(".article-info-item-tag")).lower()
            out.append(Performance(
                house_id="novaya-opera", title=title, date=date, time=_time(dtxt),
                genre=_ru_genre(info) or ("Barn & unga" if "детям" in (a["href"] if a else "") else "")
                or guess_genre({"title": title, "desc": info + " " + tags}),
                url=urljoin(NOVAYA, a["href"]) if a else NOVAYA + "/playbill/",
            ))
    return out


def fetch_novaya() -> list[Performance]:
    return _future(parse_novaya(get_text(NOVAYA + "/playbill/")))


# ---------------------------------------------------------------- МАМТ (Stanislavskij och Nemirovitj-Dantjenko), Moskva
# Startsidan listar kommande föreställningar som a.card med "?date=28.11.26-16:00" i länken och typ (ОПЕРА, БАЛЕТ …).

MAMT = "https://stanmus.ru"


def parse_mamt(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for a in soup.select("a.card[href]"):
        m = re.search(r"\?date=(\d{2})\.(\d{2})\.(\d{2})-(\d{2}):(\d{2})", a["href"])
        h3 = a.select_one(".card__title h3")
        if not m or not h3:
            continue
        typ = a.select_one(".card__type h5")
        typ = clean(typ.get_text()) if typ else ""
        title = clean(h3.get_text())
        if "клуб" in typ.lower() or _SKIP.search(title) or re.search(r"экскурс|лекци|мастер-класс", title, re.I):
            continue
        out.append(Performance(
            house_id="stanislavsky", title=title, date=f"20{m.group(3)}-{m.group(2)}-{m.group(1)}",
            time=f"{m.group(4)}:{m.group(5)}", genre=_ru_genre(typ) or guess_genre({"title": title, "genre": typ}),
            url=a["href"], ticket_url=a["href"],
        ))
    return out


def fetch_mamt() -> list[Performance]:
    return _future(parse_mamt(get_text(MAMT + "/")))


# ---------------------------------------------------------------- Irish National Opera (turnerar)
# /whats-on/calendar: tr.when med data-when="YYYYMMDD", tid ("5pm"), titel, ort + spelplats, biljettlänk.

INO = "https://www.irishnationalopera.ie"


def _ampm(text: str) -> str:
    m = re.search(r"(\d{1,2})(?:[.:](\d{2}))?\s*(am|pm)", text or "", re.I)
    if not m:
        return _time(text)
    h = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "pm" else 0)
    return f"{h:02d}:{m.group(2) or '00'}"


def parse_ino(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for tr in soup.select("tr.when[data-when]"):
        w = tr["data-when"]
        a = tr.select_one(".td-details h2 a")
        if not re.match(r"\d{8}$", w) or not a:
            continue
        title = clean(a.get_text())
        det = tr.select_one(".td-details")
        city = det.select_one("strong")
        city = clean(city.get_text()) if city else ""
        venue = clean(det.get_text(" ").split(city, 1)[-1]) if city else ""
        tm = tr.select_one(".time")
        book = tr.select_one(".td-buttons a[href]")
        if _SKIP.search(title):
            continue
        out.append(Performance(
            house_id="irish-national-opera", title=title, date=f"{w[:4]}-{w[4:6]}-{w[6:]}",
            time=_ampm(tm.get_text() if tm else ""), genre=guess_genre({"title": title}, "Opera"),
            venue=venue, city=city, url=a["href"], ticket_url=book["href"] if book else "",
            status="utsalt" if book and "sold-out" in " ".join(book.get("class", [])) else "",
        ))
    return out


def fetch_ino() -> list[Performance]:
    return _future(parse_ino(get_text(INO + "/whats-on/calendar")))


# ---------------------------------------------------------------- Scottish Opera (turnerar)
# Säsongssidan länkar till /shows/<produktion>/; där står datumen i löptext per spelplats:
# "<strong>Theatre Royal Glasgow:</strong><br>6 & 11 February 2027, 7.15pm<br>14 February 2027, 3pm".

SCOTTISH = "https://www.scottishopera.org.uk"
_EN_MON = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                            "september", "october", "november", "december"])}


def _en_date_lines(text: str) -> list[tuple[str, str]]:
    """'6 & 11 February 2027, 7.15pm' -> [('2027-02-06','19:15'), ('2027-02-11','19:15')]"""
    out = []
    m = re.search(r"((?:\d{1,2}(?:st|nd|rd|th)?\s*(?:,|&|and)?\s*)+)\s*([A-Za-z]+)\s+(\d{4})(?:\s*,?\s*(.*))?", text)
    if not m or m.group(2).lower() not in _EN_MON:
        return out
    mo, y = _EN_MON[m.group(2).lower()], int(m.group(3))
    tm = _ampm(m.group(4) or "")
    for d in re.findall(r"\d{1,2}", m.group(1)):
        out.append((f"{y:04d}-{mo:02d}-{int(d):02d}", tm))
    return out


def parse_scottish_show(html: str, url: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    h1 = soup.select_one("h1") or soup.select_one('meta[property="og:title"]')
    title = clean(h1.get("content") if h1 and h1.name == "meta" else (h1.get_text() if h1 else ""))
    title = re.split(r"\s+[|–-]\s+Scottish Opera", title)[0]
    sec = soup.select_one('section[id^="dates-locations"]')
    if not title or not sec:
        return []
    out = []
    for p in sec.select("p"):
        parts = [clean(x) for x in p.get_text("\n").split("\n") if clean(x)]
        venue = ""
        for line in parts:
            if line.endswith(":"):
                venue = line[:-1]
                continue
            for date, tm in _en_date_lines(line):
                out.append(Performance(house_id="scottish-opera", title=title, date=date, time=tm,
                                       genre=guess_genre({"title": title}, "Opera"), venue=venue, url=url))
    return out


def fetch_scottish() -> list[Performance]:
    season = get_text(SCOTTISH + "/what-s-on/")
    links = sorted(set(re.findall(r'href="(/shows/[a-z0-9-]+/)"', season)))
    if not links:
        for path in re.findall(r'href="(/what-s-on/\d{6}-season/)"', season)[:2]:
            links += re.findall(r'href="(/shows/[a-z0-9-]+/)"', get_text(SCOTTISH + path))
    out = []
    for path in sorted(set(links)):
        try:
            out += parse_scottish_show(get_text(SCOTTISH + path), SCOTTISH + path)
        except Exception:
            continue
    return _future(out)


# ---------------------------------------------------------------- Welsh National Opera (turnerar)
# Kalenderns JSON /api/calendar/instances.json: datum "28-11-26", tid "7.30pm", titel, spelplats, biljettlänk.

WNO = "https://wno.org.uk"


def parse_wno(rows: list[dict]) -> list[Performance]:
    out = []
    for e in rows:
        m = re.match(r"(\d{2})-(\d{2})-(\d{2})$", e.get("date") or "")
        title = clean(e.get("title1"))
        if not m or not title or _SKIP.search(title) or e.get("isSupplementary"):
            continue
        sub = clean(e.get("title2"))
        out.append(Performance(
            house_id="welsh-national-opera", title=title, date=f"20{m.group(3)}-{m.group(2)}-{m.group(1)}",
            time=_ampm(e.get("time") or ""), genre=guess_genre({"title": title, "desc": sub}, "Opera"),
            venue=clean(e.get("venueTitle")), url=e.get("eventLink") or WNO + "/whats-on",
            ticket_url=e.get("ticketButtonLink") or "", note=clean(e.get("instanceNote")),
            status="utsalt" if e.get("ticketButtonDisabled") else "",
        ))
    return out


def fetch_wno() -> list[Performance]:
    return _future(parse_wno(get_json(WNO + "/api/calendar/instances.json?locale=en_gb").get("data") or []))


# ---------------------------------------------------------------- Opéra National de Bordeaux
# /calendar?field_date_show_date_value=<YYYY-MM>: div.card-event[data-date="17/11"] med tid, titel, sal, biljettlänk.

BORDEAUX = "https://www.opera-bordeaux.com"


def parse_bordeaux(html: str, year: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for ev in soup.select(".card-event[data-date]"):
        m = re.match(r"(\d{1,2})/(\d{1,2})$", ev["data-date"])
        h4 = ev.select_one("h4")
        if not m or not h4:
            continue
        title = clean(h4.get_text())
        tm = ev.select_one(".date-heure")
        venue = ev.select_one(".info-icon")
        ticket = ev.select_one('a[href*="billetterie"]')
        txt = clean(ev.get_text(" "))
        tag = clean(txt.split("click me")[-1]) if "click me" in txt else ""
        tag = re.sub(r"^\d{1,2}[:.]\d{2}\s*", "", tag)
        if _SKIP.search(title) or re.search(r"visite|atelier|rencontre|conférence", title + " " + tag, re.I):
            continue
        out.append(Performance(
            house_id="opera-bordeaux", title=title, date=f"{year:04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}",
            time=_time(tm.get_text() if tm else ""), genre=guess_genre({"title": title, "genre": tag}),
            venue=clean(venue.get_text()) if venue else "", url=ticket["href"] if ticket else BORDEAUX + "/calendar",
            ticket_url=ticket["href"] if ticket else "",
        ))
    return out


def fetch_bordeaux() -> list[Performance]:
    out = []
    for y, m in _months(9):
        rows = parse_bordeaux(get_text(f"{BORDEAUX}/calendar?field_date_show_date_value={y}-{m:02d}"), y)
        out += [p for p in rows if p.date.startswith(f"{y}-{m:02d}")]
    return _future(out)


# ---------------------------------------------------------------- Théâtre des Champs-Élysées, Paris
# /calendrier?slug=<YY-MM>: .calendar__day.has-events med "2 mars" och li.calendar__event (tid "20h00" + länk).
# Genren står i länken: /saison-2026-27/<genre>/<produktion>.

TCE = "https://www.theatrechampselysees.fr"
_TCE_GENRE = [("opera", "Opera"), ("danse", "Balett/dans"), ("concert", "Konsert"), ("recital", "Konsert"),
              ("musique", "Konsert"), ("famille", "Barn & unga")]


def parse_tce(html: str, year: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for day in soup.select(".calendar__day.has-events"):
        nm = day.select_one(".calendar__name")
        m = re.search(r"(\d{1,2})\s+([a-zéû]+)", clean(nm.get_text(" ")).lower()) if nm else None
        mo = _MONTHS_ANY.get(m.group(2)) if m else None
        if not mo:
            continue
        for ev in day.select(".calendar__event"):
            a = ev.select_one("a[href]")
            if not a:
                continue
            parts = [clean(x) for x in a.get_text().split("|") if clean(x)]
            title = parts[0] if parts else ""
            seg = (a["href"].split("/") + ["", "", ""])[2].lower()
            if not title or _SKIP.search(title) or "avant-premiere" in seg:
                continue
            tm = ev.select_one(".date-value")
            out.append(Performance(
                house_id="theatre-champs-elysees", title=" | ".join(parts[:2]) if len(parts) > 2 else title,
                date=f"{year:04d}-{mo:02d}-{int(m.group(1)):02d}", time=_time((tm.get_text() if tm else "").replace("h", ":")),
                genre=next((g for k, g in _TCE_GENRE if k in seg), "") or guess_genre({"title": title}),
                url=urljoin(TCE, a["href"]),
            ))
    return out


def fetch_tce() -> list[Performance]:
    out = []
    for y, m in _months(9):
        out += parse_tce(get_text(f"{TCE}/calendrier?slug={y % 100:02d}-{m:02d}"), y)
    return _future(out)


# ---------------------------------------------------------------- Opéra de Marseille (Opéra + Odéon)
# /programmation (Drupal-vy, sidnumrerad ?page=<n>): varje produktion med kategori, titel, plats och
# alla föreställningar som <time datetime="2026-11-26T19:00:00Z">.

MARSEILLE = "https://opera-odeon.marseille.fr"


def parse_marseille(html: str) -> list[Performance]:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Paris")
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".views-view-responsive-grid__item"):
        t = it.select_one(".views-field-title a") or it.select_one(".views-field-title")
        if not t:
            continue
        title = clean(t.get_text())
        title = title[:1] + title[1:].lower() if title.isupper() else title
        cat = it.select_one(".views-field-field-categorie-principale")
        cat = clean(cat.get_text()) if cat else ""
        lieu = it.select_one(".views-field-field-lieu2")
        lieu = clean(lieu.get_text()) if lieu else ""
        auteur = it.select_one(".views-field-field-auteur")
        auteur = clean(auteur.get_text()) if auteur else ""
        if _SKIP.search(title) or re.search(r"visite|atelier|conférence|rencontre", title + " " + cat, re.I):
            continue
        href = t.get("href") if t.name == "a" else ""
        for tm in it.select(".views-field-field-dates-des-representations time[datetime]"):
            try:
                dt = datetime.fromisoformat(tm["datetime"].replace("Z", "+00:00")).astimezone(tz)
            except ValueError:
                continue
            out.append(Performance(
                house_id="opera-de-marseille", title=title, date=dt.date().isoformat(), time=dt.strftime("%H:%M"),
                genre=guess_genre({"title": title, "genre": cat, "desc": auteur}), venue=lieu,
                url=urljoin(MARSEILLE, href) if href else MARSEILLE + "/programmation",
            ))
    return out


def fetch_marseille() -> list[Performance]:
    out = []
    for page in range(0, 8):
        html = get_text(MARSEILLE + "/programmation" + (f"?page={page}" if page else ""))
        rows = parse_marseille(html)
        out += rows
        if not rows or f"page={page + 1}" not in html:
            break
    return _future(out)


# ---------------------------------------------------------------- Opéra de Lille
# Startsidans kalender: .calendrier-dates-container.calendrier-YYYY-MM-DD med .date-line (titel, kategori).
# Klockslag finns inte där.

LILLE = "https://www.opera-lille.fr"


def parse_lille(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for c in soup.select(".calendrier-dates-container"):
        m = next((re.match(r"calendrier-(\d{4}-\d{2}-\d{2})$", k) for k in c.get("class", [])
                  if k.startswith("calendrier-2")), None)
        if not m:
            continue
        for line in c.select(".date-line"):
            t = line.select_one(".date-line-titre")
            a = line.select_one("a[href]")
            if not t:
                continue
            title = clean(t.get_text())
            cat = line.select_one(".date-line-categorie")
            cat = clean(cat.get_text()).lower() if cat else ""
            if _SKIP.search(title) or re.search(r"visite|atelier|sieste|rencontre|conférence|open week", cat + " " + title.lower()):
                continue
            out.append(Performance(
                house_id="opera-de-lille", title=title, date=m.group(1),
                genre=guess_genre({"title": title, "genre": cat}), url=a["href"] if a else LILLE,
            ))
    return out


def fetch_lille() -> list[Performance]:
    return _future(parse_lille(get_text(LILLE + "/")))


# ---------------------------------------------------------------- Teatro Carlo Felice, Genova
# Säsongssidorna länkar till /spettacolo/<produktion>/; där står varje föreställning i en tabell:
# td.dkr-calendar-table-date "VE 08/01/2027 (Prima)" + td.dkr-calendar-table-time "Ore 20:30".

CARLO_FELICE = "https://www.carlofelice.it"


def parse_carlo_felice(html: str, url: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    og = soup.select_one('meta[property="og:title"]')
    title = clean(og["content"]) if og and og.get("content") else ""
    title = re.split(r"\s+[–|-]\s+(?:Teatro\s+)?Carlo Felice", title)[0]
    title = title[:1] + title[1:].lower() if title.isupper() else title
    out = []
    for tr in soup.select("tr"):
        d = tr.select_one(".dkr-calendar-table-date")
        if not d or not title:
            continue
        date = _date(d.get_text().replace("/", "."))
        tm = tr.select_one(".dkr-calendar-table-time")
        buy = tr.select_one("a.dkr-link-vivaticket[href]")
        if date:
            out.append(Performance(
                house_id="carlo-felice", title=title, date=date, time=_time(tm.get_text() if tm else ""),
                genre=guess_genre({"title": title, "url": url}), url=url, ticket_url=buy["href"] if buy else "",
                note="premiere" if "prima" in d.get_text().lower() else "",
            ))
    return out


def fetch_carlo_felice() -> list[Performance]:
    links = set()
    for path in ("/rassegna-stagione-opera-danza-musical-2026-27/", "/rassegna-stagione-sinfonica-2026-2027/", "/"):
        try:
            links |= set(re.findall(r'href="(https://www\.carlofelice\.it/spettacolo/[a-z0-9-]+/)"', get_text(CARLO_FELICE + path)))
        except Exception:
            continue
    out = []
    for u in sorted(links):
        try:
            out += parse_carlo_felice(get_text(u), u)
        except Exception:
            continue
    return _future(out)


# ---------------------------------------------------------------- Teatro Comunale di Bologna
# /stagione-presente/?vista=calendario och /stagione-futura/?vista=calendario: section[data-mese-calendario=YYYY-MM]
# med .calendario-giorno (dagnummer) och ett block per föreställning (kategori, titel, plats, tid, länkar).

TCBO = "https://www.tcbo.it"
_IT_CATS = [("opera", "Opera"), ("danza", "Balett/dans"), ("concert", "Konsert"), ("accademia", "Barn & unga"),
            ("famigli", "Barn & unga"), ("ragazz", "Barn & unga")]


def parse_tcbo(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for sec in soup.select("section[data-mese-calendario]"):
        ym = sec["data-mese-calendario"]
        if not re.match(r"\d{4}-\d{2}$", ym):
            continue
        for day in sec.select(".calendario-giorno"):
            n = day.select_one(".calendario-numero")
            if not n or not n.get_text(strip=True).isdigit():
                continue
            date = f"{ym}-{int(n.get_text(strip=True)):02d}"
            for blk in day.select(".calendario-eventi > div"):
                ps = blk.find_all("p", recursive=False)
                if not ps:
                    continue
                title = clean(ps[0].get_text())
                cat = blk.find("span", recursive=False)
                cat = clean(cat.get_text()).lower() if cat else ""
                spans = [clean(x.get_text()) for x in ps[1].find_all("span")] if len(ps) > 1 else []
                info = blk.select_one('a[href*="tcbo.it/evento/"]')
                buy = blk.select_one('a[href*="vivaticket"]')
                if not title or _SKIP.search(title) or re.search(r"visit|incontr|conferenz|prova", title + " " + cat, re.I):
                    continue
                out.append(Performance(
                    house_id="teatro-comunale-bologna", title=title, date=date,
                    time=_time(spans[-1] if spans else ""), venue=spans[0] if len(spans) > 1 else "",
                    genre=next((g for k, g in _IT_CATS if k in cat), "") or guess_genre({"title": title, "genre": cat}),
                    url=info["href"] if info else TCBO, ticket_url=buy["href"].strip() if buy else "",
                ))
    return out


def fetch_tcbo() -> list[Performance]:
    out = []
    for path in ("/stagione-presente/?vista=calendario", "/stagione-futura/?vista=calendario"):
        out += parse_tcbo(get_text(TCBO + path))
    return _future(out)


# ---------------------------------------------------------------- Landestheater Linz (Musiktheater)
# /stuecke listar produktionerna (detail?ref=…); varje produktionssida har sparten ("Oper", "Schauspiel" …)
# och föreställningarna i .lth-termin-3col ("Samstag, 05. Dezember 2026" + "19:30 - 22:10 Uhr" + sal).

LINZ = "https://www.landestheater-linz.at"
_LINZ_SPARTE = {"operette": "Operett", "oper": "Opera", "musical": "Musikal", "tanz": "Balett/dans",
                "ballett": "Balett/dans", "konzert": "Konsert", "junges theater": "Barn & unga"}


def parse_linz(html: str, url: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    h = soup.select_one("h1") or soup.select_one('meta[property="og:title"]')
    title = clean(h.get("content") if h and h.name == "meta" else (h.get_text() if h else ""))
    title = re.split(r"\s+[|–-]\s+Landestheater", title)[0]
    sp = soup.select_one(".lth-p-margin b")
    sparte = clean(sp.get_text()).lower() if sp else ""
    genre = next((g for k, g in _LINZ_SPARTE.items() if k in sparte), "")
    if not title or not genre:
        return []  # skådespel, föredrag m.m. tas inte med
    out = []
    for t in soup.select(".lth-termin-3col"):
        lft = t.select_one(".lth-termin-lft")
        spans = [clean(x.get_text()) for x in lft.find_all("span", recursive=False)] if lft else []
        date = _de_long_date(spans[0] if spans else "")
        if not date:
            continue
        divs = [clean(x.get_text(" ")) for x in lft.find_all("div", recursive=False)]
        btn = t.select_one("[data-lth-url]")
        out.append(Performance(
            house_id="landestheater-linz", title=title, date=date, time=_time(spans[1] if len(spans) > 1 else ""),
            genre=genre, venue=divs[0] if divs else "", url=url, ticket_url=btn["data-lth-url"] if btn else "",
            note="premiere" if len(divs) > 1 and divs[1].lower().startswith("premiere") else "",
        ))
    return out


def fetch_linz() -> list[Performance]:
    refs = set()
    for path in ("/stuecke", "/jungestheater/stuecke"):
        try:
            refs |= set(re.findall(r"detail\?ref=(\d+)", get_text(LINZ + path)))
        except Exception:
            continue
    out = []
    for ref in sorted(refs):
        u = f"{LINZ}/stuecke/detail?ref={ref}"
        try:
            out += parse_linz(get_text(u), u)
        except Exception:
            continue
    return _future(out)


# ---------------------------------------------------------------- Opera Krakowska
# /ajax/repertuar?year=<Y>&month=<M> (kräver X-Requested-With) ger JSON (efter en inledande <script>-rad).

KRAKOW = "https://opera.krakow.pl"


def parse_krakow(text: str) -> list[Performance]:
    i = text.find("{")
    if i < 0:
        return []
    try:
        data = json.loads(text[i:])
    except ValueError:
        return []
    out = []
    for e in data.get("performances") or []:
        base = e.get("0") or {}
        d = ((base.get("date") or {}).get("date") or "")[:10]
        tm = ((base.get("time") or {}).get("date") or "")[11:16]
        title = clean(e.get("title"))
        typ = clean(e.get("type"))
        if not re.match(r"\d{4}-\d{2}-\d{2}$", d) or not title or _SKIP.search(title) or _PL_SKIP.search(title + " " + typ):
            continue
        if re.search(r"jarmark|wydarzenie specjalne", (title + " " + typ).lower()) and "koncert" not in typ.lower():
            continue
        out.append(Performance(
            house_id="opera-krakowska", title=title, date=d, time=tm if tm != "00:00" else "",
            genre=next((g for k, g in _PL_GENRES if k in typ.lower()), "") or guess_genre({"title": title, "genre": typ}),
            venue=clean(e.get("place")), url=f"{KRAKOW}/spektakl/{e.get('slug')}" if e.get("slug") else KRAKOW + "/repertuar",
            ticket_url=e.get("ticketUrl") or base.get("ticketUrl") or "", note="premiere" if base.get("isPremiere") else "",
            status="installt" if base.get("isCanceled") else "",
        ))
    return out


def fetch_krakow() -> list[Performance]:
    from common import get
    out = []
    for y, m in _months(10):
        r = get(f"{KRAKOW}/ajax/repertuar?year={y}&month={m}", headers={"X-Requested-With": "XMLHttpRequest"})
        out += parse_krakow(r.text)
    return _future(out)


# ---------------------------------------------------------------- Budapesti Operettszínház
# POST /ajax/musor_filter (direction=next, month=<månaden före>) ger JSON med HTML för nästa månad.
# Varje föreställning: <a> med "<span>jan.<strong>02</strong>…<span>19:00</span>", h3, Műfaj och Helyszín.

OPERETT = "https://operett.hu"
_HU_MON = {"jan": 1, "febr": 2, "márc": 3, "ápr": 4, "máj": 5, "jún": 6, "júl": 7, "aug": 8, "szept": 9,
           "okt": 10, "nov": 11, "dec": 12}
_HU_GENRE = [("operett", "Operett"), ("musical", "Musikal"), ("opera", "Opera"), ("balett", "Balett/dans"),
             ("tánc", "Balett/dans"), ("koncert", "Konsert"), ("gyerek", "Barn & unga"), ("család", "Barn & unga")]


def parse_operett(html: str, year: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for a in soup.select("a[href]"):
        dspan = a.select_one(".date > span")
        h3 = a.select_one("h3")
        if not dspan or not h3:
            continue
        mtxt = clean(dspan.find(string=True) or "").lower().rstrip(".")
        day = dspan.select_one("strong")
        mo = _HU_MON.get(mtxt)
        if not mo or not day or not day.get_text(strip=True).isdigit():
            continue
        # h3 kan börja med upphovspersoner i ett eget element ("Johann Strauss" + "A cigánybáró")
        own = clean(" ".join(t for t in h3.find_all(string=True, recursive=False)))
        title = own or clean(h3.get_text())
        muf = a.select_one(".mufaj span:last-child")
        muf = clean(muf.get_text()).lower() if muf else ""
        hely = a.select_one(".helyszin span:last-child")
        btn = a.select_one(".btn-order")
        btxt = clean(btn.get_text()).lower() if btn else ""
        if _SKIP.search(title) or "zártkörű" in btxt or re.search(r"színházlátogatás|bejárás", title.lower()):
            continue
        out.append(Performance(
            house_id="budapesti-operettszinhaz", title=title, date=f"{year:04d}-{mo:02d}-{int(day.get_text(strip=True)):02d}",
            time=_time(dspan.get_text(" ")), genre=next((g for k, g in _HU_GENRE if k in muf), "") or guess_genre({"title": title}),
            venue=clean(hely.get_text()) if hely else "", url=a["href"],
            ticket_url=btn.get("href", "") if btn and btn.get("href", "").startswith("http") else "",
            status="utsalt" if "elfogyott" in btxt else "",
        ))
    return out


def fetch_operett() -> list[Performance]:
    import common
    out = []
    t = today_se()
    out += parse_operett(get_text(OPERETT + "/musor"), t.year)
    for y, m in list(_months(9))[:-1]:
        r = common._session.post(OPERETT + "/ajax/musor_filter", timeout=common.TIMEOUT,
                                 data={"direction": "next", "month": f"{y}-{m:02d}", "locale": "0", "repertoar": "0"},
                                 headers={"X-Requested-With": "XMLHttpRequest"})
        r.raise_for_status()
        d = r.json()
        html = " ".join(str(v) for v in d.values())
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        rows = parse_operett(html, ny)
        if not rows:
            break
        out += rows
    return _future(out)


# ---------------------------------------------------------------- Opéra Royal de Wallonie-Liège
# WordPress-API:t listar evenemangen (/wp-json/wp/v2/event) med säsong och typ; på varje evenemangssida står
# föreställningarna som .utick_item h3 "vendredi 29 janvier 2027 - 19h00".

LIEGE = "https://www.operaliege.be"
_LIEGE_TYPES = [("opera", "Opera"), ("ballet", "Balett/dans"), ("danse", "Balett/dans"), ("concert", "Konsert"),
                ("recital", "Konsert"), ("famille", "Barn & unga"), ("jeune", "Barn & unga")]


def parse_liege(html: str, url: str, title: str, genre: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".utick_item"):
        h = it.select_one(".utick_item__header h3")
        txt = clean(h.get_text()) if h else ""
        date = _long_date(txt)
        if not date:
            continue
        seats = " ".join(clean(x.get_text()).lower() for x in it.select(".seats"))
        cats = it.select(".seats")
        out.append(Performance(
            house_id="opera-liege", title=title, date=date, time=_time(txt.split("-")[-1].replace("h", ":")),
            genre=genre, url=url, status="utsalt" if cats and all("complet" in clean(c.get_text()).lower() for c in cats) else "",
        ))
    return out


def fetch_liege() -> list[Performance]:
    import html as _html
    events = []
    for page in range(1, 8):
        try:
            rows = get_json(f"{LIEGE}/wp-json/wp/v2/event?per_page=100&page={page}&lang=fr&_fields=link,title,saison,class_list")
        except Exception:
            break
        if not rows:
            break
        events += rows
        if len(rows) < 100:
            break
    seasons = sorted({x for e in events for x in (e.get("saison") or [])})[-2:]
    out = []
    for e in events:
        if not set(e.get("saison") or []) & set(seasons):
            continue
        classes = " ".join(e.get("class_list") or [])
        title = clean(_html.unescape((e.get("title") or {}).get("rendered") or ""))
        if not title or _SKIP.search(title) or re.search(r"cat_events-activit|types_event-(animation|conference|visite|atelier)", classes) \
                or re.search(r"visite|vente de costumes|conférence|introduction|atelier|journées du patrimoine|movie club", title, re.I):
            continue
        tp = re.findall(r"types_event-([a-z-]+)", classes)
        genre = next((g for k, g in _LIEGE_TYPES if any(k in t for t in tp)), "") or guess_genre({"title": title})
        try:
            out += parse_liege(get_text(e["link"]), e["link"], title, genre)
        except Exception:
            continue
    return _future(out)


# ---------------------------------------------------------------- Staatstheater Nürnberg (opera, balett, konsert)
# /spielplan-26-27 (säsongens sida, kräver Accept-Language): section.event med sparte (h4), titel och länk
# ".../<produktion>/28-11-2026/1900". Skådespelet tas inte med.

NUERNBERG = "https://staatstheater-nuernberg.de"
_NUE_SPARTE = {"oper": "Opera", "ballett": "Balett/dans", "konzert": "Konsert", "staatsphilharmonie": "Konsert",
               "kinderoper": "Barn & unga", "musical": "Musikal", "operette": "Operett"}


def parse_nuernberg(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for sec in soup.select("section.event"):
        a = sec.find("a", href=re.compile(r"/\d{2}-\d{2}-\d{4}/\d{4}$"))
        h2 = sec.select_one("h2")
        sp = sec.select_one("h4")
        if not a or not h2:
            continue
        sparte = clean(sp.get_text()).lower() if sp else ""
        genre = _NUE_SPARTE.get(sparte)
        title = clean(h2.get_text())
        if not genre or _SKIP.search(title) or re.search(r"führung|einführung|aktuelle stunde|lesung", title, re.I):
            continue
        m = re.search(r"/(\d{2})-(\d{2})-(\d{4})/(\d{2})(\d{2})$", a["href"])
        ps = [clean(p.get_text(" ")) for p in sec.find_all("p")]
        venue = next((p for p in ps[::-1] if p and not re.search(r"\d{4}|uhr|einführung", p, re.I)), "")
        ticket = sec.select_one("a.button-tickets[href]")
        out.append(Performance(
            house_id="staatstheater-nuernberg", title=title, date=f"{m.group(3)}-{m.group(2)}-{m.group(1)}",
            time=f"{m.group(4)}:{m.group(5)}", genre=genre, venue=venue.split(" Abo ")[0],
            url=urljoin(NUERNBERG + "/", a["href"]), ticket_url=ticket["href"] if ticket else "",
            note="premiere" if any(p.lower() == "premiere" for p in ps) else "",
        ))
    return out


def fetch_nuernberg() -> list[Performance]:
    t = today_se()
    sy = t.year % 100 if t.month >= 8 else t.year % 100 - 1
    out = []
    for y in (sy, sy + 1):
        try:
            out += parse_nuernberg(get_text(f"{NUERNBERG}/spielplan-{y:02d}-{y + 1:02d}", headers={"Accept-Language": "de"}))
        except Exception:
            if not out:
                raise
    return _future(out)


# ---------------------------------------------------------------- Одеський національний театр опери та балету
# /afisha/: .ticket-item med dag, månad i genitiv ("Листопада"), kategori, titel, tid och biljettlänk.

ODESA = "https://operahouse.od.ua"
_UA_MON = {"січ": 1, "лют": 2, "берез": 3, "квіт": 4, "трав": 5, "черв": 6, "лип": 7, "серп": 8, "верес": 9,
           "жовт": 10, "листоп": 11, "груд": 12}
_UA_CLASS = [("опер", "Opera"), ("балет", "Balett/dans"), ("концерт", "Konsert"), ("глядач", "Barn & unga"),
             ("дит", "Barn & unga"), ("оперет", "Operett"), ("мюзикл", "Musikal")]


def parse_odesa(html: str) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for it in soup.select(".ticket-item"):
        day = it.select_one(".ticket__day")
        mon = it.select_one(".ticket__month")
        a = it.select_one(".ticket__title a[href]")
        if not day or not mon or not a or not day.get_text(strip=True).isdigit():
            continue
        mt = clean(mon.get_text()).lower()
        mo = next((v for k, v in _UA_MON.items() if mt.startswith(k)), 0) or _MONTHS_ANY.get(mt, 0)
        if not mo:
            continue
        title = clean(a.get_text())
        title = title.capitalize() if title.isupper() else title
        cls = it.select_one(".ticket__class")
        cls = clean(cls.get_text()).lower() if cls else ""
        if _SKIP.search(title) or re.search(r"екскурс", title.lower()):
            continue
        tm = it.select_one(".ticket__time")
        buy = it.select_one("a.ticket-link[href]")
        out.append(Performance(
            house_id="opera-odesa", title=title, date=f"{_infer_year(mo):04d}-{mo:02d}-{int(day.get_text(strip=True)):02d}",
            time=_time(tm.get_text() if tm else ""),
            genre=next((g for k, g in _UA_CLASS if k in cls), "") or guess_genre({"title": title}),
            url=a["href"], ticket_url=buy["href"] if buy else "",
        ))
    return out


def fetch_odesa() -> list[Performance]:
    return _future(parse_odesa(get_text(ODESA + "/afisha/")))


# ---------------------------------------------------------------- Teatrul Național de Operă și Balet, Chișinău
# Månadssidor /ro/calendar/<MM-YYYY>: .oneDay med "4 Decembrie", tid och länk /ro/repertory/<typ>/<produktion>.

TNOB = "https://www.tnob.md"
_RO_MON = {m: i + 1 for i, m in enumerate(["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie",
                                            "august", "septembrie", "octombrie", "noiembrie", "decembrie"])}
_TNOB_TYPES = [("opera", "Opera"), ("ballet", "Balett/dans"), ("balet", "Balett/dans"), ("concert", "Konsert"),
               ("operet", "Operett"), ("copii", "Barn & unga")]


def parse_tnob(html: str, year: int) -> list[Performance]:
    soup = BeautifulSoup(html, "lxml")
    out = []
    for day in soup.select(".oneWeek .oneDay"):
        about = day.select_one(".about a[href]")
        dp = day.select_one(".date p")
        if not about or not dp or "inactive" in (day.select_one(".date").get("class") or []):
            continue
        m = re.match(r"(\d{1,2})\s+([A-Za-zăâîșțĂÂÎȘȚ]+)", clean(dp.get_text()))
        mo = _RO_MON.get(m.group(2).lower()) if m else None
        if not mo:
            continue
        big = about.select_one(".big")
        title = clean(big.get_text()) if big else clean(about.get_text())
        if _SKIP.search(title) or "/expozi" in about["href"]:
            continue
        typ = (about["href"].split("/repertory/") + [""])[1].split("/")[0]
        tm = day.select_one(".date span")
        out.append(Performance(
            house_id="opera-chisinau", title=title, date=f"{year:04d}-{mo:02d}-{int(m.group(1)):02d}",
            time=_time(tm.get_text() if tm else ""),
            genre=next((g for k, g in _TNOB_TYPES if k in typ), "") or guess_genre({"title": title}),
            url=about["href"],
        ))
    return out


def fetch_tnob() -> list[Performance]:
    out = []
    for y, m in _months(8):
        out += parse_tnob(get_text(f"{TNOB}/ro/calendar/{m:02d}-{y}"), y)
    return _future(out)


# ---------------------------------------------------------------- Engelska titlar för hus med kyrilliska/grekiska titlar
# Husens engelska sidor har samma uppbyggnad. Föreställningarna kopplas ihop på datum + tid (och länkens id
# där den finns), och den engelska titeln och länken sparas som titles["en"] / urls["en"].

def _id_of(url: str) -> str:
    m = re.search(r"/(?:detail|item|repertoire)/(\d+)", url or "")
    return m.group(1) if m else ""


def _merge_en(rows: list[Performance], en_rows: list[Performance], orig_lang: str, id_only: bool = False) -> list[Performance]:
    by_id, by_dt = {}, {}
    for e in en_rows:
        if _id_of(e.url):
            by_id.setdefault((_id_of(e.url), e.date, e.time), e)
        by_dt.setdefault((e.date, e.time), []).append(e)
    own_dt: dict = {}
    for p in rows:
        own_dt[(p.date, p.time)] = own_dt.get((p.date, p.time), 0) + 1
    for p in rows:
        e = None if id_only else by_id.get((_id_of(p.url), p.date, p.time))
        if e is None:
            cand = by_dt.get((p.date, p.time)) or []
            # strikt läge (utan klockslag/gemensamma id): bara när dagen har en enda föreställning på båda språken
            ok = len(cand) == 1 and (not id_only or own_dt[(p.date, p.time)] == 1)
            e = cand[0] if ok else None
        if e is None or not e.title or e.title == p.title or re.search(r"[\u0400-\u04ff\u0370-\u03ff]", e.title):
            continue
        p.titles = {**p.titles, orig_lang: p.title, "en": e.title}
        if e.url and e.url != p.url:
            p.urls = {**p.urls, orig_lang: p.url, "en": e.url}
    # Samma originaltitel har samma engelska titel: fyll i föreställningar som inte kunde paras ihop
    known = {}
    for p in rows:
        if p.titles.get("en"):
            known.setdefault(p.title, set()).add(p.titles["en"])
    for p in rows:
        en = known.get(p.title)
        if not p.titles.get("en") and en and len(en) == 1:
            p.titles = {**p.titles, orig_lang: p.title, "en": next(iter(en))}
    return rows


def _with_en(fetch, fetch_en, orig_lang: str, id_only: bool = False):
    def run() -> list[Performance]:
        rows = fetch()
        try:
            return _merge_en(rows, fetch_en(), orig_lang, id_only)
        except Exception:
            return rows  # engelska sidan är en bonus; originalet räcker
    return run


def _en_mikhailovsky() -> list[Performance]:
    from europe_custom2 import parse_mikhailovsky, MIKHAILOVSKY
    out = []
    for y, m in _months(8):
        for page in range(1, 10):
            url = f"{MIKHAILOVSKY}/en/afisha/performances/{y}/{m}/" + (f"?PAGEN_1={page}" if page > 1 else "")
            rows = parse_mikhailovsky(get_text(url, headers={"Accept-Language": "en"}), y, m)
            if not rows or all(r.url in {o.url for o in out} for r in rows):
                break
            out += rows
    return out


def _en_novat() -> list[Performance]:
    from europe_custom2 import parse_novat, NOVAT
    t = today_se()
    out = []
    for y, m in _months(8):
        out += parse_novat(get_text(f"{NOVAT}/en/afisha/performances/{y}/{m}/"), t)
    return out


def _en_helikon() -> list[Performance]:
    return parse_helikon(get_text(HELIKON + "/en/playbill"))


def _en_sofia() -> list[Performance]:
    out = []
    for y, m in _months(8):
        out += parse_sofia(get_text(f"{SOFIA}/en/calendar/{y}-{m:02d}"), y, m)
    return out


def _en_kyiv() -> list[Performance]:
    out = []
    for y, m in _months(6):
        for page in range(0, 6):
            html = get_text(f"{KYIV}/en/afisha?month=01-{m:02d}-{y}" + (f"&page={page}" if page else ""))
            rows = parse_kyiv(html, y)
            if not rows:
                break
            out += rows
            if f"page={page + 1}" not in html:
                break
    return out


def _en_odesa() -> list[Performance]:
    return parse_odesa(get_text(ODESA + "/en/afisha/"))


def _en_gno() -> list[Performance]:
    import time as _t
    out = []
    for y, m in _months(9):
        cal = get_text(f"{GNO}/component/k2pro/?view=calendar&task=ajax&month={m}&year={y}&display=compact&Itemid=193")
        for d in sorted(set(re.findall(r"view=search&amp;from=(\d{4}-\d{2}-\d{2})&amp;to=\1", cal))):
            out += [p for p in parse_gno_day(get_text(f"{GNO}/en/component/k2pro/?view=search&from={d}&to={d}"), d)
                    if not re.search(r"\bDays\b|workshop|guided tour|talk", p.title, re.I)]  # som "Ημέρες …" på grekiska
            _t.sleep(0.1)
    return out


def _with_en_all():
    from europe_custom2 import fetch_mikhailovsky, fetch_novat
    return {
        "mikhailovsky": _with_en(fetch_mikhailovsky, _en_mikhailovsky, "ru"),
        "novat": _with_en(fetch_novat, _en_novat, "ru"),
        "helikon-opera": _with_en(fetch_helikon, _en_helikon, "ru"),
        "sofia-opera": _with_en(fetch_sofia, _en_sofia, "bg"),
        "opera-kyiv": _with_en(fetch_kyiv, _en_kyiv, "uk"),
        "opera-odesa": _with_en(fetch_odesa, _en_odesa, "uk"),
        "greek-national-opera": _with_en(fetch_gno, _en_gno, "el", id_only=True),  # utan klockslag: bara på id
    }


CUSTOM3 = {
    "opera-chisinau": fetch_tnob,
    "opera-odesa": fetch_odesa,
    "staatstheater-nuernberg": fetch_nuernberg,
    "rahvusooper-estonia": lambda: fetch_koobin("rahvusooper-estonia", "https://tickets.opera.ee", "",
                                                skip=r"ekskursioon|loeng|ajaloo", expand_ranges=True),
    "opera-liege": fetch_liege,
    "budapesti-operettszinhaz": fetch_operett,
    "opera-krakowska": fetch_krakow,
    "landestheater-linz": fetch_linz,
    "teatro-comunale-bologna": fetch_tcbo,
    "carlo-felice": fetch_carlo_felice,
    "opera-de-marseille": fetch_marseille,
    "opera-de-lille": fetch_lille,
    "theatre-champs-elysees": fetch_tce,
    "opera-bordeaux": fetch_bordeaux,
    "welsh-national-opera": fetch_wno,
    "scottish-opera": fetch_scottish,
    "irish-national-opera": fetch_ino,
    "stanislavsky": fetch_mamt,
    "novaya-opera": fetch_novaya,
    "helikon-opera": fetch_helikon,
    "latvijas-nacionala-opera": fetch_riga,
    "opera-baltycka": fetch_gdansk,
    "opera-wroclawska": fetch_wroclaw,
    "hnk-zagreb": fetch_hnk,
    "narodno-pozoriste-beograd": fetch_np_bg,
    "greek-national-opera": fetch_gno,
    "sofia-opera": fetch_sofia,
    "opera-nationala-bucuresti": fetch_bucuresti,
    "lnobt": fetch_lnobt,
    "les-arts": lambda: fetch_koobin("les-arts", "https://lesarts.koobin.com", "", skip=r"conferènc|conferenc|matins"),
    "teatro-maestranza": lambda: fetch_koobin("teatro-maestranza", "https://teatrodelamaestranza.koobin.events", ""),
    "theater-basel": lambda: fetch_secutix("theater-basel", "https://shop.theater-basel.ch", "", lang="de",
                                           skip=r"theaterteller|menü|training|lesung", skip_topics=("Schaus", "Extras")),
    "grand-theatre-geneve": lambda: fetch_secutix("grand-theatre-geneve", "https://billetterie.gtg.ch", "Opera", lang="fr"),
    "abao-bilbao": lambda: fetch_secutix("abao-bilbao", "https://abao.shop.secutix.com", "Opera", lang="es"),
    "staatsoper-hannover": fetch_hannover,
    "bayreuther-festspiele": fetch_bayreuth,
    "sng-ljubljana": fetch_ljubljana,
    "opera-kyiv": fetch_kyiv,
    "oper-leipzig": fetch_leipzig,
    "snd-bratislava": fetch_snd,
    "teatr-wielki": fetch_wielki,
    "oper-graz": fetch_graz,
}

# Hus med engelska titlar (ersätter de enkla hämtarna ovan och i europe_custom2)
CUSTOM3.update(_with_en_all())
