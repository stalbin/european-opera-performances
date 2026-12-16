# Butikstexter för Google Play, ett språk per Play-språkkod. Kör: python3 play-store/listing.py
# Skriver play-store/LISTING.md och kontrollerar Plays teckengränser (titel 30, kort 80, full 4000).
import os

TITLE = "European Opera Performances"

L = {
"en-GB": ("English",
 "Opera, ballet and concerts at Europe's opera houses and festivals – in one list.",
 """Find out what is on at Europe's opera houses and opera festivals – all in one place, from today onwards.

European Opera Performances gathers the programmes of around 100 opera houses and festivals in more than 30 countries, from Stockholm, Vienna and Paris to Milan, Madrid, Athens and Moscow. The list is updated every day from the opera houses' own websites.

• Choose a city – type Vienna, Wien or Вена, the app understands them all
• Pick a start date and see what is playing from then on
• Filter by opera house and by genre: opera, operetta, ballet and dance, musical, concert, children and youth
• Search for a work or an opera house
• Tap a performance to read more on the opera house's own page, or go straight to the ticket shop
• Sold-out and cancelled performances, premieres and venues are shown when the opera house publishes them
• Works offline with the most recently downloaded list
• Available in 18 languages; titles in Cyrillic and Greek are also shown in Latin letters

The app covers the larger opera houses and festivals, not every stage in Europe, and some opera houses' calendars cannot be read automatically. Always check the time and venue with the opera house before buying tickets.

No advertising, no accounts and no tracking."""),
"sv-SE": ("Svenska",
 "Opera, balett och konserter på Europas operahus och festivaler – i en lista.",
 """Se vad som spelas på Europas operahus och operafestivaler – samlat på ett ställe, från idag och framåt.

European Opera Performances samlar programmen från ett hundratal operahus och festivaler i över 30 länder, från Stockholm, Wien och Paris till Milano, Madrid, Aten och Moskva. Listan uppdateras varje dag från operahusens egna webbplatser.

• Välj ort – skriv Wien, Vienna eller Вена, appen förstår alla
• Välj ett startdatum och se vad som spelas från då
• Filtrera på operahus och genre: opera, operett, balett och dans, musikal, konsert, barn och unga
• Sök efter ett verk eller ett operahus
• Tryck på en föreställning för att läsa mer på operahusets egen sida, eller gå direkt till biljettköpet
• Utsålda och inställda föreställningar, premiärer och scener visas när operahuset publicerar dem
• Fungerar utan nät med den senast hämtade listan
• Finns på 18 språk; titlar på kyrilliska och grekiska visas även med latinska bokstäver

Appen omfattar de större operahusen och festivalerna, inte alla scener i Europa, och några operahus kalendrar går inte att läsa in automatiskt. Kontrollera alltid tid och plats hos operahuset innan du köper biljett.

Ingen reklam, inga konton och ingen spårning."""),
"da-DK": ("Dansk",
 "Opera, ballet og koncerter på Europas operahuse og festivaler – i én liste.",
 """Se, hvad der spiller på Europas operahuse og operafestivaler – samlet ét sted, fra i dag og frem.

European Opera Performances samler programmerne fra omkring 100 operahuse og festivaler i over 30 lande, fra København, Wien og Paris til Milano, Madrid, Athen og Moskva. Listen opdateres hver dag fra operahusenes egne hjemmesider.

• Vælg by – skriv Wien, Vienna eller Вена, appen forstår dem alle
• Vælg en startdato og se, hvad der spiller fra da af
• Filtrér efter operahus og genre: opera, operette, ballet og dans, musical, koncert, børn og unge
• Søg efter et værk eller et operahus
• Tryk på en forestilling for at læse mere på operahusets egen side, eller gå direkte til billetkøbet
• Udsolgte og aflyste forestillinger, premierer og scener vises, når operahuset offentliggør dem
• Virker uden net med den senest hentede liste
• Findes på 18 sprog; titler på kyrillisk og græsk vises også med latinske bogstaver

Appen omfatter de større operahuse og festivaler, ikke alle scener i Europa, og nogle operahuses kalendere kan ikke indlæses automatisk. Kontrollér altid tid og sted hos operahuset, før du køber billet.

Ingen reklamer, ingen konti og ingen sporing."""),
"no-NO": ("Norsk (bokmål)",
 "Opera, ballett og konserter ved Europas operahus og festivaler – i én liste.",
 """Se hva som spilles ved Europas operahus og operafestivaler – samlet på ett sted, fra i dag og fremover.

European Opera Performances samler programmene fra rundt 100 operahus og festivaler i over 30 land, fra Oslo, Wien og Paris til Milano, Madrid, Athen og Moskva. Listen oppdateres hver dag fra operahusenes egne nettsider.

• Velg by – skriv Wien, Vienna eller Вена, appen forstår alle
• Velg en startdato og se hva som spilles fra da av
• Filtrer på operahus og sjanger: opera, operette, ballett og dans, musikal, konsert, barn og unge
• Søk etter et verk eller et operahus
• Trykk på en forestilling for å lese mer på operahusets egen side, eller gå rett til billettkjøpet
• Utsolgte og avlyste forestillinger, premierer og scener vises når operahuset publiserer dem
• Fungerer uten nett med den sist hentede listen
• Finnes på 18 språk; titler på kyrillisk og gresk vises også med latinske bokstaver

Appen omfatter de større operahusene og festivalene, ikke alle scener i Europa, og kalenderne til noen operahus kan ikke leses inn automatisk. Sjekk alltid tid og sted hos operahuset før du kjøper billett.

Ingen reklame, ingen kontoer og ingen sporing."""),
"fi-FI": ("Suomi",
 "Ooppera, baletti ja konsertit Euroopan oopperataloissa ja festivaaleilla.",
 """Katso, mitä Euroopan oopperataloissa ja oopperafestivaaleilla esitetään – koottuna yhteen paikkaan tästä päivästä eteenpäin.

European Opera Performances kokoaa noin sadan oopperatalon ja festivaalin ohjelmistot yli 30 maasta: Helsingistä, Wienistä ja Pariisista Milanoon, Madridiin, Ateenaan ja Moskovaan. Lista päivitetään joka päivä oopperatalojen omilta verkkosivuilta.

• Valitse kaupunki – kirjoita Wien, Vienna tai Вена, sovellus ymmärtää ne kaikki
• Valitse alkupäivä ja näe, mitä esitetään siitä eteenpäin
• Suodata oopperatalon ja lajityypin mukaan: ooppera, operetti, baletti ja tanssi, musikaali, konsertti, lapset ja nuoret
• Hae teosta tai oopperataloa
• Napauta esitystä lukeaksesi lisää oopperatalon omalta sivulta tai siirry suoraan lippukauppaan
• Loppuunmyydyt ja perutut esitykset, ensi-illat ja näyttämöt näytetään, kun oopperatalo julkaisee ne
• Toimii ilman verkkoyhteyttä viimeksi haetulla listalla
• Saatavilla 18 kielellä; kyrillisin ja kreikkalaisin kirjaimin kirjoitetut nimet näytetään myös latinalaisin kirjaimin

Sovellus kattaa suuremmat oopperatalot ja festivaalit, ei kaikkia Euroopan näyttämöitä, eikä joidenkin oopperatalojen kalentereita voida lukea automaattisesti. Tarkista aina aika ja paikka oopperatalolta ennen lippujen ostamista.

Ei mainoksia, ei tilejä eikä seurantaa."""),
"is-IS": ("Íslenska",
 "Ópera, ballett og tónleikar í óperuhúsum og á hátíðum Evrópu – á einum lista.",
 """Sjáðu hvað er á dagskrá í óperuhúsum og á óperuhátíðum Evrópu – allt á einum stað, frá deginum í dag og áfram.

European Opera Performances safnar saman dagskrá um hundrað óperuhúsa og hátíða í meira en 30 löndum, frá Reykjavík, Vín og París til Mílanó, Madrídar, Aþenu og Moskvu. Listinn er uppfærður daglega af vefsíðum óperuhúsanna.

• Veldu borg – skrifaðu Vín, Vienna eða Вена, appið skilur þau öll
• Veldu upphafsdag og sjáðu hvað er sýnt frá þeim degi
• Síaðu eftir óperuhúsi og tegund: ópera, óperetta, ballett og dans, söngleikur, tónleikar, börn og ungmenni
• Leitaðu að verki eða óperuhúsi
• Ýttu á sýningu til að lesa meira á síðu óperuhússins eða farðu beint í miðasöluna
• Uppseldar og aflýstar sýningar, frumsýningar og svið birtast þegar óperuhúsið birtir þær
• Virkar án nettengingar með síðast sótta listanum
• Á 18 tungumálum; titlar með kyrillísku og grísku letri birtast einnig með latnesku letri

Appið nær til stærri óperuhúsa og hátíða, ekki allra sviða í Evrópu, og ekki er hægt að lesa dagatöl sumra óperuhúsa sjálfvirkt. Athugaðu alltaf tíma og stað hjá óperuhúsinu áður en þú kaupir miða.

Engar auglýsingar, engir aðgangar og engin rakning."""),
"de-DE": ("Deutsch",
 "Oper, Ballett und Konzerte an Europas Opern und Festivals – in einer Liste.",
 """Sehen Sie, was in Europas Opernhäusern und bei Opernfestivals gespielt wird – an einem Ort, ab heute.

European Opera Performances bündelt die Spielpläne von rund 100 Opernhäusern und Festivals in über 30 Ländern, von Wien, Berlin und Paris bis Mailand, Madrid, Athen und Moskau. Die Liste wird täglich von den Websites der Opernhäuser aktualisiert.

• Stadt wählen – ob Wien, Vienna oder Вена, die App versteht alle Schreibweisen
• Ein Startdatum wählen und sehen, was ab dann gespielt wird
• Nach Opernhaus und Sparte filtern: Oper, Operette, Ballett und Tanz, Musical, Konzert, Kinder und Jugend
• Nach einem Werk oder einem Opernhaus suchen
• Eine Vorstellung antippen, um auf der Seite des Opernhauses mehr zu lesen, oder direkt zum Kartenkauf gehen
• Ausverkaufte und abgesagte Vorstellungen, Premieren und Spielstätten werden angezeigt, wenn das Opernhaus sie veröffentlicht
• Funktioniert offline mit der zuletzt geladenen Liste
• In 18 Sprachen; Titel in kyrillischer und griechischer Schrift werden auch in lateinischen Buchstaben angezeigt

Die App umfasst die größeren Opernhäuser und Festivals, nicht jede Bühne in Europa, und die Spielpläne einiger Opernhäuser lassen sich nicht automatisch einlesen. Prüfen Sie Zeit und Ort immer beim Opernhaus, bevor Sie Karten kaufen.

Keine Werbung, keine Konten und kein Tracking."""),
"fr-FR": ("Français",
 "Opéra, ballet et concerts dans les maisons d'opéra et festivals d'Europe.",
 """Découvrez ce qui se joue dans les maisons d'opéra et les festivals d'opéra d'Europe – réuni en un seul endroit, à partir d'aujourd'hui.

European Opera Performances rassemble les programmes d'une centaine de maisons d'opéra et de festivals dans plus de 30 pays, de Paris, Vienne et Bruxelles à Milan, Madrid, Athènes et Moscou. La liste est mise à jour chaque jour à partir des sites des opéras.

• Choisissez une ville – Vienne, Wien ou Вена, l'application les comprend toutes
• Choisissez une date de début et voyez ce qui se joue à partir de ce jour
• Filtrez par maison d'opéra et par genre : opéra, opérette, ballet et danse, comédie musicale, concert, jeune public
• Recherchez une œuvre ou une maison d'opéra
• Touchez une représentation pour en savoir plus sur le site de l'opéra, ou allez directement à la billetterie
• Les représentations complètes ou annulées, les premières et les salles sont indiquées lorsque l'opéra les publie
• Fonctionne hors ligne avec la dernière liste téléchargée
• Disponible en 18 langues ; les titres en cyrillique et en grec sont aussi affichés en lettres latines

L'application couvre les grandes maisons d'opéra et les grands festivals, pas toutes les scènes d'Europe, et les calendriers de certains opéras ne peuvent pas être lus automatiquement. Vérifiez toujours l'heure et le lieu auprès de l'opéra avant d'acheter vos billets.

Sans publicité, sans compte et sans suivi."""),
"it-IT": ("Italiano",
 "Opera, balletto e concerti nei teatri d'opera e nei festival d'Europa.",
 """Scopri cosa va in scena nei teatri d'opera e nei festival lirici d'Europa – tutto in un unico posto, da oggi in poi.

European Opera Performances raccoglie i cartelloni di circa 100 teatri d'opera e festival in oltre 30 paesi, da Milano, Venezia e Roma a Vienna, Parigi, Atene e Mosca. L'elenco viene aggiornato ogni giorno dai siti dei teatri.

• Scegli una città – Vienna, Wien o Вена, l'app le riconosce tutte
• Scegli una data di inizio e vedi cosa è in programma da quel giorno
• Filtra per teatro e per genere: opera, operetta, balletto e danza, musical, concerto, bambini e ragazzi
• Cerca un'opera o un teatro
• Tocca uno spettacolo per saperne di più sul sito del teatro, oppure vai direttamente alla biglietteria
• Spettacoli esauriti e annullati, prime e sale vengono indicati quando il teatro li pubblica
• Funziona anche offline con l'ultimo elenco scaricato
• Disponibile in 18 lingue; i titoli in cirillico e in greco sono mostrati anche in caratteri latini

L'app comprende i teatri d'opera e i festival più importanti, non tutti i palcoscenici d'Europa, e i calendari di alcuni teatri non possono essere letti automaticamente. Verifica sempre orario e luogo presso il teatro prima di acquistare i biglietti.

Nessuna pubblicità, nessun account e nessun tracciamento."""),
"es-ES": ("Español",
 "Ópera, ballet y conciertos en los teatros y festivales de ópera de Europa.",
 """Descubre qué se representa en los teatros de ópera y festivales líricos de Europa, todo en un solo lugar, a partir de hoy.

European Opera Performances reúne la programación de unos 100 teatros de ópera y festivales de más de 30 países, de Madrid, Barcelona y Valencia a Viena, París, Atenas y Moscú. La lista se actualiza cada día a partir de las webs de los teatros.

• Elige una ciudad: Viena, Wien o Вена, la aplicación las entiende todas
• Elige una fecha de inicio y mira qué se representa desde ese día
• Filtra por teatro y por género: ópera, opereta, ballet y danza, musical, concierto, público infantil y juvenil
• Busca una obra o un teatro
• Toca una función para leer más en la web del teatro o ve directamente a la venta de entradas
• Las funciones agotadas y canceladas, los estrenos y las salas se muestran cuando el teatro los publica
• Funciona sin conexión con la última lista descargada
• Disponible en 18 idiomas; los títulos en cirílico y griego también se muestran en letras latinas

La aplicación incluye los principales teatros y festivales, no todos los escenarios de Europa, y los calendarios de algunos teatros no se pueden leer automáticamente. Comprueba siempre la hora y el lugar con el teatro antes de comprar entradas.

Sin publicidad, sin cuentas y sin seguimiento."""),
"pt-PT": ("Português",
 "Ópera, bailado e concertos nos teatros e festivais de ópera da Europa.",
 """Descubra o que está em cena nos teatros de ópera e festivais líricos da Europa – tudo num só lugar, a partir de hoje.

O European Opera Performances reúne a programação de cerca de 100 teatros de ópera e festivais em mais de 30 países, de Lisboa, Madrid e Paris a Viena, Milão, Atenas e Moscovo. A lista é atualizada todos os dias a partir dos sites dos teatros.

• Escolha uma cidade – Viena, Wien ou Вена, a aplicação compreende todas
• Escolha uma data de início e veja o que está em cena a partir desse dia
• Filtre por teatro e por género: ópera, opereta, bailado e dança, musical, concerto, infantojuvenil
• Pesquise uma obra ou um teatro
• Toque num espetáculo para saber mais no site do teatro ou vá diretamente à bilheteira
• Espetáculos esgotados e cancelados, estreias e salas são indicados quando o teatro os publica
• Funciona sem ligação com a última lista transferida
• Disponível em 18 línguas; os títulos em cirílico e grego também são mostrados em letras latinas

A aplicação abrange os principais teatros de ópera e festivais, não todos os palcos da Europa, e os calendários de alguns teatros não podem ser lidos automaticamente. Confirme sempre a hora e o local junto do teatro antes de comprar bilhetes.

Sem publicidade, sem contas e sem rastreio."""),
"nl-NL": ("Nederlands",
 "Opera, ballet en concerten in Europese operahuizen en festivals – in één lijst.",
 """Bekijk wat er speelt in de operahuizen en operafestivals van Europa – op één plek, vanaf vandaag.

European Opera Performances verzamelt de programma's van zo'n 100 operahuizen en festivals in meer dan 30 landen, van Amsterdam, Brussel en Antwerpen tot Wenen, Parijs, Athene en Moskou. De lijst wordt elke dag bijgewerkt vanaf de websites van de operahuizen.

• Kies een stad – Wenen, Wien of Вена, de app begrijpt ze allemaal
• Kies een begindatum en zie wat er vanaf dan speelt
• Filter op operahuis en genre: opera, operette, ballet en dans, musical, concert, kinderen en jongeren
• Zoek naar een werk of een operahuis
• Tik op een voorstelling om meer te lezen op de site van het operahuis, of ga direct naar de kaartverkoop
• Uitverkochte en geannuleerde voorstellingen, premières en zalen worden getoond als het operahuis ze publiceert
• Werkt offline met de laatst gedownloade lijst
• Beschikbaar in 18 talen; titels in Cyrillisch en Grieks schrift worden ook in Latijnse letters getoond

De app omvat de grotere operahuizen en festivals, niet elk podium in Europa, en de agenda's van sommige operahuizen kunnen niet automatisch worden ingelezen. Controleer altijd tijd en plaats bij het operahuis voordat je kaarten koopt.

Geen reclame, geen accounts en geen tracking."""),
"pl-PL": ("Polski",
 "Opera, balet i koncerty w europejskich teatrach operowych i na festiwalach.",
 """Sprawdź, co grają europejskie teatry operowe i festiwale operowe – wszystko w jednym miejscu, od dziś.

European Opera Performances zbiera repertuar około 100 teatrów operowych i festiwali w ponad 30 krajach – od Warszawy, Krakowa i Gdańska po Wiedeń, Paryż, Ateny i Moskwę. Lista jest codziennie aktualizowana na podstawie stron teatrów.

• Wybierz miasto – Wiedeń, Wien czy Вена, aplikacja rozumie wszystkie nazwy
• Wybierz datę początkową i zobacz, co grają od tego dnia
• Filtruj według teatru i gatunku: opera, operetka, balet i taniec, musical, koncert, dla dzieci i młodzieży
• Wyszukaj utwór lub teatr
• Dotknij spektaklu, aby przeczytać więcej na stronie teatru, lub przejdź od razu do kasy biletowej
• Spektakle wyprzedane i odwołane, premiery i sceny są pokazywane, gdy teatr je publikuje
• Działa offline z ostatnio pobraną listą
• Dostępna w 18 językach; tytuły zapisane cyrylicą i alfabetem greckim są też pokazywane literami łacińskimi

Aplikacja obejmuje większe teatry operowe i festiwale, nie wszystkie sceny w Europie, a kalendarzy niektórych teatrów nie da się odczytać automatycznie. Przed zakupem biletów zawsze sprawdź godzinę i miejsce w teatrze.

Bez reklam, bez kont i bez śledzenia."""),
"cs-CZ": ("Čeština",
 "Opera, balet a koncerty v evropských operních domech a na festivalech.",
 """Podívejte se, co hrají evropské operní domy a operní festivaly – vše na jednom místě, ode dneška.

European Opera Performances shromažďuje programy zhruba 100 operních domů a festivalů ve více než 30 zemích – od Prahy, Brna a Bratislavy po Vídeň, Paříž, Atény a Moskvu. Seznam se každý den aktualizuje z webů divadel.

• Vyberte město – Vídeň, Wien nebo Вена, aplikace rozumí všem
• Zvolte počáteční datum a podívejte se, co se hraje od toho dne
• Filtrujte podle divadla a žánru: opera, opereta, balet a tanec, muzikál, koncert, pro děti a mládež
• Vyhledejte dílo nebo divadlo
• Klepněte na představení a přečtěte si víc na stránkách divadla, nebo přejděte rovnou k nákupu vstupenek
• Vyprodaná a zrušená představení, premiéry a scény se zobrazí, když je divadlo zveřejní
• Funguje offline s naposledy staženým seznamem
• K dispozici v 18 jazycích; názvy v cyrilici a řečtině se zobrazují i latinkou

Aplikace zahrnuje větší operní domy a festivaly, ne všechny scény v Evropě, a kalendáře některých divadel zatím nelze načíst automaticky. Před koupí vstupenek si vždy ověřte čas a místo u divadla.

Bez reklam, bez účtů a bez sledování."""),
"hu-HU": ("Magyar",
 "Opera, balett és koncertek Európa operaházaiban és fesztiváljain – egy listában.",
 """Nézze meg, mit játszanak Európa operaházaiban és operafesztiváljain – egy helyen, mától kezdve.

Az European Opera Performances mintegy 100 operaház és fesztivál műsorát gyűjti össze több mint 30 országból, Budapesttől, Bécstől és Prágától Milánóig, Madridig, Athénig és Moszkváig. A lista naponta frissül az operaházak saját honlapjairól.

• Válasszon várost – Bécs, Wien vagy Вена, az alkalmazás mindegyiket érti
• Válasszon kezdő dátumot, és nézze meg, mi megy attól a naptól
• Szűrjön operaházra és műfajra: opera, operett, balett és tánc, musical, koncert, gyerekeknek és fiataloknak
• Keressen műre vagy operaházra
• Koppintson egy előadásra, hogy többet olvasson az operaház oldalán, vagy lépjen egyenesen a jegyvásárláshoz
• A teltházas és elmaradó előadásokat, a bemutatókat és a helyszíneket is mutatja, ha az operaház közzéteszi őket
• Internet nélkül is működik a legutóbb letöltött listával
• 18 nyelven érhető el; a cirill és görög betűs címek latin betűkkel is megjelennek

Az alkalmazás a nagyobb operaházakat és fesztiválokat tartalmazza, nem Európa összes színpadát, és néhány operaház műsornaptára nem olvasható be automatikusan. Jegyvásárlás előtt mindig ellenőrizze az időpontot és a helyszínt az operaháznál.

Reklámok, fiókok és követés nélkül."""),
"ru-RU": ("Русский",
 "Опера, балет и концерты оперных театров и фестивалей Европы – в одном списке.",
 """Узнайте, что идёт в оперных театрах и на оперных фестивалях Европы, – всё в одном месте, начиная с сегодняшнего дня.

European Opera Performances собирает афиши около 100 оперных театров и фестивалей более чем в 30 странах – от Москвы, Санкт-Петербурга и Новосибирска до Вены, Парижа, Милана и Афин. Список обновляется каждый день с сайтов театров.

• Выберите город – Вена, Wien или Vienna, приложение понимает все варианты
• Выберите начальную дату и посмотрите, что идёт с этого дня
• Фильтруйте по театру и жанру: опера, оперетта, балет и танец, мюзикл, концерт, для детей и юношества
• Ищите произведение или театр
• Нажмите на спектакль, чтобы прочитать подробнее на сайте театра, или сразу перейдите к покупке билетов
• Проданные и отменённые спектакли, премьеры и сцены отображаются, если театр их публикует
• Работает без интернета с последним загруженным списком
• Доступно на 18 языках

Приложение охватывает крупные оперные театры и фестивали, а не все сцены Европы, и афиши некоторых театров пока невозможно считать автоматически. Перед покупкой билетов всегда проверяйте время и место на сайте театра.

Без рекламы, учётных записей и отслеживания."""),
"tr-TR": ("Türkçe",
 "Avrupa'nın opera binaları ve festivallerinde opera, bale ve konserler.",
 """Avrupa'nın opera binalarında ve opera festivallerinde neler sahnelendiğini görün – hepsi tek bir yerde, bugünden itibaren.

European Opera Performances, 30'dan fazla ülkede yaklaşık 100 opera binası ve festivalin programını bir araya getirir: Viyana, Paris ve Milano'dan Madrid, Atina ve Moskova'ya. Liste her gün opera binalarının kendi web sitelerinden güncellenir.

• Bir şehir seçin – Viyana, Wien ya da Вена, uygulama hepsini anlar
• Bir başlangıç tarihi seçin ve o günden itibaren neler sahnelendiğini görün
• Opera binasına ve türe göre filtreleyin: opera, operet, bale ve dans, müzikal, konser, çocuk ve gençlik
• Bir eser ya da opera binası arayın
• Opera binasının kendi sayfasında daha fazlasını okumak için bir gösteriye dokunun ya da doğrudan bilet satışına gidin
• Tükenen ve iptal edilen gösteriler, prömiyerler ve salonlar, opera binası yayımladığında gösterilir
• En son indirilen listeyle çevrimdışı çalışır
• 18 dilde kullanılabilir; Kiril ve Yunan alfabesindeki başlıklar Latin harfleriyle de gösterilir

Uygulama Avrupa'daki her sahneyi değil, daha büyük opera binalarını ve festivalleri kapsar; bazı opera binalarının takvimleri otomatik olarak okunamamaktadır. Bilet almadan önce saati ve yeri her zaman opera binasından kontrol edin.

Reklam, hesap ve izleme yok."""),
}

