# European Opera Performances

Föreställningar på operahus och operafestivaler i hela Europa – inklusive Turkiet och Ryska federationen – samlade i en app för Android och iPhone, från idag och framåt.
Appen gäller de större operahusen och festivalerna – inte alla scener i Europa – och säger det i appen. Nordiska sommaroperor ingår inte, utom Operafestivalen i Nyslott (Savonlinna).
Bygger på Nordic Opera Performances: de nordiska husen har egna hämtare, övriga Europa hämtas med en generell hämtare.
(Under ikonen på hemskärmen står det kortare "European Opera"; ändra i `android/app/src/main/res/values/launcher.xml`.)
Samma upplägg som konsertappen: GitHub hämtar spelschemat en gång per dygn och appen läser filen.

```
operahusens webbplatser ──(varje natt, GitHub Actions)──▶ data/forestallningar.json ──▶ appen
```

## Övriga Europa – generell hämtare

Drygt hundra hus i övriga Europa listas i `scraper/houses_europe.py` och hämtas med `scraper/sources/generic.py`, som läser
föreställningar i standardformatet schema.org (JSON-LD eller microdata) eller kort med `<time datetime=…>`. Hittas inget på
kalendersidan letar hämtaren själv efter kalenderlänkar på startsidan och sedan JSON-LD på föreställningssidorna.

Hus som inte publicerar sina föreställningar på något av de sätten ger 0 föreställningar; de får egna hämtare i omgångar
(`scraper/sources/europe_custom.py` för omgång 1, `europe_custom2.py` för omgång 2: Staatsoper Unter den Linden, Volksoper,
Magyar Állami Operaház, Teatro Massimo, Teatro Regio Torino, ENO, Salzburger Festspiele, Glyndebourne, Михайловский, НОВАТ, театр им. Джалиля (Kazan);
Theater an der Wien hämtas med den generella hämtaren via föreställningssidorna).

Omgång 3 (`europe_custom3.py`): Oper Leipzig, Teatr Wielki, Oper Graz, Staatsoper Hannover, Εθνική Λυρική Σκηνή, Theater Basel, Riga, Vilnius, Wrocław, Gdańsk, Ljubljana, Genève, Sofia, Zagreb, Valencia, Sevilla, Bukarest, Bayreuth, Belgrad, Bratislava, Bilbao, Kyiv, Helikon, MAMT, Novaja Opera, Irish National Opera, Scottish Opera, WNO, Bordeaux, Théâtre des Champs-Élysées, Marseille, Lille, Bologna, Carlo Felice, Linz, Nürnberg, Estonia (Koobin), Kraków, Budapesti Operettszínház, Liège, Odessa (operahouse.od.ua), Chișinău (tnob.md). Hus som säljer via Secutix eller Koobin hämtas med gemensamma hämtare (`fetch_secutix`, `fetch_koobin`).

Några hus stänger ute automatiska hämtningar med bot-skydd eller captcha (Bayerische Staatsoper, Teatro di San Carlo,
Мариинский театр). Skyddet kringgås inte, så de visar 0 föreställningar tills det finns en öppen källa.
Ett nytt hus läggs till med en rad i `houses_europe.py`. Strängarna i appen (18 språk) genereras med `python3 gen_strings.py android/app/src/main/res`.

Orterna visas på telefonens språk där det finns etablerade namn (Göteborg/Gothenburg, Nyslott/Savonlinna, Wien/Vienna …);
tabellen finns i `android/app/src/main/java/se/operaappen/app/ui/CityNames.kt`.

Ikonen är en egen förenklad teckning av Salle Le Peletier (Parisoperan 1821–1873), ritad i `gen_icon/draw.py`.

## Nordiska operahus

