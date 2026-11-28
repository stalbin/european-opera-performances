package se.operaappen.app.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import se.operaappen.app.data.FilterPrefs
import se.operaappen.app.data.toLatin
import se.operaappen.app.data.Performance
import se.operaappen.app.data.Repository
import se.operaappen.app.data.Schedule
import java.time.LocalDate

enum class LoadError { NO_DATA, OFFLINE }

data class UiState(
    val schedule: Schedule? = null,
    val loading: Boolean = true,
    val refreshing: Boolean = false,
    val error: LoadError? = null,
    val selectedHouses: Set<String> = emptySet(),   // tom = alla
    val selectedGenres: Set<String> = emptySet(),   // tom = alla
    val query: String = "",
    val city: String = "",                          // ort, tom = alla orter
    val fromDate: LocalDate? = null,                // null = från idag
) {
    val startDate: LocalDate
        get() {
            val today = LocalDate.now()
            val d = fromDate ?: return today
            return if (d.isAfter(today)) d else today
        }

    /** Orter som finns i datan, för förslag under ortsrutan. */
    val knownCities: List<String>
        get() {
            val s = schedule ?: return emptyList()
            val fromPerfs = s.performances.map { it.city }
            return (fromPerfs + s.houses.map { it.city }).filter { it.isNotBlank() }.distinct().sorted()
        }

    /** Föreställningar från idag och framåt som matchar filtren, i tidsordning. */
    val visible: List<Performance>
        get() {
            val s = schedule ?: return emptyList()
            val start = startDate
            val q = query.trim().lowercase()
            val c = city.trim()
            return s.performances.filter { p ->
                !p.date.isBefore(start) &&
                    (c.isEmpty() || matchesCity(p, s.houseById[p.houseId]?.city.orEmpty(), c)) &&
                    (selectedHouses.isEmpty() || p.houseId in selectedHouses) &&
                    (selectedGenres.isEmpty() || p.genre in selectedGenres) &&
                    (q.isEmpty() || p.title.lowercase().contains(q) || p.titles.values.any { it.lowercase().contains(q) } ||
                        toLatin(p.title).lowercase().contains(q) || toLatin(p.title, "en").lowercase().contains(q) ||
                        (s.houseById[p.houseId]?.let { h ->
                            h.name.lowercase().contains(q) || h.names.values.any { it.lowercase().contains(q) } ||
                                toLatin(h.name).lowercase().contains(q)
                        } == true) ||
                        p.venue.lowercase().contains(q) || p.city.lowercase().contains(q))
            }
        }

    val filterCount: Int get() = selectedHouses.size + selectedGenres.size

    private fun matchesCity(p: Performance, houseCity: String, c: String): Boolean {
        val wanted = cityNames(c)
        fun hit(text: String) = text.foldAccents().let { t -> wanted.any { t.contains(it) } }
        if (hit(p.city) || hit(p.venue) || p.venues.values.any { hit(it) }) return true
        // Saknar föreställningen egen ort gäller husets ort – utom för turnéer
        val onTour = "turne" in p.venue.foldAccents()
        return p.city.isBlank() && !onTour && hit(houseCity)
    }
}

/** Orter med flera namn, så att "Vienna" hittar Wien och "Москва" hittar Moskva. Skrivs utan accenter. */
private val CITY_ALIASES = listOf(
    "helsingfors helsinki", "tammerfors tampere", "nyslott savonlinna", "uleaborg oulu", "vasa vaasa", "abo turku",
    "kobenhavn kopenhamn copenhagen kaupmannahofn kopenhagen copenhague copenaghen kodan kopenhaga копенгаген",
    "goteborg gothenburg", "torshavn thorshavn", "trondheim trondhjem", "reykjavik рейкьявик",
    "wien vienna vienne viena wenen viden wieden becs вена viyana",
    "munchen munich monaco múnich mnichov monachium munih мюнхен",
    "koln cologne colonia keulen kolin kolonia кельн",
    "nurnberg nuremberg norimberga nuremberg norymberga нюрнберг",
    "frankfurt francfort francoforte francfort", "dusseldorf düsseldorf дюссельдорф",
    "zurich zurigo zúrich цюрих", "geneve geneva genf ginevra ginebra genewa женева", "basel bale basilea",
    "praha prague prag praga praag praga прага", "brno brunn",
    "warszawa warsaw warschau varsovie varsavia varsovia varsava varso варшава varsova",
    "krakow cracow krakau cracovie cracovia краков", "wroclaw breslau вроцлав", "gdansk danzig гданьск",
    "bratislava pressburg pozsony братислава", "budapest будапешт budapeszt budapešť",
    "moskva moscow moskau moscou mosca moscu moskou moskwa moszkva москва moskova",
    "sankt-peterburg saint petersburg st petersburg sankt petersburg saint-petersbourg san pietroburgo " +
        "san petersburgo petersburg petrohrad petersburg санкт-петербург петербург",
    "kazan казань", "jekaterinburg yekaterinburg ekaterinburg екатеринбург", "novosibirsk новосибирск",
    "kyiv kiev kijow kyjev київ киев kiew", "lviv lwow lvov lemberg львів львов", "odesa odessa одеса одесса",
    "minsk мінск минск", "chisinau kishinev кишинев",
    "bucuresti bucharest bukarest bucarest bukareszt бухарест", "cluj-napoca cluj klausenburg kolozsvar",
    "sofia sofija софия sofie", "beograd belgrade belgrad belgrado belehrad белград", "zagreb загреб",
    "ljubljana laibach любляна", "athina athens athen athenes atene atenas aten афины atina",
    "istanbul стамбул", "ankara анкара",
    "milano milan mailand milan милан mediolan", "venezia venice venedig venise venecia benatky wenecja венеция",
    "roma rome rom rim rzym рим", "napoli naples neapel napoles neapol неаполь",
    "torino turin turyn турин", "firenze florence florenz florencia florencja флоренция",
    "genova genoa genua genes генуя", "palermo палермо", "verona верона",
    "madrid мадрид", "barcelona барселона", "valencia valència валенсия", "sevilla seville sevilha севилья",
    "lisboa lisbon lissabon lisbonne lizbona лиссабон", "london londres londra londyn лондон londen",
    "bruxelles brussel brussels brussel bruselas bruksela bruxelas брюссель", "antwerpen antwerp anvers amberes",
    "liege luik luttich льеж", "luxembourg luxemburg люксембург", "amsterdam амстердам",
    "tallinn reval таллин", "riga rīga рига", "vilnius wilno vilna вильнюс",
    "paris париж parijs paryz", "lyon lyons лион", "strasbourg strassburg страсбург",
).map { it.split(" ").map { w -> w.foldAccents() } }