# Villkoren (Google kräver att de framgår): tre dygns provperiod, sedan ett engångsköp i Google Play.
TRIAL = {
 "en-GB": "Try the app for three days. After that it is unlocked for good with a one-time purchase in Google Play; without a purchase it stops working when the trial period ends.",
 "sv-SE": "Prova appen i tre dygn. Sedan låses den upp för alltid med ett engångsköp i Google Play; utan köp slutar den fungera när provperioden är slut.",
 "da-DK": "Prøv appen i tre døgn. Derefter låses den op for altid med et engangskøb i Google Play; uden køb holder den op med at virke, når prøveperioden er slut.",
 "no-NO": "Prøv appen i tre døgn. Deretter låses den opp for godt med et engangskjøp i Google Play; uten kjøp slutter den å virke når prøveperioden er over.",
 "fi-FI": "Kokeile sovellusta kolme päivää. Sen jälkeen se avataan pysyvästi kertaostolla Google Playssa; ilman ostoa se lakkaa toimimasta, kun kokeilujakso päättyy.",
 "is-IS": "Prófaðu appið í þrjá daga. Eftir það er það opnað til frambúðar með stakri greiðslu í Google Play; án kaupa hættir það að virka þegar prufutímanum lýkur.",
 "de-DE": "Teste die App drei Tage lang. Danach wird sie mit einem einmaligen Kauf in Google Play dauerhaft freigeschaltet; ohne Kauf funktioniert sie nach Ende des Testzeitraums nicht mehr.",
 "fr-FR": "Essayez l'application pendant trois jours. Elle se débloque ensuite pour de bon avec un achat unique dans Google Play ; sans achat, elle cesse de fonctionner à la fin de la période d'essai.",
 "it-IT": "Prova l'app per tre giorni. Poi si sblocca per sempre con un acquisto unico su Google Play; senza acquisto smette di funzionare alla fine del periodo di prova.",
 "es-ES": "Prueba la app durante tres días. Después se desbloquea para siempre con una compra única en Google Play; sin compra, deja de funcionar cuando termina el periodo de prueba.",
 "pt-PT": "Experimente a app durante três dias. Depois é desbloqueada para sempre com uma compra única no Google Play; sem compra, deixa de funcionar quando o período de teste termina.",
 "nl-NL": "Probeer de app drie dagen. Daarna ontgrendel je hem voorgoed met een eenmalige aankoop in Google Play; zonder aankoop werkt hij niet meer zodra de proefperiode voorbij is.",
 "pl-PL": "Wypróbuj aplikację przez trzy dni. Potem odblokujesz ją na stałe jednorazowym zakupem w Google Play; bez zakupu przestanie działać po zakończeniu okresu próbnego.",
 "cs-CZ": "Vyzkoušejte aplikaci tři dny. Poté ji natrvalo odemknete jednorázovým nákupem v Google Play; bez nákupu přestane fungovat po skončení zkušebního období.",
 "hu-HU": "Próbáld ki az alkalmazást három napig. Utána egyszeri vásárlással véglegesen feloldható a Google Playen; vásárlás nélkül a próbaidőszak végén leáll.",
 "ru-RU": "Попробуйте приложение в течение трёх дней. После этого оно разблокируется навсегда разовой покупкой в Google Play; без покупки оно перестанет работать после окончания пробного периода.",
 "tr-TR": "Uygulamayı üç gün deneyin. Ardından Google Play'de tek seferlik bir satın alma ile kalıcı olarak kilidi açılır; satın alınmazsa deneme süresi bitince çalışmayı durdurur.",
}

