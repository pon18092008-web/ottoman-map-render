"""Надписи на экране — по-английски (озвучка остаётся русской).
tr(text): точный перевод из словаря; без кириллицы — как есть (годы, даты)."""
import re

EN = {
    # подписи-факты
    "12 АЛТАРЕЙ": "12 ALTARS", "120 000 ТАЛАНТОВ": "120,000 TALENTS", "13 ДНЕЙ": "13 DAYS", "3 ДНЯ": "3 DAYS", "30 000 В РАБСТВО": "30,000 ENSLAVED",
    "300 ДОБРОВОЛЬЦЕВ": "300 VOLUNTEERS", "60 ДНЕЙ": "60 DAYS", "70 ДНЕЙ ДОЖДЯ": "70 DAYS OF RAIN", "80 СВАДЕБ": "80 WEDDINGS",
    "> 1 000 ТОНН": "> 1,000 TONNES", "> 10 ДНЕЙ БОЛЕЗНИ": "> 10 DAYS OF ILLNESS", "> 5 000 000 КМ²": "> 5,000,000 KM²", "АОРН ВЗЯТ": "AORNOS TAKEN",
    "ВЕРСИЯ 1: ЯД": "THEORY 1: POISON", "ВЕРСИЯ 2: МАЛЯРИЯ ИЛИ ТИФ": "THEORY 2: MALARIA OR TYPHOID", "ГЕТАЙРЫ": "COMPANION CAVALRY",
    "ЕДА: ≈ 30 ДНЕЙ": "FOOD: ≈ 30 DAYS", "САРИССА ≈ 5–6 М": "SARISSA ≈ 5–6 M", "≈ 32 000 КМ": "≈ 32,000 KM", "≈ 40 000 ВОИНОВ": "≈ 40,000 MEN",
    "† ≈ 6 000": "† ≈ 6,000", "† > 2 000": "† > 2,000", "ЗАВОЕВАНИЯ АЛЕКСАНДРА": "THE CONQUESTS OF ALEXANDER", "ЭЛЛИНИЗМ": "THE HELLENISTIC AGE",
    "БИТВА НА ГИДАСПЕ": "BATTLE OF THE HYDASPES", "БИТВА ПРИ ГАВГАМЕЛАХ": "BATTLE OF GAUGAMELA", "БИТВА ПРИ ГРАНИКЕ": "BATTLE OF THE GRANICUS",
    "БИТВА ПРИ ИССЕ": "BATTLE OF ISSUS", "ОСАДА ТИРА": "SIEGE OF TYRE",
    # регионы и страны
    "АРАХОСИЯ": "ARACHOSIA", "АФГАНИСТАН": "AFGHANISTAN", "БАКТРИЯ": "BACTRIA", "ВАВИЛОНИЯ": "BABYLONIA", "ГЕДРОСИЯ": "GEDROSIA", "ГЕЛЛЕСПОНТ": "HELLESPONT",
    "ГИНДУКУШ": "HINDU KUSH", "ГРЕЦИЯ": "GREECE", "ДУНАЙ": "DANUBE", "ЕВФРАТ": "EUPHRATES", "ЕГИПЕТ": "EGYPT", "ИРАК": "IRAQ", "ИРАН": "IRAN",
    "КАСПИЙСКОЕ МОРЕ": "CASPIAN SEA", "ЛИДИЯ": "LYDIA", "МИДИЯ": "MEDIA", "ОКС": "OXUS", "ПАКИСТАН": "PAKISTAN", "ПЕРСИДА": "PERSIS", "СИРИЯ": "SYRIA",
    "СОГДИАНА": "SOGDIANA", "ТИГР": "TIGRIS", "ТУРЦИЯ": "TURKEY", "ФЕССАЛИЯ": "THESSALY",
    "АНТИГОН": "ANTIGONUS", "АРМЕНИЯ": "ARMENIA", "АТРОПАТЕНА": "ATROPATENE", "ГРЕЧЕСКИЕ ГОРОДА": "GREEK CITIES", "ДЕРЖАВА АЛЕКСАНДРА": "ALEXANDER'S EMPIRE",
    "ДЕРЖАВА БЕССА": "BESSUS", "ДЕРЖАВА МАУРЬЕВ": "MAURYAN EMPIRE", "ДЕРЖАВА НАНДОВ": "NANDA EMPIRE", "ДЕРЖАВА СЕЛЕВКА": "SELEUCID EMPIRE",
    "ЕГИПЕТ ПТОЛЕМЕЯ": "PTOLEMAIC EGYPT", "ИЛЛИРИЙЦЫ": "ILLYRIANS", "ИНДИЙСКИЕ ЦАРСТВА": "INDIAN KINGDOMS", "КАППАДОКИЯ": "CAPPADOCIA", "КАРФАГЕН": "CARTHAGE",
    "КАССАНДР": "CASSANDER", "ЛИСИМАХ": "LYSIMACHUS", "МАКЕДОНИЯ": "MACEDON", "ПЕРСИДСКАЯ ДЕРЖАВА": "PERSIAN EMPIRE", "РИМ": "ROME", "РИМСКАЯ ДЕРЖАВА": "ROMAN EMPIRE",
    "СПАРТА": "SPARTA", "ФРАКИЯ": "THRACE", "ЭПИР": "EPIRUS",
    # имена
    "Александр Македонский": "Alexander the Great", "Аристотель": "Aristotle", "Дарий III": "Darius III", "Пор": "Porus", "Птолемей I": "Ptolemy I",
    "Роксана": "Roxana", "Филипп II": "Philip II",
    # города
    "Александрия": "Alexandria", "Александрия Дальняя": "Alexandria Eschate", "Антиохия": "Antioch", "Аорн": "Aornos", "Арад": "Aradus", "Арбела": "Arbela", "Афины": "Athens",
    "Бактры": "Bactra", "Букефала": "Bucephala", "Библ": "Byblos", "Вавилон": "Babylon", "Гавгамелы": "Gaugamela", "Газа": "Gaza", "Галикарнас": "Halicarnassus", "Гекатомпил": "Hecatompylos",
    "Герат": "Alexandria Ariana (Herat)", "Гидасп": "Hydaspes", "Гифасис": "Hyphasis", "Гордий": "Gordium", "Граник": "Granicus", "Дамаск": "Damascus", "Ипс": "Ipsus", "Исс": "Issus",
    "Кандагар": "Alexandria Arachosia (Kandahar)", "Карфаген": "Carthage", "Коринф": "Corinth", "Маллы": "Malli", "Мараканда": "Maracanda (Samarkand)", "Массага": "Massaga",
    "Мегалополь": "Megalopolis", "Мемфис": "Memphis", "Миеза": "Mieza", "Милет": "Miletus", "Митилена": "Mytilene", "Опис": "Opis", "Пангей": "Mt. Pangaion", "Патала": "Patala",
    "Паталипутра": "Pataliputra", "Пелион": "Pelion", "Пелла": "Pella", "Перга": "Perga", "Персеполь": "Persepolis", "Персидские ворота": "Persian Gates", "Пура": "Pura", "Рим": "Rome",
    "Сарды": "Sardis", "Сест": "Sestos", "Сива": "Siwa", "Сидон": "Sidon", "Согдийская скала": "Sogdian Rock", "Спарта": "Sparta", "Сузы": "Susa", "Таксила": "Taxila", "Тарс": "Tarsus",
    "Тир": "Tyre", "Троя": "Troy", "Фаселида": "Phaselis", "Фивы": "Thebes", "Фрада": "Phrada", "Херонея": "Chaeronea", "Эги": "Aegae", "Экбатаны": "Ecbatana", "Эфес": "Ephesus",
}


def tr(text):
    if not text:
        return text
    if text in EN:
        return EN[text]
    if re.search("[А-Яа-яЁё]", text):
        raise SystemExit("нет перевода надписи: %r" % text)
    return text