| Operahus | Hur datan hämtas |
|---|---|
| Kungliga Operan | Operans eget JSON-API (webapi.operan.se) |
| GöteborgsOperan | Kalendersidan (data inbäddad i sidan) |
| Malmö Opera | Kalendervyn på startsidan, sida för sida |
| Norrlandsoperan | WordPress-API (en post per föreställning) |
| Folkoperan | Sidan "Köp biljetter" |
| Wermland Opera | Kalendariet |
| Läckö Slottsopera | Biljettsystemet Nortic (länkar från lackoslott.se) |
| Vadstena-Akademien | Nortic (länkar från vadstena-akademien.org) |
| Opera på Skäret | Nortic (arrangörens evenemangslista) |
| Den Andra Operan | Billetto/Nortic-länkar från denandraoperan.se och Billetto-arrangörssidan |
| Den Jyske Opera, Aarhus + turné | Operans kalender-JSON |
| Det Kongelige Teater, København | Teatrets kalender-API (opera, balett, konsert, musikal, dans – inte skådespel och rundvisningar) |
| Opera Hedeland | Datumen i texten på startsidan ("Falstaff den 7., 13. og 14. august 2027") |
| Copenhagen Opera Festival | Titel + datumrad på startsidan och programsidan för året |
| Kongelig Sommeropera | Kommer via Det Kongelige Teaters kalender (titlar med "sommeropera") |
| Den Norske Opera & Ballett, Oslo | Operans kalender-API, månad för månad (inte omvisningar) |
| Bergen Nasjonale Opera | Programsidan + varje produktionssida (datumtabell eller löptext) |
| Oscarsborgoperaen, Drøbak | Inläggen på webbplatsen (t.ex. "Turandot 2027" med alla datum) + festivalprogrammet |
| Opera ved fjorden, Os | Kommer via Bergen Nasjonale Operas program |
| Opera Trøndelag (Steinvikholm) | Listan på startsidan (titel, datum 22/04, biljettlänk) |
| Opera Nordfjord | Operahuset Nordfjords program – bara det som Opera Nordfjord själva sätter upp |
| Ringsakeroperaen | "Kommende arrangementer" på startsidan |
| Finlands nationalopera och -balett, Helsingfors | Operans eget kalender-API (titlar på svenska) |
| Savonlinna Opera Festival, Nyslott | Varje produktionssida ("Perjantai 9.7.2027 klo 19:00") |
| Tampereen Ooppera | Tampere-talos sida för operan + varje evenemangssida |
| Opera i Uleåborg | Oulu Sinfonias konsertsidor som handlar om opera |
| Ilmajoki Music Festival | Produktionssidorna ("Pe 11.6. klo 18") |
| Helsinki Contemporary Opera Festival | Programsidorna på oopperakesa.fi |
| opera.fo, Tórshavn | Sidorna på opera.fo |
| Tjóðpallur Føroya | Föreställningssidor som nämner opera |
| Trondheim Symfoniorkester & Opera | Programmets JSON + konsertsidan för klockslag (både konserter och opera) |

De minsta operorna skriver bara datumen i löptext. Den gemensamma tolken (`scraper/datetext.py`)
klarar svenska, danska och norska skrivsätt, men saknas klockslag i texten visas föreställningen utan tid
(Opera Hedeland visas med 20:00, som är deras vanliga starttid).

Samproduktioner som listas av två hus (t.ex. Nattfolket, Bergen + Oslo) visas bara en gång,
under det hus som står först i listan. Dubbletter känns igen på biljettlänken.

Sommaroperorna och Den Andra Operan (fritt kompani som spelar i projekt) visar 0 föreställningar tills biljettsläppet: datumen dyker upp i appen automatiskt
när operan lägger ut biljetterna (Läckö har aviserat biljettsläpp 1 december).

Alla genrer är med (opera, operett, balett/dans, musikal, konsert, barn & unga, övrigt) och kan filtreras i appen.

## I appen

- **Ort:** skriv en ort (t.ex. Göteborg eller København – accenter behövs inte) så visas bara föreställningar där. Förslag dyker upp medan man skriver. Orten sparas till nästa gång.
- **Från datum:** välj ett valfritt framtida datum så börjar listan där.
- **Operahus och genre:** filterknapparna under.
- **Sök:** förstoringsglaset i titelraden söker på föreställning eller operahus.

## Språk

Appen finns på engelska, svenska, danska, norska (bokmål), nynorska, finska och isländska och följer telefonens språk.
På Android 13 och senare kan man också välja språk bara för appen: *Inställningar → Appar → Operaappen → Språk*.
Andra språk får engelska.

