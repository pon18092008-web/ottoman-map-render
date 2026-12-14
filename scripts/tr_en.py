"""Надписи на экране — по-английски (озвучка остаётся русской).
tr(text): точный перевод из словаря; без кириллицы — как есть (годы, даты)."""
import re

EN = {
    # подписи-факты
    "132 МЛРД МАРОК": "132 BILLION MARKS", "25 ГОСУДАРСТВ": "25 STATES", "29 ЛЕТ": "AGED 29", "3 ЛЕГИОНА": "3 LEGIONS",
    "39 ГОСУДАРСТВ": "39 STATES", "41 → 65 МЛН": "41 → 65 MILLION", "47 ЛЕТ": "47 YEARS", "7 КУРФЮРСТОВ": "7 PRINCE-ELECTORS",
    "7 НЕДЕЛЬ": "7 WEEKS", "95 ТЕЗИСОВ": "95 THESES", "> 1000 ЛЕТ": "> 1,000 YEARS", "> 4 МЕСЯЦЕВ": "> 4 MONTHS",
    "> 500 КМ": "> 500 KM", "«АРМИЯ СО СТРАНОЙ»": "“AN ARMY WITH A STATE”", "«БИТВА НАРОДОВ»": "“BATTLE OF THE NATIONS”",
    "«ВАР, ВЕРНИ ЛЕГИОНЫ!»": "“VARUS, GIVE ME BACK MY LEGIONS!”", "«ВЕЛИКИЙ»": "“THE GREAT”",
    "«ЖЕЛЕЗОМ И КРОВЬЮ»": "“BLOOD AND IRON”", "«МЕСТО ПОД СОЛНЦЕМ»": "“A PLACE IN THE SUN”",
    "«НАСЫТИВШАЯСЯ ДЕРЖАВА»": "“A SATIATED POWER”", "«ПЕСОЧНИЦА ИМПЕРИИ»": "“THE SANDBOX OF THE EMPIRE”",
    "«ЧЬЯ ВЛАСТЬ, ТОГО И ВЕРА»": "“CUIUS REGIO, EIUS RELIGIO”", "АНТАНТА": "ENTENTE", "БЕЗ ТАМОЖЕН": "NO CUSTOMS BORDERS",
    "БИБЛИЯ НА НЕМЕЦКОМ": "THE BIBLE IN GERMAN", "ВЫБОРНАЯ МОНАРХИЯ": "ELECTIVE MONARCHY", "ГЕНОЦИД": "GENOCIDE",
    "ГЕРЕРО · НАМА": "HERERO · NAMA", "ГОЛОД": "STARVATION", "ГОЛОД · ЧУМА": "FAMINE · PLAGUE",
    "ДО 80 % ГЕРЕРО · ≈ 50 % НАМА": "UP TO 80 % OF HERERO · ≈ 50 % OF NAMA", "ЗОЛОТАЯ БУЛЛА": "GOLDEN BULL",
    "ИГОЛЬЧАТОЕ РУЖЬЁ": "NEEDLE GUN", "ИНДУЛЬГЕНЦИИ": "INDULGENCES", "КАТОЛИКИ": "CATHOLICS", "КРУПП": "KRUPP",
    "ОБЩИЙ ЯЗЫК": "A COMMON LANGUAGE", "ПЕРВЫЙ СРЕДИ КОРОЛЕЙ": "FIRST AMONG KINGS",
    "ПРОМЫШЛЕННЫЙ ПЕРЕВОРОТ": "INDUSTRIAL REVOLUTION", "ПРОТЕСТАНТЫ": "PROTESTANTS", "РЕФОРМЫ": "REFORMS",
    "СЕГОДНЯ": "TODAY", "СТАЛЬ: DE > GB": "STEEL: DE > GB", "СТРАХОВАНИЕ РАБОЧИХ": "WORKERS' INSURANCE",
    "СУВЕРЕНИТЕТ КНЯЗЕЙ": "SOVEREIGN PRINCES", "ХИМИЯ · ЭЛЕКТРОТЕХНИКА": "CHEMISTRY · ELECTRICAL ENGINEERING",
    "№ 1 В ЕВРОПЕ": "No. 1 IN EUROPE", "≈ 2 600 000 КМ²": "≈ 2,600,000 KM²", "≈ 200 ГОРОДОВ": "≈ 200 TOWNS",
    "≈ 4 500": "≈ 4,500", "826 000 → 1 900 000": "826,000 → 1,900,000", "25 000 → 5 000": "25,000 → 5,000",
    "≈ 700 000": "≈ 700,000", "57 000": "57,000", "100 000": "100,000", "≈ 500 000": "≈ 500,000",
    "> 100 000": "> 100,000", "≈ 2 000 000": "≈ 2,000,000", "5 000 000 000 FR": "5,000,000,000 FRANCS",
    "≈ 80 000": "≈ 80,000", "× 1,5": "× 1.5",
    # регионы, реки, племена
    "БУРГУНДИЯ": "BURGUNDY", "ГЕРМАНИЯ": "GERMANY", "ГЕРМАНЦЫ": "GERMANIC TRIBES", "ДУНАЙ": "DANUBE", "ЛОТАРИНГИЯ": "LORRAINE",
    "МАРКОМАНЫ": "MARCOMANNI", "ПРУССЫ": "OLD PRUSSIANS", "РЕЙН": "RHINE", "САКСОНИЯ": "SAXONY", "СВЕВЫ": "SUEBI",
    "СЛАВЯНЕ": "SLAVS", "ФРАНКОНИЯ": "FRANCONIA", "ФРИЗЫ": "FRISII", "ХАТТЫ": "CHATTI", "ХЕРУСКИ": "CHERUSCI",
    "ЧЕХИЯ": "BOHEMIA", "ШВАБИЯ": "SWABIA", "ЭБРО": "EBRO", "ЭЛЬБА": "ELBE", "ИТАЛИЯ": "ITALY", "БАВАРИЯ": "BAVARIA",
    # государства
    "АВСТРИЯ": "AUSTRIA", "АВСТРО-ВЕНГРИЯ": "AUSTRIA-HUNGARY", "АНГЛИЯ": "ENGLAND", "БАДЕН": "BADEN", "БЕЛЬГИЯ": "BELGIUM",
    "БРАНДЕНБУРГ": "BRANDENBURG", "ВАРШАВСКОЕ ГЕРЦОГСТВО": "DUCHY OF WARSAW", "ВЕЛИКОБРИТАНИЯ": "GREAT BRITAIN",
    "ВЕНГРИЯ": "HUNGARY", "ВОСТОЧНАЯ РИМСКАЯ ИМПЕРИЯ": "EASTERN ROMAN EMPIRE", "ВОСТОЧНАЯ ФРАНКИЯ": "EAST FRANCIA",
    "ВЮРТЕМБЕРГ": "WÜRTTEMBERG", "ГАННОВЕР": "HANOVER", "ГДР": "EAST GERMANY", "ГЕРМАНСКАЯ ИМПЕРИЯ": "GERMAN EMPIRE",
    "ДАНИЯ": "DENMARK", "ДЕРЖАВА КАРОЛИНГОВ": "CAROLINGIAN EMPIRE", "ЗАПАДНАЯ ФРАНКИЯ": "WEST FRANCIA", "ИСПАНИЯ": "SPAIN",
    "НИДЕРЛАНДЫ": "NETHERLANDS", "ОСМАНСКАЯ ИМПЕРИЯ": "OTTOMAN EMPIRE", "ПОЛЬША": "POLAND", "ПРУССИЯ": "PRUSSIA",
    "РИМСКАЯ ИМПЕРИЯ": "ROMAN EMPIRE", "РОССИЯ": "RUSSIA", "СВЯЩЕННАЯ РИМСКАЯ ИМПЕРИЯ": "HOLY ROMAN EMPIRE",
    "СРЕДНЯЯ ФРАНКИЯ": "MIDDLE FRANCIA", "ТЕВТОНСКИЙ ОРДЕН": "TEUTONIC ORDER", "ФРАНКИ": "FRANKS", "ФРАНЦИЯ": "FRANCE",
    "ФРГ": "WEST GERMANY", "ШВЕЙЦАРИЯ": "SWITZERLAND", "ШВЕЦИЯ": "SWEDEN",
    # имена на портретах
    "Арминий": "Arminius", "Вильгельм I": "Wilhelm I", "Вильгельм II": "Wilhelm II", "Гебхард фон Блюхер": "Gebhard von Blücher",
    "Карл Великий": "Charlemagne", "Мартин Лютер": "Martin Luther", "Наполеон III": "Napoleon III",
    "Наполеон Бонапарт": "Napoleon Bonaparte", "Отто фон Бисмарк": "Otto von Bismarck", "Оттон I": "Otto I",
    "Пауль фон Гинденбург": "Paul von Hindenburg", "Фридрих II Великий": "Frederick the Great",
    "Фридрих Барбаросса": "Frederick Barbarossa", "Фридрих Вильгельм": "Frederick William, the Great Elector",
    "Фридрих Вильгельм I": "Frederick William I",
    # города и места
    "Апиа": "Apia", "Аугсбург": "Augsburg", "Ахен": "Aachen", "Берлин": "Berlin", "Бонн": "Bonn", "Бремен": "Bremen",
    "Бреслау": "Breslau", "Брест-Литовск": "Brest-Litovsk", "Брюссель": "Brussels", "Варшава": "Warsaw",
    "Ватерберг": "Waterberg", "Ватерлоо": "Waterloo", "Вашингтон": "Washington", "Вена": "Vienna", "Верден": "Verdun",
    "Версаль": "Versailles", "Виндхук": "Windhoek", "Виттенберг": "Wittenberg", "Гамбург": "Hamburg", "Ганновер": "Hanover",
    "Гейдельберг": "Heidelberg", "Данциг": "Danzig", "Дар-эс-Салам": "Dar es Salaam", "Дортмунд": "Dortmund",
    "Дрезден": "Dresden", "Дуала": "Douala", "Дуйсбург": "Duisburg", "Йена": "Jena", "Кассель": "Kassel", "Киль": "Kiel",
    "Кифхойзер": "Kyffhäuser", "Компьень": "Compiègne", "Копенгаген": "Copenhagen", "Кунерсдорф": "Kunersdorf",
    "Кёльн": "Cologne", "Кёниггрец": "Königgrätz", "Кёнигсберг": "Königsberg", "Леверкузен": "Leverkusen",
    "Лейпциг": "Leipzig", "Ломе": "Lomé", "Лондон": "London", "Льеж": "Liège", "Любек": "Lübeck", "Магдебург": "Magdeburg",
    "Майнц": "Mainz", "Мариенбург": "Marienburg", "Мемель": "Memel", "Мец": "Metz", "Милан": "Milan", "Мольвиц": "Mollwitz",
    "Мюнстер": "Münster", "Мюнхен": "Munich", "Новгород": "Novgorod", "Нюрнберг": "Nuremberg", "Оснабрюк": "Osnabrück",
    "Павия": "Pavia", "Париж": "Paris", "Прага": "Prague", "Рабаул": "Rabaul", "Равенна": "Ravenna", "Рим": "Rome",
    "Салеф": "Saleph River", "Сараево": "Sarajevo", "Седан": "Sedan", "Сомма": "Somme", "Страсбург": "Strasbourg",
    "Танненберг": "Tannenberg", "Тевтобургский лес": "Teutoburg Forest", "Тильзит": "Tilsit", "Трир": "Trier",
    "Ферден": "Verden", "Франкфурт": "Frankfurt", "Фюрт": "Fürth", "Циндао": "Tsingtao", "Шлезвиг": "Schleswig",
    "Штеттин": "Stettin", "Штутгарт": "Stuttgart", "Эмс": "Bad Ems", "Эссен": "Essen",
}


def tr(text):
    if not text:
        return text
    if text in EN:
        return EN[text]
    if re.search("[А-Яа-яЁё]", text):
        raise SystemExit("нет перевода надписи: %r" % text)
    return text
