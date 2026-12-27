"""Надписи на экране — по-английски (озвучка остаётся русской).
tr(text): точный перевод из словаря; без кириллицы — как есть (годы, даты)."""
import re

EN = dict(x.split("|") for x in """1 100 ЛЕТ РЕСПУБЛИКИ|1,100 YEARS A REPUBLIC
12 000 ЖИТЕЛЕЙ|12,000 INHABITANTS
18 БРЮМЕРА|18 BRUMAIRE
20 ДНЕЙ|20 DAYS
27 КОРАБЛЕЙ|27 SHIPS
33 КОРАБЛЯ|33 SHIPS
47 ДНЕЙ|47 DAYS
> 150 000 ЧЕЛОВЕК|> 150,000 MEN
> 150 УЧЁНЫХ|> 150 SCHOLARS
> 300 000 ЧЕЛОВЕК|> 300,000 MEN
ВЕСЬ ПОХОД: > 600 000 ЧЕЛОВЕК|WHOLE CAMPAIGN: > 600,000 MEN
АВСТРИЯ|AUSTRIA
АДДА|ADDA RIVER
Абукир|Aboukir
Акра|Acre
Александр I|Alexander I
Александрия|Alexandria
Амстердам|Amsterdam
Антиб|Antibes
Арколе|Arcole
Асперн|Aspern-Essling
Аустерлиц|Austerlitz
Ауэрштедт|Auerstedt
Аяччо|Ajaccio
БАВАРИЯ|BAVARIA
БАНК ФРАНЦИИ|BANK OF FRANCE
БИТВА ПРИ АУСТЕРЛИЦЕ|BATTLE OF AUSTERLITZ
БИТВА ПРИ ВАТЕРЛОО|BATTLE OF WATERLOO
БИТВА ПРИ ТРАФАЛЬГАРЕ|BATTLE OF TRAFALGAR
БОЛЕЗНИ, ЖАРА, ГОЛОД|DISEASE, HEAT, HUNGER
Байлен|Bailén
Байонна|Bayonne
Бассано|Bassano
Баутцен|Bautzen
Березина|Berezina
Берлин|Berlin
Бородино|Borodino
Бриенн|Brienne
Брюссель|Brussels
Булонь|Boulogne
В ИНДИЮ|TO INDIA
ВАРШАВСКОЕ ГЕРЦОГСТВО|DUCHY OF WARSAW
ВЕЛИКОБРИТАНИЯ|GREAT BRITAIN
ВЕНЕЦИЯ|VENICE
ВЕРСИЯ: МЫШЬЯК|THEORY: ARSENIC
ВРАЧИ: РАК ЖЕЛУДКА|DOCTORS: STOMACH CANCER
Вавр|Wavre
Ваграм|Wagram
Варшава|Warsaw
Ватерлоо|Waterloo
Вашингтон|Washington
Вена|Vienna
Венеция|Venice
Вильна|Vilnius
Витебск|Vitebsk
Витория|Vitoria
ГЕНУЯ|GENOA
ГОЛЛАНДИЯ|HOLLAND
ГРАЖДАНСКИЙ КОДЕКС|THE CIVIL CODE
Гаити|Saint-Domingue (Haiti)
Гамбург|Hamburg
Гебхард фон Блюхер|Gebhard von Blücher
Генуя|Genoa
Герцог Веллингтон|Duke of Wellington
Горацио Нельсон|Horatio Nelson
Гренобль|Grenoble
ДАНИЯ|DENMARK
ДУНАЙ|DANUBE
Донаувёрт|Donauwörth
Дрезден|Dresden
Дувр|Dover
ЕГИПЕТ|EGYPT
Жан Ланн|Jean Lannes
Жозеф Бонапарт|Joseph Bonaparte
Жозефина де Богарне|Joséphine de Beauharnais
ИМПЕРИЯ НАПОЛЕОНА|NAPOLEON'S EMPIRE
ИСПАНИЯ|SPAIN
ИТАЛЬЯНСКАЯ РЕСПУБЛИКА|ITALIAN REPUBLIC
Иоахим Мюрат|Joachim Murat
Йена|Jena
КОНТИНЕНТАЛЬНАЯ БЛОКАДА|THE CONTINENTAL SYSTEM
КОРОЛЕВСТВО ИТАЛИЯ|KINGDOM OF ITALY
КОРСИКА|CORSICA
Кадис|Cádiz
Каир|Cairo
Кастильоне|Castiglione
Кераско|Cherasco
Ковно|Kaunas
ЛА-МАНШ|ENGLISH CHANNEL
ЛИЦЕИ|LYCÉES
ЛУИЗИАНА|LOUISIANA
Лаффре|Laffrey
Лейпциг|Leipzig
Леобен|Leoben
Линьи|Ligny
Лион|Lyon
Лиссабон|Lisbon
Лоди|Lodi
Лондон|London
Луи Дезе|Louis Desaix
Луи Николя Даву|Louis-Nicolas Davout
Люсьен Бонапарт|Lucien Bonaparte
Лютцен|Lützen
Мадрид|Madrid
Майнц|Mainz
Малоярославец|Maloyaroslavets
Мальта|Malta
Мантуя|Mantua
Маренго|Marengo
Мария-Луиза|Marie Louise
Милан|Milan
Мишель Ней|Michel Ney
Мондови|Mondovì
Монмирай|Montmirail
Монтенотте|Montenotte
Москва|Moscow
НЕАПОЛЬ|NAPLES
НИДЕРЛАНДЫ|NETHERLANDS
Наполеон I|Napoleon I
Наполеон Бонапарт|Napoleon Bonaparte
Неаполь|Naples
Ницца|Nice
Новый Орлеан|New Orleans
ОСМАНСКАЯ ИМПЕРИЯ|OTTOMAN EMPIRE
Осер|Auxerre
ПАПСКАЯ ОБЛАСТЬ|PAPAL STATES
ПОГИБЛИ МИЛЛИОНЫ|MILLIONS DEAD
ПОЛОВИНА ЕВРОПЫ|HALF OF EUROPE
ПОЛЬША|POLAND
ПОРТУГАЛИЯ|PORTUGAL
ПОТЕРИ: ≈ 27 000 : ≈ 9 000|LOSSES: ALLIES ≈ 27,000 · FRANCE ≈ 9,000
ПОТЕРЯНО КОРАБЛЕЙ: 22 : 0|SHIPS LOST: FRANCE & SPAIN 22 · BRITAIN 0
ПРЕФЕКТУРЫ|PREFECTURES
ПРУССИЯ|PRUSSIA
ПЬЕМОНТ|PIEDMONT
Париж|Paris
Первый консул Бонапарт|First Consul Bonaparte
Петербург|St. Petersburg
РЕЙНСКИЙ СОЮЗ|CONFEDERATION OF THE RHINE
РОССИЯ|RUSSIA
Риволи|Rivoli
Рим|Rome
Рио|Rio de Janeiro
Розетта|Rosetta
США|UNITED STATES
Савона|Savona
Святая Елена|Saint Helena
Сен-Бернар|Great St Bernard Pass
Смоленск|Smolensk
Тильзит|Tilsit
Трафальгар|Cape Trafalgar
Тулон|Toulon
Турин|Turin
Ульм|Ulm
ФРАНЦИЯ|FRANCE
ФРАНЦУЗСКАЯ ИМПЕРИЯ|FRENCH EMPIRE
Фрежюс|Fréjus
Фридланд|Friedland
ЦИЗАЛЬПИНСКАЯ РЕСПУБЛИКА|CISALPINE REPUBLIC
ШВЕЙЦАРИЯ|SWITZERLAND
ШВЕЦИЯ|SWEDEN
Шарлеруа|Charleroi
Эйлау|Eylau
Эль-Ариш|El Arish
Эльба|Elba
Эммануэль Груши|Emmanuel de Grouchy
Яффа|Jaffa
≈ 1 000 ЧЕЛОВЕК|≈ 1,000 MEN
≈ 1 900 КМ ДО АФРИКИ|≈ 1,900 KM TO AFRICA
≈ 169 СМ|≈ 169 CM (5 FT 7)
≈ 300 000 СОЛДАТ|≈ 300,000 SOLDIERS
≈ 35 000 СОЛДАТ|≈ 35,000 SOLDIERS
≈ 400 КМ|≈ 400 KM
≈ 60 СРАЖЕНИЙ|≈ 60 BATTLES
≈ 700 КМ ЗА 5–6 НЕДЕЛЬ|≈ 700 KM IN 5–6 WEEKS
≈ 80 000 000 ЧЕЛОВЕК|≈ 80,000,000 PEOPLE""".splitlines())


def tr(text):
    if not text:
        return text
    if text in EN:
        return re.sub(r"(?<=\d) (?=\d{3}(?!\d))", ",", EN[text])
    if re.search("[А-Яа-яЁё]", text):
        raise SystemExit("нет перевода надписи: %r" % text)
    return re.sub(r"(?<=\d) (?=\d{3}(?!\d))", ",", text)