Texterna ligger i `android/app/src/main/res/values*/strings.xml` (engelska i `values/`).
När ett operahus publicerar sitt program på flera språk sparas titel, scen och länk på alla språken
(engelska finns för Kungliga Operan, GöteborgsOperan, Norrlandsoperan, Det Kongelige Teater, Den Norske Opera,
Bergen Nasjonale Opera, Finlands nationalopera – som också har svenska – och Savonlinna), och appen väljer
efter telefonens språk – annars närmaste språk (t.ex. svenska för danska och norska läsare), sedan engelska,
sedan originalet. Ortsrutan känner igen båda namnen på tvåspråkiga orter (Helsingfors/Helsinki, Vasa/Vaasa …).
Hus som skriver med kyrilliska eller grekiska bokstäver: hämtarna sparar husens engelska titlar där husen har dem (Michajlovskij, NOVAT, Helikon, Sofia, Kyiv, Odessa, Aten), husnamnen finns på engelska (`LATIN_NAMES` i `houses_europe.py`) och Belgrad visas med serbisk latinsk skrift. Det som ändå bara finns på kyrilliska eller grekiska translittereras i appen (`data/Translit.kt`): nordisk stil på svenska, norska, danska, finska och isländska ("Sjtjelkuntjik"), engelsk stil på övriga språk ("Shchelkunchik"); på ryska, ukrainska, bulgariska, serbiska och grekiska visas originalet. Efter husets namn står orten ("Mikhailovsky Theatre, Sankt Petersburg").
Övrig data från operahusen (titlar, spelplatser, operahusens egna anteckningar) visas som operahusen skriver den;
genrer, statusar och vanliga anteckningar som "Premiär" översätts i appen.

I Play Console kan butikstexten läggas in på samma sju språk under *Butiksnärvaro → Huvudbutiksinfo → Hantera översättningar*.

## Provperiod och köp

Appen fungerar i två veckor från första gången den öppnas. Därefter låses den upp med ett **engångsköp i Google Play**
(Play Billing Library 8, `data/Billing.kt`; tidslinjen i `data/Trial.kt`, skärmarna i `ui/Paywall.kt`):

| Dag | Vad som händer |
|---|---|
| 0 | välkomstruta första gången appen öppnas: två veckors provperiod, därefter engångsköp (visas en gång) |
| 0–6 | appen fungerar som vanligt |
| 7–13 | påminnelse när appen öppnas: "Provperioden slutar om X dagar" (Köp / Senare) |
| 14–27 | provperioden är slut; påminnelse när appen öppnas: "appen slutar fungera om X dagar" |
| från 28 | bara låssidan med köpknappen och "Redan köpt? Kontrollera igen" |

Påminnelsen visas inte igen om den visats för mindre än en halvtimme sedan (byte av app, vriden skärm). Datumet för
första öppningen följer med Androids säkerhetskopiering, och klockan räknas aldrig bakåt. Köpet sitter på
Google-kontot och kontrolleras vid varje start; ett återbetalt köp låser appen igen. Köp bekräftas (acknowledge)
direkt, annars betalar Google tillbaka dem efter tre dygn.

**I Play Console:**
1. *Tjäna pengar → Produkter → Produkter i appen → Skapa produkt*: produkt-id **`unlock_app`** (måste stämma med
   `Billing.PRODUCT_ID`), namn t.ex. "European Opera Performances", engångsköp. Aktivera produkten.
2. Priset: i EU visar Google Play priset **inklusive moms** och betalar in momsen själv. För €1 plus moms anger du
   priset per land med momsen påslagen (t.ex. €1,25 i Sverige), eller ett standardpris som Play räknar om per land.
3. Köp kan bara provas med en version som laddats upp till Play (t.ex. *Testa → Intern testning*). Lägg in ditt
   Google-konto under *Inställningar → Licenstestning*, så görs testköp utan att kortet debiteras.
   Debug-APK:n från Actions kan inte göra köp; där visar köpknappen bara att köp inte är tillgängligt.

Butikstexten (`play-store/listing.py`) och integritetspolicyn (`PRIVACY.md`) beskriver villkoren.
Enhetstester för tidslinjen: `cd android && ./gradlew testDebugUnitTest`.

## iPhone-appen

Mappen `ios/` innehåller iPhone-versionen, skriven i SwiftUI (iOS 17 och senare). Koden är densamma i
konserthusappen och operaappen; det som skiljer kommer från Android-appen via `ios/gen_ios.py`:

| Från Android-appen | Blir i iPhone-appen |
|---|---|
| `res/values*/strings.xml` (18 språk) | `Localizable.strings` och `.stringsdict` (plural) per språk |
| `ui/CityNames.kt`, `CITY_ALIASES` i `ui/OperaViewModel.kt` | `cities.json` (ortnamn på appens språk, ortssökning) |
| `ui/Theme.kt` | `AppTheme.swift` (färger i ljust och mörkt läge) |
| `applicationId`, `launcher_name` | bundle-id (understreck blir bindestreck) och namnet under ikonen |
| `ios/AppIcon.png` (ritad ur `play-store/icon-512.svg`) | appikonen |

Texter som bara finns i iPhone-appen (App Store i stället för Google Play, "Återställ köp" m.m.) står i
`ios/ios_strings.py`. Allt i `ios/Generated` skapas om varje gång och ska inte ändras för hand.

**Bygga.** En iPhone-app kan bara byggas med Apples Xcode på en Mac. Därför byggs den i GitHub Actions på en Mac
(*Bygg iPhone-appen*, `.github/workflows/ios.yml`): skriptet körs, Xcode-projektet skapas med XcodeGen, appen byggs,
testerna körs i en iPhone-simulator och skärmbilder på svenska, engelska och tyska (och i mörkt läge) sparas som
artefakten **iphone-skarmbilder**. Om bygget misslyckas står felen överst på körningens sida.
Med en Mac: `cd ios && python3 gen_ios.py && xcodegen generate && open App.xcodeproj`.

**Flikar:** Föreställningar, Karta och Sparade, i båda apparna. Kartan har en markör per operahus (MapKit på iPhone,
MapLibre med kartbilder från OpenFreeMap på Android). *Nära mig* visar föreställningar inom 50 km; positionen frågas
först när man trycker och lämnar aldrig telefonen. Stjärnan sparar en föreställning i telefonen, med påminnelse som lokal
notis kvällen före (kl. 18 i husets tidszon) och/eller två timmar före. Widgeten följer med: har appen fått tillgång
till positionen (via Nära mig) visar den föreställningarna inom 50 km från där telefonen är. På iPhone frågar widgeten
platstjänsten själv (`NSWidgetWantsLocation`) och hämtar `data/widget/_houses.json` (husens land och position) och
de berörda ländernas `data/widget/<land>.json` (de 80 närmaste föreställningarna per land med husets position), som
hämtaren skriver varje natt; annars visar den ett valt land. På Android sparar appen den senaste positionen avrundad
(ca 1 km, utesluten ur säkerhetskopian) när den öppnas, och widgeten använder telefonens senast kända position eller
den; annars visar den sparade föreställningar, annars de närmaste på de valda husen.

**Husens positioner** ligger i `data/hus-koordinater.json` och läggs in i datafilen av `scraper/run.py` (lat, lon och
`approx` när bara ortens position är känd). Filen byggs med `python3 scraper/geocode_houses.py` (OpenStreetMap via
Nominatim, en fråga per sekund) när nya hus läggs till; hämtningen varje natt frågar inte Nominatim.
Texterna för de nya funktionerna på 18 språk finns i `gen_strings_features.py`
(`python3 gen_strings_features.py android/app/src/main/res`), och iPhone-appen läser samma filer.

**Provperiod och köp:** tre dygn från första öppningen, en påminnelse det sista dygnet, därefter låst tills appen köps. Det sker via
App Store (StoreKit 2, `ios/App/Shop.swift`). Första öppningen sparas också i iPhonens nyckelring, så provperioden
börjar inte om om appen installeras om. Raden överst i listan visar hur många dygn som är kvar och öppnar *Lås upp appen* (status, vad som låses, pris, köp och
"Återställ köp"), som också nås under Om appen. Köpet ska alltid gå att nå, inte bara på låssidan: Apple avslog appen enligt
5.6 när låsningen inte syntes under granskningen. Anteckningar till granskaren finns i `ios/anteckningar-till-granskningen.txt`.