# Nya funktioner (version 1.1): fyra punkter som läggs in efter punkten om att trycka på en föreställning.
FEATURES = {
 "en-GB": ("Map with all the opera houses – tap one to see what is on there",
           "Near me: performances within 50 km of where you are; your location stays on the phone",
           "Save performances with the star and get a reminder the evening before or two hours before",
           "Home screen widget with the performances near you (within 50 km), or in a country you choose"),
 "sv-SE": ("Karta med alla operahus – tryck på ett för att se vad som spelas där",
           "Nära mig: föreställningar inom 50 km från där du är; positionen stannar i telefonen",
           "Spara föreställningar med stjärnan och få en påminnelse kvällen före eller två timmar före",
           "Widget för hemskärmen med föreställningarna nära dig (inom 50 km) eller i ett land du väljer"),
 "da-DK": ("Kort med alle operahusene – tryk på et for at se, hvad der spiller der",
           "Nær mig: forestillinger inden for 50 km fra, hvor du er; din position bliver på telefonen",
           "Gem forestillinger med stjernen og få en påmindelse aftenen før eller to timer før",
           "Widget til startskærmen med forestillingerne nær dig (inden for 50 km) eller i et land, du vælger"),
 "no-NO": ("Kart med alle operahusene – trykk på ett for å se hva som spilles der",
           "Nær meg: forestillinger innenfor 50 km fra der du er; posisjonen blir på telefonen",
           "Lagre forestillinger med stjernen og få en påminnelse kvelden før eller to timer før",
           "Widget for startskjermen med forestillingene nær deg (innenfor 50 km) eller i et land du velger"),
 "fi-FI": ("Kartta, jossa ovat kaikki oopperatalot – napauta taloa nähdäksesi sen ohjelman",
           "Lähelläni: esitykset 50 km:n säteellä sijainnistasi; sijainti pysyy puhelimessa",
           "Tallenna esityksiä tähdellä ja saat muistutuksen edellisenä iltana tai kaksi tuntia ennen",
           "Aloitusnäytön widget, jossa näkyvät lähelläsi (50 km:n säteellä) tai valitsemassasi maassa olevat esitykset"),
 "is-IS": ("Kort með öllum óperuhúsunum – ýttu á eitt til að sjá hvað er sýnt þar",
           "Nálægt mér: sýningar innan 50 km frá þér; staðsetningin verður eftir í símanum",
           "Vistaðu sýningar með stjörnunni og fáðu áminningu kvöldið áður eða tveimur tímum áður",
           "Græja á heimaskjáinn með sýningum nálægt þér (innan 50 km) eða í landi sem þú velur"),
 "de-DE": ("Karte mit allen Opernhäusern – tippe auf eines, um zu sehen, was dort gespielt wird",
           "In meiner Nähe: Vorstellungen im Umkreis von 50 km; dein Standort bleibt auf dem Telefon",
           "Speichere Vorstellungen mit dem Stern und erhalte eine Erinnerung am Abend vorher oder zwei Stunden vorher",
           "Widget für den Startbildschirm mit den Vorstellungen in deiner Nähe (im Umkreis von 50 km) oder in einem Land deiner Wahl"),
 "fr-FR": ("Carte de toutes les maisons d'opéra – touchez-en une pour voir ce qui s'y joue",
           "Près de moi : les représentations dans un rayon de 50 km ; votre position reste sur le téléphone",
           "Enregistrez des représentations avec l'étoile et recevez un rappel la veille au soir ou deux heures avant",
           "Widget pour l'écran d'accueil avec les représentations près de vous (à moins de 50 km) ou dans le pays de votre choix"),
 "it-IT": ("Mappa con tutti i teatri d'opera – toccane uno per vedere cosa va in scena",
           "Vicino a me: spettacoli entro 50 km da dove sei; la tua posizione resta sul telefono",
           "Salva gli spettacoli con la stella e ricevi un promemoria la sera prima o due ore prima",
           "Widget per la schermata Home con gli spettacoli vicino a te (entro 50 km) o in un paese a tua scelta"),
 "es-ES": ("Mapa con todos los teatros de ópera: toca uno para ver qué se representa allí",
           "Cerca de mí: funciones a menos de 50 km de donde estás; tu ubicación se queda en el teléfono",
           "Guarda funciones con la estrella y recibe un recordatorio la tarde anterior o dos horas antes",
           "Widget para la pantalla de inicio con las funciones cerca de ti (a menos de 50 km) o en el país que elijas"),
 "pt-PT": ("Mapa com todos os teatros de ópera – toque num para ver o que está em cena",
           "Perto de mim: espetáculos num raio de 50 km; a sua localização fica no telemóvel",
           "Guarde espetáculos com a estrela e receba um lembrete na véspera à noite ou duas horas antes",
           "Widget para o ecrã principal com os espetáculos perto de si (num raio de 50 km) ou num país à sua escolha"),
 "nl-NL": ("Kaart met alle operahuizen – tik op een huis om te zien wat er speelt",
           "In de buurt: voorstellingen binnen 50 km van waar je bent; je locatie blijft op de telefoon",
           "Bewaar voorstellingen met de ster en krijg een herinnering de avond ervoor of twee uur ervoor",
           "Widget voor het beginscherm met de voorstellingen bij jou in de buurt (binnen 50 km) of in een land naar keuze"),
 "pl-PL": ("Mapa wszystkich teatrów operowych – dotknij teatru, aby zobaczyć, co w nim grają",
           "W pobliżu: spektakle w promieniu 50 km od Ciebie; Twoja lokalizacja zostaje w telefonie",
           "Zapisuj spektakle gwiazdką i dostawaj przypomnienie wieczorem dzień wcześniej lub dwie godziny wcześniej",
           "Widżet na ekran główny ze spektaklami w pobliżu (w promieniu 50 km) lub w wybranym kraju"),
 "cs-CZ": ("Mapa všech operních domů – klepnutím na dům uvidíte, co se v něm hraje",
           "V okolí: představení do 50 km od vás; vaše poloha zůstává v telefonu",
           "Ukládejte představení hvězdičkou a dostanete připomínku večer předem nebo dvě hodiny předem",
           "Widget na plochu s představeními ve vašem okolí (do 50 km) nebo ve zvolené zemi"),
 "hu-HU": ("Térkép az összes operaházzal – koppints egyre, és látod, mit játszanak ott",
           "A közelemben: előadások 50 km-en belül; a tartózkodási helyed a telefonon marad",
           "Mentsd el az előadásokat csillaggal, és kapj emlékeztetőt előző este vagy két órával előtte",
           "Kezdőképernyő-widget a közeledben (50 km-en belül) vagy a választott országban lévő előadásokkal"),
 "ru-RU": ("Карта всех оперных театров – нажмите на театр, чтобы увидеть его афишу",
           "Рядом со мной: спектакли в радиусе 50 км; ваше местоположение остаётся на телефоне",
           "Сохраняйте спектакли звёздочкой и получайте напоминание накануне вечером или за два часа",
           "Виджет для главного экрана со спектаклями рядом с вами (в радиусе 50 км) или в выбранной стране"),
 "tr-TR": ("Tüm opera binalarının haritası – ne oynadığını görmek için birine dokunun",
           "Yakınımda: bulunduğunuz yere 50 km içindeki gösteriler; konumunuz telefonda kalır",
           "Gösterileri yıldızla kaydedin, önceki akşam veya iki saat önce hatırlatma alın",
           "Yakınınızdaki (50 km içinde) veya seçtiğiniz ülkedeki gösterileri gösteren ana ekran widget'ı"),
}