private fun cityNames(typed: String): List<String> {
    val t = typed.foldAccents()
    if (t.length < 3) return listOf(t)
    val group = CITY_ALIASES.firstOrNull { g -> g.any { it.startsWith(t) || t.startsWith(it) } }.orEmpty()
    return (group + cityVariants(typed) + t).distinct()
}

/** Gemener utan accenter, så att "goteborg" hittar Göteborg och "kobenhavn" København. */
internal fun String.foldAccents(): String =
    java.text.Normalizer.normalize(
        lowercase().replace("ø", "o").replace("æ", "ae").replace("ł", "l").replace("ı", "i")
            .replace("đ", "d").replace("ß", "ss").replace("ё", "е"),
        java.text.Normalizer.Form.NFD,
    ).replace(Regex("\\p{Mn}+"), "")

class OperaViewModel(app: Application) : AndroidViewModel(app) {
    private val repo = Repository(app)
    private val prefs = FilterPrefs(app)

    private val _state = MutableStateFlow(
        UiState(selectedHouses = prefs.houses, selectedGenres = prefs.genres, city = prefs.city)
    )
    val state: StateFlow<UiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            val cached = repo.cached()
            _state.update { it.copy(schedule = cached, loading = cached == null) }
            refresh(showSpinner = false)
        }
    }

    fun refresh(showSpinner: Boolean = true) {
        viewModelScope.launch {
            if (showSpinner) _state.update { it.copy(refreshing = true) }
            try {
                val fresh = repo.refresh()
                _state.update { it.copy(schedule = fresh, error = null) }
            } catch (e: Exception) {
                _state.update {
                    it.copy(error = if (it.schedule == null) LoadError.NO_DATA else LoadError.OFFLINE)
                }
            } finally {
                _state.update { it.copy(loading = false, refreshing = false) }
            }
        }
    }

    fun toggleHouse(id: String) {
        _state.update {
            val s = it.selectedHouses.toggle(id)
            prefs.houses = s
            it.copy(selectedHouses = s)
        }
    }

    /** Välj eller avmarkera alla hus i ett land på en gång. */
    fun setHouses(ids: Collection<String>, on: Boolean) {
        _state.update {
            val s = if (on) it.selectedHouses + ids else it.selectedHouses - ids.toSet()
            prefs.houses = s
            it.copy(selectedHouses = s)
        }
    }

    fun toggleGenre(g: String) {
        _state.update {
            val s = it.selectedGenres.toggle(g)
            prefs.genres = s
            it.copy(selectedGenres = s)
        }
    }

    fun clearFilters() {
        prefs.houses = emptySet(); prefs.genres = emptySet(); prefs.city = ""
        _state.update { it.copy(selectedHouses = emptySet(), selectedGenres = emptySet(), city = "", fromDate = null, query = "") }
    }

    fun setQuery(q: String) = _state.update { it.copy(query = q) }

    fun setCity(c: String) {
        prefs.city = c
        _state.update { it.copy(city = c) }
    }

    /** null eller dagens datum = från idag. */
    fun setFromDate(d: LocalDate?) =
        _state.update { it.copy(fromDate = d?.takeIf { day -> day.isAfter(LocalDate.now()) }) }

    fun dismissError() = _state.update { it.copy(error = null) }

    private fun Set<String>.toggle(v: String) = if (v in this) this - v else this + v
}
