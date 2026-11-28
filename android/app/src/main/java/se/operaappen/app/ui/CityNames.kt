package se.operaappen.app.ui

/**
 * Ortnamn på appens språk. Datafilen använder ortens eget namn (Wien, Göteborg, Savonlinna);
 * här finns namnen på de språk där de skiljer sig. "no" gäller både bokmål och nynorska.
 * Alla namnformer används också i ortssökningen, så att "Vienna", "Wien" och "Вена" hittar samma stad.
 */
private val RAW = listOf(
    // Norden
    "Göteborg|en=Gothenburg|es=Gotemburgo|pt=Gotemburgo|ru=Гётеборг",
    "Stockholm|fi=Tukholma|is=Stokkhólmur|ru=Стокгольм",
    "Malmö|ru=Мальмё", "Umeå|ru=Умео", "Karlstad|ru=Карлстад",
    "København|en=Copenhagen|sv=Köpenhamn|fi=Kööpenhamina|is=Kaupmannahöfn|de=Kopenhagen|fr=Copenhague|it=Copenaghen|" +
        "es=Copenhague|pt=Copenhaga|nl=Kopenhagen|pl=Kopenhaga|cs=Kodaň|hu=Koppenhága|ru=Копенгаген|tr=Kopenhag",
    "Aarhus|ru=Орхус",
    "Oslo|ru=Осло", "Bergen|ru=Берген", "Trondheim|ru=Тронхейм",
    "Helsinki|sv=Helsingfors|ru=Хельсинки", "Tampere|sv=Tammerfors|ru=Тампере", "Oulu|sv=Uleåborg|ru=Оулу",
    "Savonlinna|sv=Nyslott|ru=Савонлинна",
    "Tórshavn|sv=Torshamn|ru=Торсхавн", "Reykjavík|ru=Рейкьявик",
    // Tyskspråkiga länder
    "Wien|en=Vienna|is=Vín|fr=Vienne|it=Vienna|es=Viena|pt=Viena|nl=Wenen|pl=Wiedeń|cs=Vídeň|hu=Bécs|ru=Вена|tr=Viyana",
    "Graz|ru=Грац", "Linz|ru=Линц", "Bregenz|ru=Брегенц",
    "Salzburg|it=Salisburgo|es=Salzburgo|pt=Salzburgo|cs=Salcburk|ru=Зальцбург",
    "Berlin|ru=Берлин|is=Berlín",
    "München|en=Munich|fr=Munich|it=Monaco di Baviera|es=Múnich|pt=Munique|pl=Monachium|cs=Mnichov|ru=Мюнхен|tr=Münih",
    "Dresden|fr=Dresde|it=Dresda|es=Dresde|pt=Dresda|pl=Drezno|cs=Drážďany|hu=Drezda|ru=Дрезден",
    "Frankfurt am Main|en=Frankfurt|fr=Francfort|it=Francoforte|es=Fráncfort|pl=Frankfurt nad Menem|" +
        "cs=Frankfurt nad Mohanem|ru=Франкфурт-на-Майне",
    "Hamburg|fr=Hambourg|it=Amburgo|es=Hamburgo|pt=Hamburgo|ru=Гамбург",
    "Köln|en=Cologne|fr=Cologne|it=Colonia|es=Colonia|pt=Colónia|nl=Keulen|pl=Kolonia|cs=Kolín nad Rýnem|ru=Кёльн",
    "Leipzig|it=Lipsia|pl=Lipsk|cs=Lipsko|ru=Лейпциг",
    "Stuttgart|ru=Штутгарт", "Düsseldorf|ru=Дюссельдорф", "Mannheim|ru=Мангейм", "Essen|ru=Эссен",
    "Hannover|en=Hanover|fr=Hanovre|pt=Hanôver|pl=Hanower|ru=Ганновер",
    "Nürnberg|en=Nuremberg|fr=Nuremberg|it=Norimberga|es=Núremberg|pt=Nuremberga|nl=Neurenberg|pl=Norymberga|" +
        "cs=Norimberk|ru=Нюрнберг",
    "Bayreuth|ru=Байройт",
    "Zürich|en=Zurich|fr=Zurich|it=Zurigo|es=Zúrich|pt=Zurique|pl=Zurych|cs=Curych|ru=Цюрих|tr=Zürih",
    "Genève|en=Geneva|fi=Geneve|is=Genf|de=Genf|it=Ginevra|es=Ginebra|pt=Genebra|pl=Genewa|cs=Ženeva|hu=Genf|" +
        "ru=Женева|tr=Cenevre",
    "Basel|fr=Bâle|it=Basilea|es=Basilea|pt=Basileia|nl=Bazel|pl=Bazylea|cs=Basilej|hu=Bázel|ru=Базель",
    // Frankrike, Benelux, Brittiska öarna
    "Paris|is=París|nl=Parijs|pl=Paryż|cs=Paříž|hu=Párizs|ru=Париж",
    "Lyon|it=Lione|ru=Лион", "Bordeaux|ru=Бордо", "Toulouse|ru=Тулуза", "Lille|ru=Лилль",
    "Strasbourg|de=Straßburg|it=Strasburgo|es=Estrasburgo|pt=Estrasburgo|pl=Strasburg|cs=Štrasburk|ru=Страсбург",
    "Marseille|it=Marsiglia|es=Marsella|pt=Marselha|pl=Marsylia|ru=Марсель",
    "Nice|it=Nizza|ru=Ницца", "Aix-en-Provence|ru=Экс-ан-Прованс",
    "Amsterdam|ru=Амстердам",
    "Bruxelles|en=Brussels|sv=Bryssel|fi=Bryssel|no=Brussel|is=Brussel|de=Brüssel|es=Bruselas|pt=Bruxelas|nl=Brussel|" +
        "pl=Bruksela|cs=Brusel|hu=Brüsszel|ru=Брюссель|tr=Brüksel",
    "Antwerpen|en=Antwerp|fr=Anvers|it=Anversa|es=Amberes|pt=Antuérpia|pl=Antwerpia|ru=Антверпен",
    "Liège|nl=Luik|de=Lüttich|ru=Льеж",
    "Luxembourg|sv=Luxemburg|fi=Luxemburg|de=Luxemburg|nl=Luxemburg|it=Lussemburgo|es=Luxemburgo|pt=Luxemburgo|" +
        "pl=Luksemburg|cs=Lucemburk|ru=Люксембург|tr=Lüksemburg",
    "London|fi=Lontoo|is=Lundúnir|fr=Londres|it=Londra|es=Londres|pt=Londres|nl=Londen|pl=Londyn|cs=Londýn|" +
        "ru=Лондон|tr=Londra",
    "Glasgow|ru=Глазго", "Cardiff|ru=Кардифф", "Leeds|ru=Лидс", "Dublin|ru=Дублин",
    // Italien, Iberiska halvön
    "Milano|en=Milan|is=Mílanó|de=Mailand|fr=Milan|es=Milán|pt=Milão|nl=Milaan|pl=Mediolan|cs=Milán|hu=Milánó|ru=Милан",
    "Venezia|en=Venice|sv=Venedig|da=Venedig|fi=Venetsia|is=Feneyjar|de=Venedig|fr=Venise|es=Venecia|pt=Veneza|" +
        "nl=Venetië|pl=Wenecja|cs=Benátky|hu=Velence|ru=Венеция|tr=Venedik",
    "Roma|en=Rome|sv=Rom|da=Rom|fi=Rooma|is=Róm|de=Rom|fr=Rome|nl=Rome|pl=Rzym|cs=Řím|hu=Róma|ru=Рим",
    "Napoli|en=Naples|sv=Neapel|is=Napólí|de=Neapel|fr=Naples|es=Nápoles|pt=Nápoles|nl=Napels|pl=Neapol|cs=Neapol|" +
        "hu=Nápoly|ru=Неаполь",
    "Torino|en=Turin|sv=Turin|de=Turin|fr=Turin|es=Turín|pt=Turim|nl=Turijn|pl=Turyn|cs=Turín|ru=Турин",
    "Palermo|ru=Палермо",
    "Firenze|en=Florence|sv=Florens|is=Flórens|de=Florenz|fr=Florence|es=Florencia|pt=Florença|nl=Florence|" +
        "pl=Florencja|cs=Florencie|ru=Флоренция|tr=Floransa",
    "Bologna|fr=Bologne|es=Bolonia|pt=Bolonha|pl=Bolonia|ru=Болонья",
    "Genova|en=Genoa|sv=Genua|de=Genua|fr=Gênes|es=Génova|pt=Génova|nl=Genua|pl=Genua|cs=Janov|ru=Генуя|tr=Cenova",
    "Verona|ru=Верона", "Pesaro|ru=Пезаро",
    "Madrid|ru=Мадрид", "Barcelona|fr=Barcelone|it=Barcellona|ru=Барселона",
    "València|en=Valencia|sv=Valencia|da=Valencia|no=Valencia|fi=Valencia|de=Valencia|fr=Valence|it=Valencia|" +
        "es=Valencia|pt=Valência|nl=Valencia|pl=Walencja|cs=Valencie|hu=Valencia|ru=Валенсия|tr=Valensiya|is=Valencia",
    "Bilbao|ru=Бильбао",
    "Sevilla|en=Seville|fr=Séville|it=Siviglia|pt=Sevilha|pl=Sewilla|ru=Севилья",
    "Lisboa|en=Lisbon|sv=Lissabon|da=Lissabon|fi=Lissabon|is=Lissabon|de=Lissabon|fr=Lisbonne|it=Lisbona|" +
        "nl=Lissabon|pl=Lizbona|cs=Lisabon|hu=Lisszabon|ru=Лиссабон|tr=Lizbon",
    // Central- och Östeuropa
    "Warszawa|en=Warsaw|fi=Varsova|is=Varsjá|de=Warschau|fr=Varsovie|it=Varsavia|es=Varsovia|pt=Varsóvia|" +
        "nl=Warschau|cs=Varšava|hu=Varsó|ru=Варшава|tr=Varşova",
    "Kraków|de=Krakau|fr=Cracovie|it=Cracovia|es=Cracovia|pt=Cracóvia|nl=Krakau|cs=Krakov|hu=Krakkó|ru=Краков|tr=Krakov",
    "Wrocław|de=Breslau|cs=Vratislav|ru=Вроцлав", "Gdańsk|de=Danzig|ru=Гданьск",
    "Praha|en=Prague|sv=Prag|da=Prag|is=Prag|de=Prag|fr=Prague|it=Praga|es=Praga|pt=Praga|nl=Praag|pl=Praga|" +
        "hu=Prága|ru=Прага|tr=Prag",
    "Brno|ru=Брно", "Bratislava|hu=Pozsony|ru=Братислава",
    "Budapest|is=Búdapest|pl=Budapeszt|cs=Budapešť|ru=Будапешт|tr=Budapeşte",
    "Ljubljana|it=Lubiana|ru=Любляна", "Zagreb|it=Zagabria|ru=Загреб",
    "Beograd|en=Belgrade|sv=Belgrad|fi=Belgrad|de=Belgrad|fr=Belgrade|it=Belgrado|es=Belgrado|pt=Belgrado|" +
        "nl=Belgrado|pl=Belgrad|cs=Bělehrad|hu=Belgrád|ru=Белград|tr=Belgrad",
    "București|en=Bucharest|sv=Bukarest|da=Bukarest|no=Bucuresti|fi=Bukarest|de=Bukarest|fr=Bucarest|it=Bucarest|" +
        "es=Bucarest|pt=Bucareste|nl=Boekarest|pl=Bukareszt|cs=Bukurešť|hu=Bukarest|ru=Бухарест|tr=Bükreş",
    "Cluj-Napoca|hu=Kolozsvár|ru=Клуж-Напока",
    "Sofia|cs=Sofie|ru=София|tr=Sofya",
    "Athína|en=Athens|sv=Aten|da=Athen|no=Athen|fi=Ateena|is=Aþena|de=Athen|fr=Athènes|it=Atene|es=Atenas|" +
        "pt=Atenas|nl=Athene|pl=Ateny|cs=Atény|hu=Athén|ru=Афины|tr=Atina",
    "Tallinn|ru=Таллин",
    "Rīga|en=Riga|sv=Riga|da=Riga|no=Riga|fi=Riika|is=Ríga|de=Riga|fr=Riga|it=Riga|es=Riga|pt=Riga|nl=Riga|" +
        "pl=Ryga|cs=Riga|hu=Riga|ru=Рига|tr=Riga",
    "Vilnius|pl=Wilno|ru=Вильнюс",
    "Kyiv|fi=Kiova|de=Kyjiw|it=Kiev|es=Kiev|pt=Kiev|pl=Kijów|cs=Kyjev|hu=Kijev|ru=Киев|tr=Kiev",
    "Lviv|de=Lwiw|pl=Lwów|cs=Lvov|ru=Львов",
    "Odesa|sv=Odessa|da=Odessa|no=Odessa|fi=Odessa|de=Odessa|fr=Odessa|it=Odessa|pt=Odessa|nl=Odessa|pl=Odessa|" +
        "cs=Oděsa|hu=Odessza|ru=Одесса|tr=Odessa",
    "Minsk|pl=Mińsk|ru=Минск",
    "Chișinău|ru=Кишинёв",
    // Ryska federationen och Turkiet
    "Moskva|en=Moscow|fi=Moskova|de=Moskau|fr=Moscou|it=Mosca|es=Moscú|pt=Moscovo|nl=Moskou|pl=Moskwa|" +
        "hu=Moszkva|ru=Москва|tr=Moskova",
    "Sankt-Peterburg|en=Saint Petersburg|sv=Sankt Petersburg|da=Sankt Petersborg|no=St. Petersburg|fi=Pietari|" +
        "is=Sankti Pétursborg|de=Sankt Petersburg|fr=Saint-Pétersbourg|it=San Pietroburgo|es=San Petersburgo|" +
        "pt=São Petersburgo|nl=Sint-Petersburg|pl=Petersburg|cs=Petrohrad|hu=Szentpétervár|ru=Санкт-Петербург",
    "Kazan|ru=Казань",
    "Jekaterinburg|en=Yekaterinburg|fr=Iekaterinbourg|it=Ekaterinburg|es=Ekaterimburgo|pt=Ecaterimburgo|" +
        "pl=Jekaterynburg|ru=Екатеринбург|tr=Yekaterinburg",
    "Novosibirsk|pl=Nowosybirsk|ru=Новосибирск",
    "İstanbul|en=Istanbul|sv=Istanbul|da=Istanbul|no=Istanbul|fi=Istanbul|is=Istanbúl|de=Istanbul|fr=Istanbul|" +
        "it=Istanbul|es=Estambul|pt=Istambul|nl=Istanboel|pl=Stambuł|cs=Istanbul|hu=Isztambul|ru=Стамбул",
    "Ankara|ru=Анкара",
)