# App Store: samma villkor, men App Store i stället för Google Play, och att inget dras automatiskt (3.1.1).
STORE_APPLE = {
 "en-GB": ("in Google Play", "in the App Store"), "de-DE": ("in Google Play", "im App Store"),
 "fr-FR": ("dans Google Play", "dans l'App Store"), "it-IT": ("su Google Play", "sull'App Store"),
 "es-ES": ("en Google Play", "en el App Store"), "pt-PT": ("no Google Play", "na App Store"),
 "nl-NL": ("in Google Play", "in de App Store"), "fi-FI": ("Google Playssa", "App Storessa"),
 "hu-HU": ("a Google Playen", "az App Store-ban"), "tr-TR": ("Google Play'de", "App Store'da"),
}
NO_AUTO_CHARGE = {
 "en-GB": "Nothing is charged automatically.", "sv-SE": "Ingenting dras automatiskt.",
 "da-DK": "Der trækkes ikke noget automatisk.", "no-NO": "Ingenting trekkes automatisk.",
 "fi-FI": "Mitään ei veloiteta automaattisesti.", "is-IS": "Ekkert er gjaldfært sjálfkrafa.",
 "de-DE": "Es wird nichts automatisch abgebucht.", "fr-FR": "Rien n'est prélevé automatiquement.",
 "it-IT": "Non viene addebitato nulla automaticamente.", "es-ES": "No se cobra nada automáticamente.",
 "pt-PT": "Nada é cobrado automaticamente.", "nl-NL": "Er wordt niets automatisch afgeschreven.",
 "pl-PL": "Nic nie jest pobierane automatycznie.", "cs-CZ": "Nic se automaticky neúčtuje.",
 "hu-HU": "Semmit nem terhelünk automatikusan.", "ru-RU": "Ничего не списывается автоматически.",
 "tr-TR": "Otomatik olarak hiçbir ücret alınmaz.",
}


