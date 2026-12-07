"""Надписи на экране — по-английски (озвучка остаётся русской).
tr(text): точный перевод из словаря; без кириллицы — как есть (годы, даты)."""
import re

EN = {
    # подписи-факты
    "1299 – 1922: 623 ГОДА": "1299 – 1922: 623 YEARS", "1360-е": "1360s", "1390-е": "1390s",
    "15–20 МЛН ЧЕЛОВЕК": "15–20 MILLION PEOPLE", "16 ЛЕТ ВОЙНЫ": "16 YEARS OF WAR", "2 ЧАСА": "2 HOURS",
    "21 ГОД": "21 YEARS", "30+ ГОСУДАРСТВ": "30+ COUNTRIES", "36 СУЛТАНОВ · 6 ВЕКОВ": "36 SULTANS · 6 CENTURIES",
    "4 МЕСЯЦА": "4 MONTHS", "400 ШАТРОВ": "400 TENTS", "46 ЛЕТ": "46 YEARS", "60 БЫКОВ": "60 OXEN",
    "7 ВЕЛИКИХ ВИЗИРЕЙ КАЗНЕНО": "7 GRAND VIZIERS EXECUTED", "7 НЕДЕЛЬ": "7 WEEKS", "8 ЛЕТ": "8 YEARS",
    "9 МЕСЯЦЕВ": "9 MONTHS", "> 300 ЗДАНИЙ": "300+ BUILDINGS", "> 500 КГ": "> 500 KG",
    "≈ 7 000": "≈ 7,000", "≈ 150 000": "≈ 150,000", "≈ 15 000": "≈ 15,000",
    "≈ 20 000 ВСАДНИКОВ": "≈ 20,000 HORSEMEN", "≈ 5 000 000 КМ²": "≈ 5,000,000 KM²", "≈ 500 ЛЕТ": "≈ 500 YEARS",
    "≈ 70 КОРАБЛЕЙ": "≈ 70 SHIPS",
    "«БЛАГОДЕТЕЛЬНОЕ ПРОИСШЕСТВИЕ»": "“THE AUSPICIOUS INCIDENT”",
    "«БОЛЬНОЙ ЧЕЛОВЕК ЕВРОПЫ»": "“THE SICK MAN OF EUROPE”", "«ЖЕНСКИЙ СУЛТАНАТ»": "“SULTANATE OF WOMEN”",
    "«ЗАБРАВ КИПР, МЫ ОТРУБИЛИ ВАМ РУКУ…»": "“BY TAKING CYPRUS WE CUT OFF YOUR ARM…”", "«КЛЕТКА»": "THE “CAGE”",
    "АТАТЮРК — «ОТЕЦ ТУРОК»": "ATATÜRK — “FATHER OF THE TURKS”", "БАНКРОТСТВО": "BANKRUPTCY",
    "ВЕЛИКИЙ ВИЗИРЬ": "GRAND VIZIER", "ГЕНОЦИД АРМЯН": "ARMENIAN GENOCIDE", "ГУТЕНБЕРГ: ≈ 1450": "GUTENBERG: ≈ 1450",
    "ДЕВШИРМЕ — «СБОР МАЛЬЧИКОВ»": "DEVSHIRME — “THE GATHERING OF BOYS”",
    "ЙЫЛДЫРЫМ — «МОЛНИЯ»": "YILDIRIM — “THE THUNDERBOLT”",
    "КАЙСЕР-И РУМ — «ЦЕЗАРЬ РИМА»": "KAYSER-I RUM — “CAESAR OF ROME”",
    "КАНУНИ — «ЗАКОНОДАТЕЛЬ»": "KANUNI — “THE LAWGIVER”", "КОНСТИТУЦИЯ": "CONSTITUTION",
    "ЛОЗАННСКИЙ МИР": "TREATY OF LAUSANNE", "ПЕРВАЯ БАЛКАНСКАЯ ВОЙНА": "FIRST BALKAN WAR",
    "ПЕРВАЯ ТИПОГРАФИЯ": "FIRST PRINTING PRESS",
    "ПРОЛИВЫ — ПОД МЕЖДУНАРОДНЫМ КОНТРОЛЕМ": "THE STRAITS UNDER INTERNATIONAL CONTROL",
    "СЕВРСКИЙ МИР": "TREATY OF SÈVRES", "СЕГОДНЯ": "TODAY", "СИПАХИ": "SIPAHIS",
    "СОГЛАШЕНИЕ САЙКСА — ПИКО": "SYKES–PICOT AGREEMENT", "СУЛТАН": "SULTAN", "СУЛТАНАТ УПРАЗДНЁН": "SULTANATE ABOLISHED",
    "СЫН ПАСТУХА → ВЕЛИКИЙ ВИЗИРЬ": "SHEPHERD'S SON → GRAND VIZIER",
    "ТАНЗИМАТ — «УПОРЯДОЧЕНИЕ»": "TANZIMAT — “REORGANIZATION”", "ТУРЕЦКАЯ РЕСПУБЛИКА": "REPUBLIC OF TURKEY",
    "ФАТИХ — «ЗАВОЕВАТЕЛЬ»": "FATIH — “THE CONQUEROR”", "ЭПОХА ТЮЛЬПАНОВ": "TULIP ERA",
    "ЯНЫЧАРЫ — «НОВОЕ ВОЙСКО»": "JANISSARIES — “NEW ARMY”",
    # регионы, моря, общины, бейлики
    "АЗИЯ": "ASIA", "АФРИКА": "AFRICA", "ЕВРОПА": "EUROPE", "АНАТОЛИЯ": "ANATOLIA", "ЧЁРНОЕ МОРЕ": "BLACK SEA",
    "СРЕДИЗЕМНОЕ МОРЕ": "MEDITERRANEAN SEA", "МРАМОРНОЕ МОРЕ": "SEA OF MARMARA", "ДАРДАНЕЛЛЫ": "DARDANELLES",
    "ЗОЛОТОЙ РОГ": "GOLDEN HORN", "ПРАВОСЛАВНЫЕ": "ORTHODOX", "АРМЯНЕ": "ARMENIANS", "ЕВРЕИ": "JEWS",
    "МУСУЛЬМАНЕ": "MUSLIMS", "АЙДЫН": "AYDIN", "ГЕРМИЯН": "GERMIYAN", "ДЖАНДАР": "CANDAR", "КАРАМАН": "KARAMAN",
    "КАРЕСИ": "KARESI", "МЕНТЕШЕ": "MENTESHE", "САРУХАН": "SARUHAN", "ХАМИД": "HAMID",
    "ВЕНГРИЯ": "HUNGARY", "ЙЕМЕН": "YEMEN", "АЛЖИР": "ALGERIA", "ИРАК": "IRAQ",
    # государства
    "ОСМАНСКАЯ ИМПЕРИЯ": "OTTOMAN EMPIRE", "ОСМАНСКИЙ БЕЙЛИК": "OTTOMAN BEYLIK", "ТУРЦИЯ": "TURKEY",
    "ВИЗАНТИЯ": "BYZANTIUM", "ТРАПЕЗУНД": "TREBIZOND", "СЕЛЬДЖУКИ": "SELJUKS", "МАМЛЮКСКИЙ СУЛТАНАТ": "MAMLUK SULTANATE",
    "ДЕРЖАВА ТИМУРА": "TIMURID EMPIRE", "ПЕРСИЯ": "PERSIA", "ГАБСБУРГИ": "HABSBURG MONARCHY",
    "АВСТРО-ВЕНГРИЯ": "AUSTRIA-HUNGARY", "СЕРБИЯ": "SERBIA", "БОЛГАРИЯ": "BULGARIA", "ВАЛАХИЯ": "WALLACHIA",
    "МОЛДАВИЯ": "MOLDAVIA", "РУМЫНИЯ": "ROMANIA", "ВЕНЕЦИЯ": "VENICE", "ГРЕЦИЯ": "GREECE",
    "КРЫМСКОЕ ХАНСТВО": "CRIMEAN KHANATE", "ПОЛЬША": "POLAND", "ЕГИПЕТ": "EGYPT", "ТРАНСИЛЬВАНИЯ": "TRANSYLVANIA",
    "ФРАНЦУЗСКИЙ АЛЖИР": "FRENCH ALGERIA", "ИТАЛЬЯНСКАЯ ЛИВИЯ": "ITALIAN LIBYA", "БРИТАНСКИЙ МАНДАТ": "BRITISH MANDATE",
    "ФРАНЦУЗСКИЙ МАНДАТ": "FRENCH MANDATE", "ХИДЖАЗ": "HEJAZ", "АРМЕНИЯ": "ARMENIA", "АЛБАНИЯ": "ALBANIA",
    "ЧЕРНОГОРИЯ": "MONTENEGRO", "ГЕРМАНИЯ": "GERMANY", "РОССИЙСКАЯ ИМПЕРИЯ": "RUSSIAN EMPIRE",
    # имена на портретах
    "Осман I": "Osman I", "Баязид I Молния": "Bayezid I the Thunderbolt", "Тимур (Тамерлан)": "Timur (Tamerlane)",
    "Мехмед II Завоеватель": "Mehmed II the Conqueror", "Селим I Грозный": "Selim I the Grim",
    "Сулейман Великолепный": "Suleiman the Magnificent", "Хайреддин Барбаросса": "Hayreddin Barbarossa",
    "Ян III Собеский": "John III Sobieski", "Мухаммед Али": "Muhammad Ali", "Абдул-Хамид II": "Abdul Hamid II",
    "Мустафа Кемаль": "Mustafa Kemal",
    # города и места
    "Акаба": "Aqaba", "Александрия": "Alexandria", "Алеппо": "Aleppo", "Алжир": "Algiers", "Анкара": "Ankara",
    "Афины": "Athens", "Багдад": "Baghdad", "Басра": "Basra", "Бахчисарай": "Bakhchysarai", "Бейрут": "Beirut",
    "Белград": "Belgrade", "Берлин": "Berlin", "Буда": "Buda", "Бурса": "Bursa", "Бухарест": "Bucharest",
    "Варна": "Varna", "Вена": "Vienna", "Венеция": "Venice", "Галлиполи": "Gallipoli", "Дамаск": "Damascus",
    "Диу": "Diu", "Иерусалим": "Jerusalem", "Каир": "Cairo", "Кандия": "Candia", "Карловиц": "Karlowitz",
    "Константинополь": "Constantinople", "Конья": "Konya", "Косово поле": "Kosovo Field", "Кут": "Kut",
    "Лепанто": "Lepanto", "Мадрид": "Madrid", "Мальта": "Malta", "Мардж-Дабик": "Marj Dabiq", "Медина": "Medina",
    "Мекка": "Mecca", "Мохач": "Mohács", "Наварин": "Navarino", "Никея": "Nicaea", "Никомедия": "Nicomedia",
    "Никополь": "Nicopolis", "Никосия": "Nicosia", "Отранто": "Otranto", "Превеза": "Preveza", "Рим": "Rome",
    "Родос": "Rhodes", "Румелихисар": "Rumelihisarı", "Сакарья": "Sakarya", "Салоники": "Thessaloniki",
    "Сараево": "Sarajevo", "Сигетвар": "Szigetvár", "Смирна": "Smyrna", "София": "Sofia", "Стамбул": "Istanbul",
    "Суэц": "Suez", "Сёгют": "Söğüt", "Тебриз": "Tabriz", "Трапезунд": "Trebizond", "Триполи": "Tripoli",
    "Тулон": "Toulon", "Тунис": "Tunis", "Чалдыран": "Chaldiran", "Эдирне": "Edirne",
}


def tr(text):
    if not text:
        return text
    if text in EN:
        return EN[text]
    if re.search("[А-Яа-яЁё]", text):
        raise SystemExit("нет перевода надписи: %r" % text)
    return text
