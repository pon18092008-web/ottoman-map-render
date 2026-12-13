"""Надписи на экране — по-английски (озвучка остаётся русской).
tr(text): точный перевод из словаря; без кириллицы — как есть (годы, даты)."""
import re

EN = {
    # подписи-факты
    "1 ИЗ 12": "1 IN 12", "15 ЛЕТ": "15 YEARS", "18 И 17 ЛЕТ": "AGED 18 AND 17", "19 ЛЕТ": "AGED 19",
    "20 СТРАН": "20 COUNTRIES", "80 ЛЕТ": "80 YEARS", "< 4 МЕСЯЦЕВ": "< 4 MONTHS",
    "> 50 % СЕРЕБРА МИРА": "> 50 % OF THE WORLD'S SILVER", "«ЗОЛОТОЙ ВЕК»": "“THE GOLDEN AGE”",
    "«ИНДЕЙЦЫ»": "“INDIANS”", "«КАТАСТРОФА»": "“THE DISASTER”", "«КАТОЛИЧЕСКИЕ КОРОЛИ»": "“THE CATHOLIC MONARCHS”",
    "«НАД НЕЙ НЕ ЗАХОДИТ СОЛНЦЕ»": "“THE EMPIRE ON WHICH THE SUN NEVER SETS”", "«НОЧЬ ПЕЧАЛИ»": "“LA NOCHE TRISTE”",
    "«ОКОЛДОВАННЫЙ»": "“THE BEWITCHED”", "«ПОКОЛЕНИЕ 98-ГО ГОДА»": "“THE GENERATION OF ’98”",
    "«РЕВОЛЮЦИЯ ЦЕН»": "“THE PRICE REVOLUTION”", "БАНКРОТСТВО": "BANKRUPTCY", "БАНКРОТСТВО × 4": "BANKRUPTCY × 4",
    "ГОЛОД": "STARVATION", "ЖОЗЕФ БОНАПАРТ": "JOSEPH BONAPARTE", "ИНКВИЗИЦИЯ": "THE INQUISITION",
    "КОЛУМБ: ≈ 4 500 КМ ДО ЯПОНИИ": "COLUMBUS: ≈ 4,500 KM TO JAPAN", "НА ДЕЛЕ: ≈ 19 000 КМ": "IN REALITY: ≈ 19,000 KM",
    "КРЕОЛЫ": "CRIOLLOS", "ЛАГЕРЯ": "CAMPS", "МАЛИНЧЕ — ПЕРЕВОДЧИЦА": "MALINCHE — INTERPRETER", "МИТА": "MITA",
    "МЮНСТЕРСКИЙ МИР": "PEACE OF MÜNSTER", "ОСПА": "SMALLPOX", "ПАРИЖСКИЙ МИР": "TREATY OF PARIS",
    "ПЕСО — «ВОСЬМЁРКА»": "PESO — “PIECE OF EIGHT”", "ПИРЕНЕЙСКИЙ МИР": "TREATY OF THE PYRENEES",
    "ПРОТЕСТАНТЫ": "PROTESTANTS", "РЕКОНКИСТА: 722 – 1492": "RECONQUISTA: 722 – 1492", "РЕФОРМАЦИЯ": "REFORMATION",
    "САХАР · ТАБАК": "SUGAR · TOBACCO", "СЕРВАНТЕС": "CERVANTES", "СЕРРО-РИКО": "CERRO RICO", "ТЕРЦИИ": "TERCIOS",
    "ФАВОРИТЫ": "ROYAL FAVOURITES", "ФРАНЦИЯ + ИСПАНИЯ?": "FRANCE + SPAIN?", "ЭЛЬДОРАДО?": "EL DORADO?",
    "СЕГОДНЯ": "TODAY", "≈ 13 000 000 КМ²": "≈ 13,000,000 KM²", "≈ 130 КОРАБЛЕЙ": "≈ 130 SHIPS",
    "≈ 3 МЕСЯЦА": "≈ 3 MONTHS", "≈ 4 000 КМ": "≈ 4,000 KM", "≈ 500 · 16 ЛОШАДЕЙ": "≈ 500 · 16 HORSES",
    "≈ 70 ДНЕЙ": "≈ 70 DAYS", "≈ ПОЛОВИНА": "≈ HALF", "≈ 200 000": "≈ 200,000", "≈ 160 000": "≈ 160,000",
    "≈ 300 000": "≈ 300,000", "≈ 500 000 000": "≈ 500,000,000",
    # регионы, моря
    "АЗИЯ": "ASIA", "АФРИКА": "AFRICA", "ЕВРОПА": "EUROPE", "АМЕРИКА": "AMERICA", "ИНДИЯ": "INDIA", "КИТАЙ": "CHINA",
    "СЕВЕРНАЯ АМЕРИКА": "NORTH AMERICA", "КАРИБСКОЕ МОРЕ": "CARIBBEAN SEA", "ТИХИЙ ОКЕАН": "PACIFIC OCEAN",
    "КАРОЛИНСКИЕ ОСТРОВА": "CAROLINE ISLANDS", "МАРИАНСКИЕ ОСТРОВА": "MARIANA ISLANDS",
    "← ИСПАНИИ": "← TO SPAIN", "ПОРТУГАЛИИ →": "TO PORTUGAL →", "НОВАЯ ГРАНАДА": "NEW GRANADA",
    "РИО-ДЕ-ЛА-ПЛАТА": "RÍO DE LA PLATA",
    # государства
    "ИСПАНСКАЯ ИМПЕРИЯ": "SPANISH EMPIRE", "ИСПАНИЯ": "SPAIN", "КАСТИЛИЯ": "CASTILE", "АРАГОН": "ARAGON",
    "ЛЕОН": "LEÓN", "НАВАРРА": "NAVARRE", "АСТУРИЯ": "ASTURIAS", "ПОРТУГАЛИЯ": "PORTUGAL",
    "КОРОЛЕВСТВО ВЕСТГОТОВ": "VISIGOTHIC KINGDOM", "ХАЛИФАТ ОМЕЙЯДОВ": "UMAYYAD CALIPHATE", "АЛЬ-АНДАЛУС": "AL-ANDALUS",
    "АЛЬМОХАДЫ": "ALMOHADS", "ГРАНАДСКИЙ ЭМИРАТ": "EMIRATE OF GRANADA", "МАРОККО": "MOROCCO", "ФРАНКИ": "FRANKS",
    "ФРАНЦИЯ": "FRANCE", "АНГЛИЯ": "ENGLAND", "ВЕЛИКОБРИТАНИЯ": "GREAT BRITAIN", "НИДЕРЛАНДЫ": "NETHERLANDS",
    "СОЕДИНЁННЫЕ ПРОВИНЦИИ": "DUTCH REPUBLIC", "АВСТРИЯ": "AUSTRIA", "СВЯЩЕННАЯ РИМСКАЯ ИМПЕРИЯ": "HOLY ROMAN EMPIRE",
    "ПАПСКОЕ ГОСУДАРСТВО": "PAPAL STATES", "ВЕНЕЦИЯ": "VENICE", "САВОЙЯ": "SAVOY", "ОСМАНСКАЯ ИМПЕРИЯ": "OTTOMAN EMPIRE",
    "НЕАПОЛЬ": "NAPLES", "ДЕРЖАВА АЦТЕКОВ": "AZTEC EMPIRE", "ИМПЕРИЯ ИНКОВ": "INCA EMPIRE", "НОВАЯ ИСПАНИЯ": "NEW SPAIN",
    "ПЕРУ": "PERU", "ФИЛИППИНЫ": "PHILIPPINES", "КУБА": "CUBA", "БРАЗИЛИЯ": "BRAZIL", "США": "USA",
    "МЕКСИКА": "MEXICO", "ВЕЛИКАЯ КОЛУМБИЯ": "GRAN COLOMBIA", "КОЛУМБИЯ": "COLOMBIA", "ВЕНЕСУЭЛА": "VENEZUELA",
    "БОЛИВИЯ": "BOLIVIA", "ЭКВАДОР": "ECUADOR", "ЧИЛИ": "CHILE", "АРГЕНТИНА": "ARGENTINA", "ПАРАГВАЙ": "PARAGUAY",
    "ЦЕНТРАЛЬНАЯ АМЕРИКА": "CENTRAL AMERICA", "ИСПАНСКОЕ МАРОККО": "SPANISH MOROCCO", "ИСПАНСКАЯ САХАРА": "SPANISH SAHARA",
    "ЭКВАТОРИАЛЬНАЯ ГВИНЕЯ": "EQUATORIAL GUINEA",
    # имена на портретах
    "Изабелла и Фердинанд": "Isabella and Ferdinand", "Христофор Колумб": "Christopher Columbus",
    "Америго Веспуччи": "Amerigo Vespucci", "Эрнан Кортес": "Hernán Cortés", "Монтесума II": "Moctezuma II",
    "Франсиско Писарро": "Francisco Pizarro", "Атауальпа": "Atahualpa", "Карл V": "Charles V",
    "Фернан Магеллан": "Ferdinand Magellan", "Филипп II": "Philip II", "Фрэнсис Дрейк": "Francis Drake",
    "Карл II": "Charles II", "Филипп V": "Philip V", "Наполеон Бонапарт": "Napoleon Bonaparte",
    "Симон Боливар": "Simón Bolívar", "Хосе де Сан-Мартин": "José de San Martín",
    # города и места
    "Акапулько": "Acapulco", "Амстердам": "Amsterdam", "Анваль": "Annual", "Антверпен": "Antwerp", "Аугсбург": "Augsburg",
    "Аякучо": "Ayacucho", "Байонна": "Bayonne", "Барселона": "Barcelona", "Богота": "Bogotá", "Брюссель": "Brussels",
    "Буэнос-Айрес": "Buenos Aires", "Валенсия": "Valencia", "Вальядолид": "Valladolid", "Вашингтон": "Washington",
    "Вена": "Vienna", "Веракрус": "Veracruz", "Виттенберг": "Wittenberg", "Гавана": "Havana", "Генуя": "Genoa",
    "Гибралтар": "Gibraltar", "Гоа": "Goa", "Гранада": "Granada", "Гуам": "Guam", "Долорес": "Dolores",
    "Кадис": "Cádiz", "Кале": "Calais", "Каликут": "Calicut", "Каракас": "Caracas", "Кахамарка": "Cajamarca",
    "Кито": "Quito", "Ковадонга": "Covadonga", "Кордова": "Córdoba", "Куско": "Cusco",
    "Лас-Навас-де-Толоса": "Las Navas de Tolosa", "Лас-Пальмас": "Las Palmas", "Лепанто": "Lepanto", "Лима": "Lima",
    "Лиссабон": "Lisbon", "Лондон": "London", "Лос-Анджелес": "Los Angeles", "Луанда": "Luanda",
    "Магелланов пролив": "Strait of Magellan", "Мадрид": "Madrid", "Мактан": "Mactan", "Малабо": "Malabo",
    "Малакка": "Malacca", "Манила": "Manila", "Мелилья": "Melilla", "Мендоса": "Mendoza", "Менорка": "Menorca",
    "Мехико": "Mexico City", "Милан": "Milan", "Неаполь": "Naples", "Новый Орлеан": "New Orleans", "Овьедо": "Oviedo",
    "Павия": "Pavia", "Палос": "Palos", "Панама": "Panama", "Париж": "Paris", "Пекин": "Beijing", "Плимут": "Plymouth",
    "Потоси": "Potosí", "Прага": "Prague", "Рим": "Rome", "Рокруа": "Rocroi", "Сакатекас": "Zacatecas",
    "Сан-Диего": "San Diego", "Сан-Сальвадор": "San Salvador", "Сан-Франциско": "San Francisco", "Сан-Хуан": "San Juan",
    "Санлукар": "Sanlúcar", "Санто-Доминго": "Santo Domingo", "Сантьяго": "Santiago",
    "Сантьяго-де-Куба": "Santiago de Cuba", "Сарагоса": "Zaragoza", "Севилья": "Seville", "Сеута": "Ceuta",
    "Танжер": "Tangier", "Теночтитлан": "Tenochtitlan", "Тетуан": "Tétouan", "Тласкала": "Tlaxcala", "Толедо": "Toledo",
    "Тордесильяс": "Tordesillas", "Трафальгар": "Trafalgar", "Тунис": "Tunis", "Утрехт": "Utrecht",
    "Филадельфия": "Philadelphia", "Эль-Аюн": "El Aaiún", "Эскориал": "El Escorial", "Юсте": "Yuste",
}


def tr(text):
    if not text:
        return text
    if text in EN:
        return EN[text]
    if re.search("[А-Яа-яЁё]", text):
        raise SystemExit("нет перевода надписи: %r" % text)
    return text