def with_features(full: str, code: str) -> str:
    """Lägger in de nya punkterna efter den femte punkten (tryck på en föreställning)."""
    lines = full.split("\n")
    bullets = [i for i, l in enumerate(lines) if l.startswith("• ")]
    assert len(bullets) == 8, (code, len(bullets))
    at = bullets[4] + 1
    return "\n".join(lines[:at] + ["• " + f for f in FEATURES[code]] + lines[at:])


def apple_trial(code: str) -> str:
    a, b = STORE_APPLE.get(code, ("Google Play", "App Store"))
    t = TRIAL[code].replace(a, b).replace("Google Play", "App Store")
    return t + " " + NO_AUTO_CHARGE[code]

LIMITS = {"title": 30, "short": 80, "full": 4000}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    problems = []
    out = ["# Google Play – butikstexter för European Opera Performances", "",
           "Klistra in under *Play Console → Väx → Butiksnärvaro → Huvudbutiksinfo*. Engelska (en-GB) är standardspråk;",
           "övriga läggs till under *Hantera översättningar → Lägg till egna översättningar*. Genereras av `listing.py`,",
           "som också kontrollerar Plays teckengränser (titel 30, kort beskrivning 80, fullständig beskrivning 4 000).", "",
           "Integritetspolicyns adress: https://github.com/Stalbin/european-opera-performances/blob/main/PRIVACY.md", "",
           "Grafik: `icon-512.png` (appikon 512×512) och `feature-1024x500.png` (funktionsbild 1024×500) i den här mappen,",
           "gjorda av `gen_icon/play_graphics.py`. Skärmbilder från telefonen (minst 2) laddar du upp själv.", "",
           "## Datasäkerhet (Play Console → Policy → Appinnehåll → Datasäkerhet)", "",
           "- Samlar eller delar appen användardata? **Nej.** Appen hämtar en offentlig datafil och sparar filterval och sparade",
           "  föreställningar lokalt. Positionen (Nära mig) används bara i telefonen för att räkna avstånd och lämnar den aldrig,",
           "  så den räknas inte som insamlad. Om Play frågar varför appen har positionsbehörighet: \"Visa föreställningar",
           "  inom 50 km (Nära mig). Positionen behandlas bara på enheten och skickas aldrig; widgeten använder den senaste positionen, avrundad till ca 1 km och sparad bara i telefonen.\"",
           "- Notiser: används bara för påminnelser om föreställningar som användaren själv har sparat.",
           "- Kartbilderna (Android) hämtas från OpenFreeMap; ingen position skickas, bara vilket kartområde som visas.",
           "- Krypteras data under överföring? **Ja** (https till raw.githubusercontent.com).",
           "- Kan användare begära att data raderas? Ingen data samlas in; lokala inställningar raderas när appen avinstalleras.",
           "- Annonser: **Nej**. Målgrupp: alla åldrar, men appen riktar sig inte särskilt till barn.",
           "- Appåtkomst: alla funktioner är tillgängliga utan inloggning.",
           "- Köp i appen: ett engångsköp (produkt-id `unlock_app`) efter tre dygns provperiod; betalningen sköts av Google Play.", ""]
    for code, (lang, short, full) in L.items():
        full = with_features(full, code).rstrip() + "\n\n" + TRIAL[code]
        for key, text in (("title", TITLE), ("short", short), ("full", full)):
            if len(text) > LIMITS[key]:
                problems.append(f"{code} {key}: {len(text)} > {LIMITS[key]}")
        out += [f"## {lang} ({code})", "", f"**Appnamn** ({len(TITLE)} tecken)", "", "```", TITLE, "```", "",
                f"**Kort beskrivning** ({len(short)} tecken)", "", "```", short, "```", "",
                f"**Fullständig beskrivning** ({len(full)} tecken)", "", "```", full, "```", ""]
    open(os.path.join(here, "LISTING.md"), "w", encoding="utf-8").write("\n".join(out))
    write_appstore(here, problems)
    print(f"{len(L)} språk skrivna till play-store/LISTING.md")
    if problems:
        print("FÖR LÅNGT:", *problems, sep="\n  ")
        raise SystemExit(1)