**Lägga ut i App Store** (kräver Apple Developer Program, 99 USD/år):
1. Skapa appen i App Store Connect med bundle-id:t ovan.
2. Under *Köp inom appen* skapa två icke förbrukningsbara produkter: `eu_opera_unlock_app` (priset, ca 1 € plus moms) och
   `eu_opera_3_day_trial` med priset 0 och namnet "3-day Trial" (namnet måste stämma med provperiodens längd). Den senare är hur Apple vill att en tidsbegränsad
   provperiod före ett engångsköp ska se ut (App Review Guidelines 3.1.1); välkomstrutan startar den.
3. Signering och uppladdning till TestFlight läggs till i byggflödet när kontot finns.

## Kom igång

1. **Skapa ett publikt repo** på GitHub, t.ex. `operaappen`, och ladda upp innehållet i den här mappen.
   Repot måste vara publikt så att appen kan läsa datafilen utan inloggning.
2. **Kör första hämtningen:** fliken *Actions* → *Hämta föreställningar* → *Run workflow*.
   Efter någon minut finns `data/forestallningar.json` i repot. Sedan körs den automatiskt varje natt.
3. **Bygg appen:** *Actions* → *Bygg Android-appen* → *Run workflow*. Under körningen finns en
   APK att ladda ner och installera på en telefon för test. Datafilens adress sätts automatiskt
   utifrån repots namn.
4. **Google Play:** lägg upp signeringsnyckeln som hemligheter (se nedan), så bygger samma
   körning även en AAB-fil som laddas upp i Play Console som en ny app.

### Signering för Google Play

Använd en egen uppladdningsnyckel för operaappen (inte samma som konsertappen behöver användas,
men det går också bra). Skapa en med Android Studio (*Build → Generate Signed Bundle*) eller:

```
keytool -genkeypair -v -keystore operaappen-upload.jks -alias operaappen -keyalg RSA -keysize 2048 -validity 10000
```

Lägg sedan in under *Settings → Secrets and variables → Actions → Secrets*:

| Namn | Värde |
|---|---|
| `KEYSTORE_BASE64` | innehållet i `base64 -w0 operaappen-upload.jks` |
| `KEYSTORE_PASSWORD` | lösenordet till nyckelfilen |
| `KEY_ALIAS` | `operaappen` (eller det alias du valde) |
| `KEY_PASSWORD` | nyckelns lösenord |

Spara nyckelfilen och lösenorden säkert – de behövs för varje uppdatering av appen.
Versionsnumret (versionCode) räknas upp automatiskt för varje bygge.

### App-id

App-id:t är `com.european_opera_performances.myapp` (ange samma paketnamn när appen skapas i Play Console) i `android/app/build.gradle.kts` (`applicationId`).
Det får inte ändras efter första uppladdningen till Play. (Kotlin-paketet heter fortfarande
`se.operaappen.app` – det syns inte för användarna och behöver inte ändras.)

## Bygga lokalt i Android Studio

Öppna mappen `android/`. Byt `DITT-GITHUB-NAMN` i `android/gradle.properties` mot ditt GitHub-namn
så hämtar även lokala byggen rätt fil. För signerade byggen lokalt: skapa `android/keystore.properties`
med `storeFile`, `storePassword`, `keyAlias`, `keyPassword` (filen ignoreras av git).

## Om en webbplats ändras

Om ett operahus bygger om sin webbplats kan hämtningen för just det huset sluta fungera.
Då behåller appen husets föreställningar från förra lyckade hämtningen och de övriga husen
uppdateras som vanligt. I `data/forestallningar.json` står `"status": "gammal-data"` och
felet under `houses`, och i Actions-loggen syns `[FEL]` för huset.

Koden för varje operahus ligger i `scraper/sources/`. Tester mot sparade sidutdrag: `python -m pytest scraper/tests`.
Kör hämtningen lokalt: `pip install -r scraper/requirements.txt && python scraper/run.py`
(eller bara vissa hus: `python scraper/run.py malmo-opera folkoperan`).

## Lägga till fler operahus

1. Lägg till huset i `scraper/houses.py`.
2. Skriv en `fetch()` i `scraper/sources/` som returnerar `Performance`-objekt
   (eller lägg till huset i `nortic.py` om det säljer biljetter via Nortic).
3. Koppla in den i `FETCHERS` i `scraper/run.py`.
