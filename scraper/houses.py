"""Operahusen som appen hämtar från. Ordningen här är ordningen i appens filter."""

HOUSES = [
    # Sverige
    {"id": "kungliga-operan", "name": "Kungliga Operan", "city": "Stockholm", "country": "SE", "web": "https://www.operan.se", "season": "året runt"},
    {"id": "goteborgsoperan", "name": "GöteborgsOperan", "city": "Göteborg", "country": "SE", "web": "https://www.opera.se", "season": "året runt"},
    {"id": "malmo-opera", "name": "Malmö Opera", "city": "Malmö", "country": "SE", "web": "https://www.malmoopera.se", "season": "året runt"},
    {"id": "norrlandsoperan", "name": "Norrlandsoperan", "city": "Umeå", "country": "SE", "web": "https://norrlandsoperan.se", "season": "året runt"},
    {"id": "folkoperan", "name": "Folkoperan", "city": "Stockholm", "country": "SE", "web": "https://folkoperan.se", "season": "året runt"},
    {"id": "wermland-opera", "name": "Wermland Opera", "city": "Karlstad", "country": "SE", "web": "https://www.wermlandopera.com", "season": "året runt"},
    {"id": "den-andra-operan", "name": "Den Andra Operan", "city": "Stockholm", "country": "SE", "web": "https://denandraoperan.se", "season": "projekt"},
    # Danmark
    {"id": "kgl-teater", "name": "Det Kongelige Teater", "city": "København", "country": "DK", "web": "https://www.kglteater.dk", "season": "året runt"},
    {"id": "jyske-opera", "name": "Den Jyske Opera", "city": "Aarhus", "country": "DK", "web": "https://www.jyske-opera.dk", "season": "året runt"},
    # Norge
    {"id": "den-norske-opera", "name": "Den Norske Opera & Ballett", "city": "Oslo", "country": "NO", "web": "https://www.operaen.no", "season": "året runt"},
    {"id": "bergen-nasjonale-opera", "name": "Bergen Nasjonale Opera", "city": "Bergen", "country": "NO", "web": "https://www.bno.no", "season": "året runt"},
    {"id": "opera-nordfjord", "name": "Opera Nordfjord", "city": "Nordfjordeid", "country": "NO", "web": "https://operahuset.no", "season": "distrikt"},
    {"id": "tso", "name": "Trondheim Symfoniorkester & Opera", "city": "Trondheim", "country": "NO", "web": "https://www.tso.no", "season": "året runt"},
]

HOUSES += [
    # Finland
    {"id": "suomen-kansallisooppera", "name": "Suomen Kansallisooppera ja -baletti", "city": "Helsinki", "country": "FI", "web": "https://oopperabaletti.fi", "season": "året runt"},
    {"id": "tampereen-ooppera", "name": "Tampereen Ooppera", "city": "Tampere", "country": "FI", "web": "https://www.tampere-talo.fi/tampereenooppera/", "season": "distrikt"},
    {"id": "oulun-ooppera", "name": "Oulu Sinfonia – opera", "city": "Oulu", "country": "FI", "web": "https://oulusinfonia.fi", "season": "distrikt"},
    {"id": "savonlinna", "name": "Savonlinna Opera Festival", "city": "Savonlinna", "country": "FI", "web": "https://operafestival.fi", "season": "sommar"},
    # Färöarna
    {"id": "opera-fo", "name": "opera.fo", "city": "Tórshavn", "country": "FO", "web": "https://www.opera.fo", "season": "projekt"},
    {"id": "tjodpallur-opera", "name": "Tjóðpallur Føroya (opera)", "city": "Tórshavn", "country": "FO", "web": "https://www.tjodpallur.fo", "season": "projekt"},
]

from houses_europe import EUROPE, TZ_BY_COUNTRY  # noqa: E402

for _h in HOUSES:
    _h.setdefault("tz", TZ_BY_COUNTRY[_h["country"]])

# Konfiguration för den generella hämtaren (följer inte med till appen)
GENERIC_CFG = {h["id"]: h["cfg"] for h in EUROPE}
HOUSES = HOUSES + [{k: v for k, v in h.items() if k != "cfg"} for h in EUROPE]

HOUSE_BY_ID = {h["id"]: h for h in HOUSES}

# Nordiska sommaroperor är borttagna i den europeiska appen (den gäller de större operahusen),
# utom Operafestivalen i Nyslott (Savonlinna).
# REASSIGN ligger kvar så att Kongelig Sommeropera och Opera ved fjorden sorteras bort från
# Det Kongelige Teaters och Bergen Nasjonale Operas listor (deras mål-hus finns inte i HOUSES).
# Föreställningar som ett annat hus publicerar men som visas som eget hus i appen:
# (hus som hämtar, mönster i titeln, hus som visas)
REASSIGN = [
    ("kgl-teater", r"sommeropera", "kongelig-sommeropera"),
    ("bergen-nasjonale-opera", r"opera ved fjorden", "opera-ved-fjorden"),
]

COUNTRIES = sorted({h["country"] for h in HOUSES})