# App Store-språk för Play-koderna (isländska finns inte i App Store Connect)
APPLE_LOCALE = {"en-GB": "English (U.K.) och English (U.S.)", "sv-SE": "Swedish", "da-DK": "Danish", "no-NO": "Norwegian",
                "fi-FI": "Finnish", "de-DE": "German", "fr-FR": "French", "it-IT": "Italian", "es-ES": "Spanish (Spain)",
                "pt-PT": "Portuguese (Portugal)", "nl-NL": "Dutch", "pl-PL": "Polish", "cs-CZ": "Czech", "hu-HU": "Hungarian",
                "ru-RU": "Russian", "tr-TR": "Turkish"}


def write_appstore(here, problems):
    """APPSTORE.md: beskrivning och reklamtext för App Store Connect, med App Store i stället för Google Play."""
    out = ["# App Store – butikstexter för European Opera Performances", "",
           "Klistra in under *App Store Connect → appen → versionen → (språk)*. Genereras av `listing.py`.",
           "Gränser: namn 30, underrubrik 30, reklamtext 170, beskrivning 4 000 tecken. Isländska finns inte i App Store.",
           "Reklamtexten (Promotional Text) är den korta beskrivningen; den kan ändras utan ny granskning.", ""]
    for code, (lang, short, full) in L.items():
        if code not in APPLE_LOCALE:
            continue
        desc = with_features(full, code).rstrip() + "\n\n" + apple_trial(code)
        assert "Google" not in desc, code
        if len(desc) > 4000:
            problems.append(f"App Store {code}: {len(desc)} > 4000")
        if len(short) > 170:
            problems.append(f"App Store {code} reklamtext: {len(short)} > 170")
        out += [f"## {lang} – {APPLE_LOCALE[code]}", "", f"**Reklamtext** ({len(short)} tecken)", "", "```", short, "```", "",
                f"**Beskrivning** ({len(desc)} tecken)", "", "```", desc, "```", ""]
    open(os.path.join(here, "APPSTORE.md"), "w", encoding="utf-8").write("\n".join(out))
    print(f"{len(APPLE_LOCALE)} språk skrivna till play-store/APPSTORE.md")


if __name__ == "__main__":
    main()