private class City(val canonical: String, val names: Map<String, String>) {
    val variants: Set<String> = (names.values + canonical).map { it.foldAccents() }.toSet()
}

private val CITIES: List<City> by lazy {
    RAW.map { line ->
        val parts = line.split("|")
        City(parts[0], parts.drop(1).associate { p -> p.substringBefore("=") to p.substringAfter("=") })
    }
}

private val BY_VARIANT: Map<String, City> by lazy {
    buildMap { CITIES.forEach { c -> c.variants.forEach { v -> putIfAbsent(v, c) } } }
}

private fun langKey(lang: String) = when (lang) {
    "nb", "nn", "no" -> "no"
    else -> lang
}

/** Ortens namn på appens språk, t.ex. "Göteborg" → "Gothenburg" på engelska. Okända orter visas som de är. */
fun cityLabel(raw: String, lang: String): String {
    if (raw.isBlank()) return raw
    val c = BY_VARIANT[raw.foldAccents()] ?: return raw
    return c.names[langKey(lang)] ?: c.canonical
}

/** Alla namnformer för orten (gemener utan accenter), för sökningen. Tom lista om orten är okänd. */
fun cityVariants(name: String): Set<String> {
    val t = name.foldAccents()
    BY_VARIANT[t]?.let { return it.variants }
    if (t.length < 3) return emptySet()
    return CITIES.firstOrNull { c -> c.variants.any { it.startsWith(t) } }?.variants ?: emptySet()
}
