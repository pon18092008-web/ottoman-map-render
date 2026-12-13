"""Сцены «Испанской империи» (script/script.md): по одной на фразу, в том же порядке.

Поля сцены: cam (lon, lat, ширина_км), layer, reveal (+reveal_dir e/w/s/n), badge, labels, arrows, route, marks,
title, portrait, inset, clip, regions, stats, units, names_off. Не заданные cam/layer/badge наследуются.
В route "|" — разрыв линии (переход через край карты в Тихом океане).

Базовые карты aourednik/historical-basemaps для Америки до 1550 года грубые (Новая Испания 1530 — полоса вдоль
побережья), поэтому первые завоевания (Эспаньола, Куба, Дарьен, ацтеки, Центральная Америка, инки) заданы вручную.
С 1550 года берутся вице-королевства из карт 1600/1715/1783/1815. Пиренеи до 1300 года тоже собраны вручную.
"""
import re


def names(*ns):
    return r"^(?:%s)(?: <|$)" % "|".join(re.escape(n) for n in ns)


N = None

CITY = {
    # Пиренеи
    "Мадрид": (-3.7, 40.42), "Толедо": (-4.02, 39.86), "Гранада": (-3.6, 37.18), "Ковадонга": (-5.05, 43.31),
    "Овьедо": (-5.84, 43.36), "Валенсия": (-0.38, 39.47), "Лас-Навас-де-Толоса": (-3.58, 38.29),
    "Гибралтар": (-5.35, 36.14), "Кордова": (-4.78, 37.88), "Барселона": (2.17, 41.39), "Лиссабон": (-9.14, 38.72),
    "Тордесильяс": (-5.0, 41.5), "Сарагоса": (-0.88, 41.65), "Вальядолид": (-4.72, 41.65), "Эскориал": (-4.15, 40.59),
    "Севилья": (-5.98, 37.39), "Кадис": (-6.29, 36.53), "Палос": (-6.89, 37.23), "Санлукар": (-6.35, 36.78),
    "Юсте": (-5.73, 40.1), "Байонна": (-1.47, 43.49), "Трафальгар": (-6.03, 36.18), "Менорка": (4.1, 39.95),
    "Танжер": (-5.8, 35.77), "Сеута": (-5.32, 35.89), "Мелилья": (-2.94, 35.29), "Тетуан": (-5.37, 35.57),
    "Анваль": (-3.62, 35.12), "Лас-Пальмас": (-15.43, 28.1), "Эль-Аюн": (-13.2, 27.15), "Малабо": (8.78, 3.75),
    # Европа
    "Генуя": (8.93, 44.41), "Париж": (2.35, 48.86), "Лондон": (-0.13, 51.51), "Брюссель": (4.35, 50.85),
    "Амстердам": (4.9, 52.37), "Антверпен": (4.4, 51.22), "Вена": (16.37, 48.21), "Павия": (9.16, 45.19),
    "Рим": (12.48, 41.9), "Тунис": (10.18, 36.8), "Неаполь": (14.27, 40.85), "Милан": (9.19, 45.46),
    "Лепанто": (21.83, 38.39), "Плимут": (-4.14, 50.37), "Кале": (1.86, 50.95), "Рокруа": (4.52, 49.93),
    "Утрехт": (5.12, 52.09), "Виттенберг": (12.65, 51.87), "Аугсбург": (10.9, 48.37), "Прага": (14.42, 50.08),
    # Америка
    "Теночтитлан": (-99.13, 19.43), "Мехико": (-99.13, 19.43), "Тласкала": (-98.24, 19.32),
    "Веракрус": (-96.13, 19.18), "Гавана": (-82.38, 23.13), "Сантьяго-де-Куба": (-75.82, 20.02),
    "Санто-Доминго": (-69.9, 18.47), "Сан-Сальвадор": (-74.48, 24.06), "Сан-Хуан": (-66.1, 18.47),
    "Панама": (-79.52, 8.98), "Кахамарка": (-78.52, -7.16), "Куско": (-71.97, -13.53), "Лима": (-77.04, -12.05),
    "Кито": (-78.47, -0.18), "Сантьяго": (-70.67, -33.45), "Потоси": (-65.75, -19.58), "Сакатекас": (-102.58, 22.77),
    "Акапулько": (-99.88, 16.85), "Сан-Диего": (-117.16, 32.72), "Лос-Анджелес": (-118.24, 34.05),
    "Сан-Франциско": (-122.42, 37.77), "Новый Орлеан": (-90.07, 29.95), "Каракас": (-66.9, 10.48),
    "Буэнос-Айрес": (-58.38, -34.6), "Богота": (-74.07, 4.71), "Долорес": (-100.93, 21.16), "Аякучо": (-74.22, -13.16),
    "Мендоса": (-68.85, -32.89), "Вашингтон": (-77.04, 38.9), "Филадельфия": (-75.16, 39.95),
    "Магелланов пролив": (-70.9, -53.4),
    # Азия, Африка
    "Манила": (120.98, 14.6), "Мактан": (123.97, 10.3), "Гуам": (144.79, 13.44), "Пекин": (116.4, 39.9),
    "Каликут": (75.78, 11.25), "Гоа": (73.83, 15.5), "Малакка": (102.25, 2.2), "Луанда": (13.23, -8.84),
    # служебные (с подчёркиванием — без подписи)
    "_Андалусия": (-5.0, 37.6), "_Марокко": (-5.6, 34.2), "_Оран": (-0.64, 35.7), "_Алжир": (3.06, 36.75),
    "_Тортоса": (0.52, 40.81), "_Португалия": (-8.0, 39.8), "_Средиземное": (4.0, 38.5), "_Запад": (-62.0, 26.0),
    "_Канары": (-15.5, 27.6), "_Атлантика-1": (-40.0, 27.0), "_Зелёный мыс": (-19.0, 14.7),
    "_Гвинея-море": (-13.0, 1.0), "_Атл-Ю": (6.0, -18.0), "_мыс": (18.5, -36.0), "_Мозамбик": (41.5, -15.0),
    "_Тордес-С": (-46.6, 62.0), "_Тордес-Ю": (-46.6, -50.0),
    "_Бразилия-мыс": (-33.0, -8.0), "_Рио": (-41.0, -24.5), "_Патагония": (-62.0, -42.0), "_Чили-море": (-78.0, -45.0),
    "_ТО-1": (-110.0, -20.0), "_край-В": (-179.9, 4.0), "_край-З": (179.9, 4.5), "_Молукки": (127.4, 0.8),
    "_Тимор": (124.5, -10.5), "_Инд-океан": (80.0, -30.0), "_Атл-ЮЗ": (-10.0, -10.0), "_Атл-С": (-24.0, 20.0),
    "_гал-1": (-130.0, 13.0), "_гал-В": (-179.9, 13.5), "_гал-З": (179.9, 13.5), "_гал-С1": (150.0, 33.0),
    "_гал-С2": (179.9, 38.0), "_гал-С3": (-179.9, 38.0), "_гал-С4": (-130.0, 34.0),
    "_Косумель": (-86.9, 20.4), "_Тринидад-Куба": (-80.0, 21.6), "_дань-1": (-96.7, 17.1), "_дань-2": (-97.5, 20.6),
    "_дань-3": (-100.6, 18.4), "_Калифорния": (-112.0, 29.0), "_Гватемала": (-90.5, 14.8), "_юг": (-80.0, -4.0),
    "_Тумбес": (-80.45, -3.57), "_Дарьен": (-77.4, 8.55), "_Сан-Мигель": (-78.4, 8.2),
    "_Напо": (-75.0, -1.0), "_Амазонка-1": (-66.0, -3.3), "_Амазонка-2": (-60.0, -3.1), "_Амазонка-3": (-55.0, -2.2),
    "_устье": (-49.5, -0.3), "_мита-1": (-70.0, -15.5), "_мита-2": (-67.8, -17.0),
    "_Флорида-пролив": (-80.0, 25.5), "_Азоры": (-28.0, 38.0), "_Ла-Корунья": (-8.6, 43.6),
    "_Ла-Манш": (-3.0, 49.9), "_Сев-море": (2.5, 56.0), "_Шотландия-С": (-3.0, 59.6), "_Ирландия-З": (-11.5, 54.0),
    "_Бискай": (-9.5, 46.0), "_Сантандер": (-3.8, 43.6), "_Карибы": (-70.0, 16.0), "_Франция-ц": (1.0, 46.5),
    "_Мадрид-с": (-3.7, 40.5),
}

# ---------- ручные области (lon, lat); всё обрезается по суше ----------
IBERIA = [(-10.5, 35.8), (-10.5, 44.2), (-1.78, 43.6), (-1.4, 43.1), (-0.7, 42.85), (0.7, 42.75), (1.4, 42.6),
          (2.0, 42.4), (3.2, 42.43), (4.6, 42.2), (4.6, 35.8)]
SEPTIMANIA = [(1.7, 42.4), (3.2, 42.43), (3.6, 43.3), (4.6, 43.6), (4.4, 44.1), (2.5, 43.7), (1.7, 43.0)]
ASTURIAS = [(-7.6, 43.9), (-7.1, 42.9), (-6.0, 42.85), (-4.5, 42.95), (-3.6, 43.1), (-3.3, 43.7)]
BASQUE_PYR = [(-3.3, 43.7), (-3.6, 43.1), (-2.0, 42.7), (0.0, 42.6), (1.5, 42.4), (3.2, 42.43), (3.3, 42.6),
              (1.0, 42.9), (-1.78, 43.5)]
MAGHREB = [(-10.0, 27.5), (-10.0, 35.9), (-5.9, 35.85), (-2.0, 35.2), (3.0, 36.9), (10.0, 37.4), (11.2, 35.5),
           (11.0, 32.0), (-2.0, 30.0), (-8.7, 27.6)]
# граница христианских королевств ≈ 1160: Лиссабон (1147), Толедо (1085), Сарагоса (1118), Тортоса (1148)
NORTH_1160 = [(-10.5, 44.5), (4.6, 44.5), (4.6, 40.75), (0.9, 40.7), (0.5, 40.8), (-0.6, 40.6), (-1.6, 40.4),
              (-2.5, 40.0), (-3.7, 39.6), (-5.0, 39.4), (-6.5, 39.4), (-7.5, 38.9), (-9.0, 38.6), (-10.5, 38.5)]
LEON_1160 = [(-9.6, 44.0), (-4.7, 43.6), (-4.9, 42.6), (-5.2, 41.3), (-6.0, 40.4), (-6.9, 39.6), (-7.0, 40.2),
             (-6.9, 41.0), (-6.2, 41.6), (-6.7, 41.95), (-8.1, 42.0), (-8.9, 41.9), (-9.6, 42.0)]
BALEARICS = [(1.1, 38.55), (4.5, 38.55), (4.5, 40.15), (1.1, 40.15)]
SICILY_ISL = [(12.2, 36.5), (15.8, 36.5), (15.8, 38.4), (12.2, 38.4)]
CANARIES = [(-18.5, 27.5), (-13.2, 27.5), (-13.2, 29.5), (-18.5, 29.5)]
CAST_1400 = ("year", 1400, names("Castile"), [])
ARAG_1400 = ("year", 1400, names("Aragón"), [])
PORT_1400 = ("year", 1400, names("Portugal"), [])
GRANADA_1400 = ("year", 1400, names("Granada"), [])
SARD_1400 = ("year", 1400, names("Sardinia"), [])
MOROCCO_1400 = ("year", 1400, names("Morocco"), [])
ROUSSILLON = [(1.7, 42.35), (3.2, 42.43), (3.1, 42.95), (2.0, 42.95), (1.7, 42.6)]
ARTOIS = [(1.6, 50.0), (3.0, 50.0), (3.2, 50.45), (2.4, 50.95), (1.6, 50.8)]
FR_1678 = [(2.6, 50.45), (3.3, 50.45), (3.3, 50.8), (2.6, 50.85)], [(3.0, 49.95), (4.2, 49.95), (4.2, 50.4), (3.5, 50.45),
                                                                    (3.0, 50.3)]
FC = [(5.3, 46.3), (5.2, 47.2), (5.6, 47.7), (6.3, 48.0), (7.1, 47.5), (6.8, 47.2), (6.0, 46.5), (5.9, 46.2)]
MENORCA = [(3.75, 39.78), (4.35, 39.78), (4.35, 40.1), (3.75, 40.1)]
ORAN = [(-1.2, 35.4), (0.2, 35.4), (0.2, 36.0), (-1.2, 36.0)]
AUSTRIA = [(9.5, 47.3), (9.6, 47.6), (12.0, 47.7), (13.0, 48.0), (13.8, 48.6), (14.9, 49.0), (16.9, 48.7),
           (17.1, 48.0), (16.4, 47.6), (16.0, 46.9), (16.5, 46.5), (15.6, 46.3), (14.6, 45.6), (13.6, 45.6),
           (13.3, 46.4), (12.4, 46.7), (11.0, 46.8), (10.4, 46.6)]
BOHEMIA = [(12.1, 50.3), (12.5, 50.4), (13.5, 50.7), (14.8, 51.0), (15.0, 50.9), (16.3, 50.6), (16.9, 50.4),
           (18.0, 50.0), (18.8, 49.5), (17.5, 48.8), (16.9, 48.7), (14.9, 49.0), (13.8, 48.7), (12.8, 49.3), (12.2, 50.0)]
ROYAL_HUNGARY = [(16.0, 46.4), (16.9, 46.6), (17.6, 47.4), (18.6, 47.8), (19.6, 48.0), (20.6, 48.0), (21.5, 47.3),
                 (22.5, 47.9), (22.3, 48.9), (21.0, 49.4), (19.0, 49.4), (17.2, 48.3), (16.3, 47.6), (16.0, 46.9)]
HABSBURG_AT = [AUSTRIA, BOHEMIA, ROYAL_HUNGARY]

# Америка
HISPANIOLA = ("year", 1530, names("Hispaniola (Spain)"), [])
CUBA = ("year", 1530, names("Cuba (Spain)"), [])
PR = [(-67.3, 17.85), (-65.2, 17.85), (-65.2, 18.55), (-67.3, 18.55)]
JAMAICA = [(-78.4, 17.65), (-76.15, 17.65), (-76.15, 18.55), (-78.4, 18.55)]
DARIEN = [(-80.6, 7.2), (-77.2, 7.2), (-76.8, 8.6), (-77.4, 9.0), (-79.5, 9.6), (-80.7, 8.5)]
AZTEC = ("year", 1500, names("Aztec Empire"), [])
INCA = ("year", 1500, names("Inca Empire"), [])
# Новая Испания ≈ 1525: центр Мексики, Гватемала, Гондурас, Никарагуа (без Юкатана — он покорён в 1540-х)
NS_1525 = [(-105.5, 22.5), (-104.0, 23.3), (-98.0, 22.4), (-97.3, 21.0), (-96.0, 19.0), (-94.5, 18.2), (-92.0, 18.5),
           (-90.5, 17.8), (-89.2, 17.8), (-88.3, 16.0), (-87.0, 15.9), (-85.0, 16.0), (-83.2, 15.0), (-83.5, 11.0),
           (-85.7, 11.0), (-87.7, 13.0), (-91.5, 14.0), (-94.5, 16.0), (-100.0, 16.8), (-105.5, 19.5)]
SOUTH_22 = [(-80.0, -22.0), (-55.0, -22.0), (-55.0, -45.0), (-80.0, -45.0)]
FLORIDA_1600 = ("year", 1600, names("Florida (Spain)"), [])
NETH_1530 = ("year", 1530, names("Habsburg Netherlands"), [])
NETH_ALL = ("or", ("year", 1600, names("Habsburg Netherlands"), []), ("year", 1600, names("Dutch Republic"), []))
SP_NETH = ("year", 1600, names("Habsburg Netherlands"), [])
DUTCH = ("year", 1600, names("Dutch Republic"), [])
HRE_1530 = ("year", 1530, names("Holy Roman Empire"), [])
HRE_1600 = ("year", 1600, names("Holy Roman Empire"), [])
PORT_1600 = ("year", 1600, names("Portugal"), [])
BRAZIL_1600 = ("year", 1600, names("Portuguese Brazil"), [])
ANGOLA = [(12.0, -7.5), (15.0, -7.5), (15.0, -10.8), (12.0, -10.8)]
MOZAMBIQUE = [(37.5, -14.3), (41.0, -14.3), (41.0, -17.0), (35.8, -20.6), (34.6, -20.2), (36.5, -17.0)]
GOA = [(73.6, 15.0), (74.4, 15.0), (74.4, 15.9), (73.6, 15.9)]
MALACCA = [(101.9, 1.9), (102.7, 1.9), (102.7, 2.7), (101.9, 2.7)]
PT_COLONIES = [ANGOLA, MOZAMBIQUE, GOA, MALACCA]
PH_SP = [(119.5, 9.0), (126.6, 9.0), (126.6, 19.0), (119.5, 19.0)]  # Лусон и Висайи; юг Минданао — султанаты
PH_ALL = [(116.5, 4.5), (127.0, 4.5), (127.0, 21.5), (116.5, 21.5)]
DUTCH_BRAZIL = ("year", 1650, names("Dutch Brazil"), [])
FLORIDA_1783 = ("year", 1783, names("Florida (Spain)"), [])
# испанская Луизиана (1762–1800): западный берег Миссисипи с Новым Орлеаном — до Скалистых гор
LUISIANA = [(-89.4, 29.0), (-89.0, 30.3), (-90.5, 30.6), (-91.4, 31.5), (-91.0, 33.0), (-90.1, 35.0), (-89.5, 36.5),
            (-90.2, 38.6), (-91.0, 40.5), (-91.2, 43.5), (-92.5, 45.0), (-95.2, 47.3), (-97.0, 49.0), (-113.0, 49.0),
            (-112.5, 46.0), (-110.0, 44.5), (-106.5, 40.0), (-105.0, 38.0), (-103.0, 36.5), (-100.0, 34.5),
            (-97.0, 33.5), (-94.0, 33.0), (-94.0, 29.6)]
NS_1815 = ("year", 1815, names("Viceroyalty of New Spain"), [])
NG_1815 = ("year", 1815, names("Viceroyalty of New Granada"), [])
RDLP_1815 = ("year", 1815, names("United Provinces of the Río de la Plata"), [])
PARAGUAY_1815 = ("year", 1815, names("Paraguay"), [])
FLORIDA_1815 = ("year", 1815, names("Florida (Spain)"), [])
CHILE_1821 = [(-72.0, -25.0), (-68.6, -25.0), (-68.6, -27.5), (-69.9, -30.5), (-70.0, -34.5), (-70.8, -37.5),
              (-74.5, -37.5), (-74.5, -25.0)]
CA_1880 = ("year", 1880, names("Guatemala", "El Salvador", "Honduras", "Nicaragua", "Costa Rica"), [])
CUBA_1914 = ("year", 1914, names("Cuba"), [])
PR_1914 = ("year", 1914, names("Puerto Rico"), [])
RIO_DE_ORO = ("year", 1914, names("Rio De Oro", "Spanish Sahara"), [])
TARFAYA = ("year", 1914, names("Spanish Morocco"), [])
SP_GUINEA = ("year", 1914, names("Spanish Guinea"), [])
MOROCCO_1914 = ("year", 1914, names("Morocco"), [])
# север Марокко — испанский протекторат (1912–1956), от Лараша до реки Мулуя
N_MOROCCO = [(-6.4, 35.85), (-5.9, 35.98), (-5.3, 35.95), (-4.4, 35.3), (-3.0, 35.4), (-2.1, 35.15), (-2.2, 34.85),
             (-3.0, 34.75), (-4.3, 34.8), (-5.3, 34.95), (-6.1, 34.95), (-6.4, 35.2)]
SPAIN_1994 = ("year", 1994, names("Spain"), [])
WS_1994 = ("year", 1994, names("Western Sahara"), [])
EQG_1994 = ("year", 1994, names("Equatorial Guinea"), [])
VICEROY_1800 = ("year", 1800, r"^Viceroyalty of (New Spain|New Granada|Peru|the Río de la Plata)", [])

# ---------- правила цвета для базовых карт ----------
SPAIN_RULE = [(r"<Spain>|<Spanish Habsburg>|\(Spain\)|^Spain$|^Viceroyalty of (New Spain|Peru|New Granada|the Río)", "spain")]
NEIGH = [(names("Quebec"), "britain"), (r"<France>|^France$", "france"),
         (r"^(England|English territory|United Kingdom|Kingdom of Ireland|Great Britain)|<UK>|<United Kingdom|<Great Britain>",
          "britain"),
         (r"^Portugal$|<Portugal>", "portugal"), (r"^(Dutch Republic|Netherlands)$|<Netherlands>", "netherlands"),
         (names("Holy Roman Empire"), "hre"), (r"^Austria|<Austria|<Habsburg Austria>", "habsburg"),
         (names("Venice"), "venice"), (names("Papal States"), "papal"),
         (r"^(Savoy|Sardinia-Piedmont|Kingdom of Sardinia)$|<Savoy", "savoy"), (names("Ottoman Empire"), "ottoman"),
         (r"^(Morocco|Watassid Morocco|Wattasid Caliphate)$", "morocco"),
         (r"^United States", "usa"), (names("Aztec Empire"), "aztec"), (names("Inca Empire"), "inca")]
END = [(r".", N)]
K_IB = [(names("Castile"), "spain"), (names("Aragón"), "aragon"), (names("Navarre"), "navarre"),
        (names("Portugal"), "portugal"), (names("Granada"), "andalus"), (names("Morocco"), "morocco"),
        (names("France"), "france"), (names("English territory"), "britain"), (names("Holy Roman Empire"), "hre"),
        (names("Papal States"), "papal"), (names("Venice"), "venice"), (names("Sicily", "Sardinia", "Guanches"), N)] + END
K_EARLY = [(names("English territory"), "france")] + K_IB  # до XIII века Гасконь — французский лен
K1500 = [(names("Castille", "Guanches"), "spain"), (names("Aragón"), "aragon"), (names("Navarre"), "navarre"),
         (names("Philippines"), N)] + NEIGH + END
K1530 = [(names("Spain", "Cuba (Spain)", "Hispaniola (Spain)"), "spain"), (names("Naples", "Sicily", "Sardinia"), "aragon"),
         (names("Habsburg Netherlands"), "hre"), (names("Milan"), "france"),
         (names("Viceroyalty of New Spain"), N)] + NEIGH + END
K1600 = [(names("Milan", "Naples", "Sicily", "Sardinia"), "spain"), (names("Habsburg Netherlands"), "spain"),
         (names("Philippines"), N)] + SPAIN_RULE + NEIGH + END
K_LATE = SPAIN_RULE + [(names("British Guiana"), "netherlands"), (names("Philippines"), N)] + NEIGH + END
# республики Латинской Америки: соседние — разные приглушённые цвета
REP = [(names("Mexico"), "m0"), (names("Guatemala", "Dominican Republic", "Argentina", "Panama"), "m4"),
       (names("El Salvador", "Venezuela", "Peru"), "m3"), (names("Honduras", "Colombia", "Paraguay"), "m1"),
       (names("Nicaragua", "Ecuador", "Bolivia", "Uruguay"), "m5"), (names("Costa Rica", "Chile", "Cuba"), "m2"),
       (names("Haiti", "Jamaica"), "m0"), (r"^(Kingdom of )?Brazil", "portugal"), (names("British Guiana", "Guyana"), "britain"),
       (names("Dutch Guiana", "Suriname"), "netherlands"), (names("French Guiana"), "france"),
       (names("Puerto Rico"), "usa"), (names("Mayas", "Philippines"), N)]
K1880 = [(names("Spain"), "spain"), (r"<Spain>", "spain")] + REP + NEIGH + END
MODERN = {"Russia": 0, "Kazakhstan": 1, "Algeria": 0, "Sudan": 0, "Zaire": 1, "Saudi Arabia": 0, "Iran": 0, "Libya": 1,
          "Chad": 2, "Mali": 1, "Niger": 3, "Ethiopia": 1, "Egypt": 2, "Mauritania": 2, "Turkey": 1, "Sweden": 0,
          "Norway": 1, "Nigeria": 0, "Ukraine": 1, "France": 0, "Finland": 2, "Morocco": 1, "Cameroon": 1,
          "Germany": 1, "Poland": 2, "Italy": 1, "United Kingdom": 0, "Byelarus": 3, "Romania": 0, "Ivory Coast": 0,
          "Burkina Faso": 2, "Guinea": 2, "Ghana": 1, "Senegal": 0, "Tunisia": 2, "Bulgaria": 2, "Greece": 0,
          "Hungary": 2, "Austria": 0, "Czech Republic": 3, "Serbia": 1, "Portugal": 0, "Benin": 1, "Ireland": 1,
          "Liberia": 1, "Croatia": 0, "Slovakia": 4, "Bosnia and Herzegovina": 2, "Sierra Leone": 0, "Togo": 0,
          "Denmark": 0, "Netherlands": 0, "Belgium": 2, "Albania": 2, "Slovenia": 3, "Guinea-Bissau": 1,
          "Montenegro": 3, "Gambia, The": 1, "Luxembourg": 3, "Andorra": 2, "Switzerland": 0, "Gabon": 0,
          "Equatorial Guinea": 2, "Canada": 2, "United States": 1, "Belize": 2, "China": 0, "India": 1,
          "Indonesia": 2, "Malaysia": 1, "Vietnam": 3, "Philippines": 4, "Australia": 1, "Brazil": 5, "Guyana": 4,
          "Suriname": 1, "French Guiana": 2}
K_MOD = [(names(n), "m%d" % c) for n, c in MODERN.items()]
K1994 = [(names("Spain"), "spain")] + [r for r in REP if r[1] and r[1].startswith("m")] + K_MOD + END
HISP = ["Mexico", "Guatemala", "Honduras", "El Salvador", "Nicaragua", "Costa Rica", "Panama", "Cuba",
        "Dominican Republic", "Colombia", "Venezuela", "Ecuador", "Peru", "Bolivia", "Chile", "Argentina", "Paraguay",
        "Uruguay", "Equatorial Guinea"]  # + сама Испания = 20 стран, где испанский официальный
K1994H = [(names("Spain"), "spain"), (names(*HISP), "hisp"), (names("Brazil"), "portugal")] + END


def L(base=None, keys=None, edits=None, frm=None):
    d = {}
    if base is not None:
        d["base"] = base
    if frm:
        d["from"] = frm
    if keys:
        d["keys"] = keys
    if edits:
        d["edits"] = edits
    return d


def solid(key, *areas):  # key "none" — ничья (серая) земля
    out = []
    for a in areas:
        if isinstance(a, list) and a and isinstance(a[0], list):
            out += [(key, q, "solid") for q in a]
        else:
            out.append((key, a, "solid"))
    return out


def hatch(key, *areas):
    return [(k, a, "hatch") for k, a, _ in solid(key, *areas)]


AM_EARLY = solid("none", ("year", 1530, names("Viceroyalty of New Spain"), [])) + solid("aztec", AZTEC) + \
    solid("spain", HISPANIOLA, CUBA, PR, JAMAICA, DARIEN)
ALL_SPAIN = solid("spain", VICEROY_1800, LUISIANA, FLORIDA_1783, CUBA_1914, PR_1914, HISPANIOLA, JAMAICA, PH_SP,
                  SPAIN_1994, NETH_ALL, FC, ("year", 1600, names("Milan", "Naples", "Sicily", "Sardinia"), []),
                  N_MOROCCO, WS_1994, EQG_1994, ORAN)

LAYERS_SPEC = {
    # Пиренеи
    "700": L(1400, K_EARLY, solid("visigoth", IBERIA, SEPTIMANIA) + solid("andalus", MAGHREB)),
    "720": L(1400, K_EARLY, solid("andalus", IBERIA, SEPTIMANIA, MAGHREB) + solid("none", BASQUE_PYR) +
             solid("spain", ASTURIAS)),
    "1160": L(1400, K_EARLY, solid("andalus", ("minus", IBERIA, NORTH_1160), MAGHREB) +
              solid("leon", ("and", LEON_1160, CAST_1400))),
    "1300": L(1400, K_IB, solid("aragon", SICILY_ISL, BALEARICS)),
    "1479": L(frm="1300", keys=[(names("Sardinia"), "aragon")],
              edits=hatch("spain", ("or", ARAG_1400, ("or", SICILY_ISL, SARD_1400)), BALEARICS)),
    "1492": L(frm="1479", keys=[(names("Guanches"), "spain")], edits=solid("spain", GRANADA_1400)),
    # мир 1492–1540 (основа 1500: ацтеки и инки)
    "1492A": L(1500, K1500, solid("aragon", BALEARICS)),
    "1496": L(frm="1492A", edits=solid("spain", HISPANIOLA)),
    "1513": L(frm="1496", edits=solid("spain", CUBA, PR, JAMAICA, DARIEN)),
    "1519": L(frm="1513"),
    "1521": L(frm="1519", edits=solid("spain", AZTEC)),
    "1525": L(frm="1521", edits=solid("spain", NS_1525)),
    "1533": L(frm="1525", edits=solid("spain", ("minus", INCA, SOUTH_22))),
    # наследство Карла V (основа 1530)
    "1516a": L(1530, K1530, solid("aragon", ARAG_1400, BALEARICS) + AM_EARLY + solid("inca", INCA)),
    "1516b": L(frm="1516a", keys=[(names("Naples", "Sicily", "Sardinia"), "spain")], edits=solid("spain", ARAG_1400, BALEARICS)),
    "1516c": L(frm="1516b", edits=solid("spain", NETH_1530, FC)),
    "1519e": L(frm="1516c", edits=solid("spain", AUSTRIA)),
    "1519h": L(frm="1519e", edits=hatch("spain", HRE_1530)),
    # пик Габсбургов (основа 1600)
    "1550": L(1600, K1600, solid("spain", NETH_ALL, FC, PR, JAMAICA, BALEARICS) + solid("none", FLORIDA_1600) +
              solid("habsburg", *HABSBURG_AT)),
    "1555": L(frm="1550", edits=solid("spain", AUSTRIA) + hatch("spain", HRE_1600)),
    "1556": L(frm="1550"),
    "1571": L(frm="1556", edits=solid("spain", PH_SP, FLORIDA_1600)),
    "1580": L(frm="1571", edits=solid("portugal", *PT_COLONIES) +
              hatch("spain", PORT_1600, BRAZIL_1600, *PT_COLONIES)),
    "1581": L(frm="1571", edits=solid("netherlands", DUTCH)),
    "1600": L(frm="1580", edits=solid("netherlands", DUTCH)),
    # упадок (основа 1650)
    "1640": L(1650, K1600, solid("spain", SP_NETH, PH_SP, BALEARICS) + solid("habsburg", *HABSBURG_AT)),
    "1659": L(frm="1640", edits=solid("france", ROUSSILLON, ARTOIS) + solid("britain", JAMAICA) +
              solid("portugal", DUTCH_BRAZIL)),
    "1700": L(frm="1659", edits=solid("france", FC, *FR_1678)),
    "1714": L(1715, K_LATE, solid("spain", PH_SP, BALEARICS) + solid("britain", MENORCA)),
    # Бурбоны
    "1763": L(1783, [(names("United States of America"), "britain")] + K_LATE, solid("spain", PH_SP, BALEARICS, LUISIANA) +
             solid("britain", FLORIDA_1783, MENORCA)),
    "1790": L(1800, K_LATE, solid("spain", PH_SP, BALEARICS, LUISIANA)),
    "1809": L(1815, K_LATE, solid("spain", BALEARICS, PH_SP, RDLP_1815, PARAGUAY_1815)),
    "1808": L(frm="1809", edits=hatch("france", ("year", 1815, names("Spain"), []))),
    "1821": L(frm="1809", edits=solid("m0", NS_1815) + solid("m1", NG_1815, PARAGUAY_1815) + solid("m4", RDLP_1815) +
              solid("m2", CHILE_1821) + solid("usa", FLORIDA_1815)),
    "1826": L(1880, K1880, solid("m0", ("minus", NS_1815, CA_1880)) + solid("m4", CA_1880) +
              solid("m1", ("year", 1880, names("Venezuela", "Ecuador"), [])) +
              solid("portugal", ("year", 1880, names("Uruguay"), [])) +
              solid("m0", ("year", 1880, names("Dominican Republic"), [])) + solid("spain", CUBA_1914, PR_1914, PH_SP, BALEARICS)),
    "1898": L(1900, K1880, solid("spain", BALEARICS, CUBA_1914, PR_1914, PH_SP, RIO_DE_ORO)),
    "1899": L(frm="1898", edits=solid("m2", CUBA_1914) + hatch("usa", CUBA_1914) + solid("usa", PR_1914, PH_ALL)),
    # Африка
    "1912": L(1914, [(names("Philippines"), "usa")] + K1880, solid("spain", N_MOROCCO, BALEARICS) + hatch("france", ("minus", MOROCCO_1914, N_MOROCCO))),
    "1956": L(1914, K1880, solid("morocco", N_MOROCCO) + solid("spain", BALEARICS)),
    "1968": L(frm="1956", edits=solid("m2", SP_GUINEA) + solid("morocco", TARFAYA)),
    "1975": L(1994, K1994, solid("none", WS_1994)),
    # сегодня
    "1994": L(1994, K1994),
    "1994h": L(1994, K1994H),
    "ALL": L(1994, END, ALL_SPAIN),
}

# подписи государств: (ключ, столица, надпись, с какого года, по какой[, радиус части контура, км])
COUNTRY_NAMES = [
    ("visigoth", (-4.02, 39.86), "КОРОЛЕВСТВО ВЕСТГОТОВ", 500, 710),
    ("andalus", (10.1, 35.68), "ХАЛИФАТ ОМЕЙЯДОВ", 690, 749), ("andalus", (-4.78, 37.88), "АЛЬ-АНДАЛУС", 711, 1230),
    ("andalus", (-7.99, 31.63), "АЛЬМОХАДЫ", 1147, 1230), ("andalus", (-3.6, 37.18), "ГРАНАДСКИЙ ЭМИРАТ", 1231, 1492),
    ("spain", (-5.84, 43.36), "АСТУРИЯ", 718, 924), ("spain", (-3.7, 42.34), "КАСТИЛИЯ", 925, 1229),
    ("spain", (-4.02, 39.86), "КАСТИЛИЯ", 1230, 1515), ("spain", (-3.7, 40.42), "ИСПАНИЯ", 1516, 2100),
    ("spain", (-99.13, 19.43), "НОВАЯ ИСПАНИЯ", 1521, 1821, 1800), ("spain", (-77.04, -12.05), "ПЕРУ", 1533, 1824, 1800),
    ("spain", (120.98, 14.6), "ФИЛИППИНЫ", 1565, 1898), ("spain", (-82.38, 23.13), "КУБА", 1826, 1898),
    ("spain", (4.35, 50.85), "НИДЕРЛАНДЫ", 1516, 1713), ("spain", (14.27, 40.85), "НЕАПОЛЬ", 1504, 1713),
    ("spain", (16.37, 48.21), "АВСТРИЯ", 1519, 1555),
    ("spain", (-5.37, 35.57), "ИСПАНСКОЕ МАРОККО", 1912, 1955), ("spain", (-13.2, 27.15), "ИСПАНСКАЯ САХАРА", 1884, 1975),
    ("leon", (-5.57, 42.6), "ЛЕОН", 910, 1229), ("aragon", (-0.88, 41.65), "АРАГОН", 1035, 1515),
    ("navarre", (-1.64, 42.82), "НАВАРРА", 824, 1512), ("portugal", (-8.43, 40.2), "ПОРТУГАЛИЯ", 1139, 2100),
    ("portugal", (-38.5, -12.97), "БРАЗИЛИЯ", 1530, 2100, 2500), ("morocco", (-5.0, 34.03), "МАРОККО", 1250, 2100),
    ("france", (2.35, 48.86), "ФРАНКИ", 500, 986), ("france", (2.35, 48.86), "ФРАНЦИЯ", 987, 2100),
    ("britain", (-0.13, 51.51), "АНГЛИЯ", 900, 1706), ("britain", (-0.13, 51.51), "ВЕЛИКОБРИТАНИЯ", 1707, 2100),
    ("netherlands", (4.9, 52.37), "СОЕДИНЁННЫЕ ПРОВИНЦИИ", 1581, 1794),
    ("netherlands", (4.9, 52.37), "НИДЕРЛАНДЫ", 1815, 2100),
    ("habsburg", (16.37, 48.21), "АВСТРИЯ", 1556, 2100),
    ("hre", (8.68, 50.11), "СВЯЩЕННАЯ РИМСКАЯ ИМПЕРИЯ", 962, 1805), ("papal", (12.48, 41.9), "ПАПСКОЕ ГОСУДАРСТВО", 754, 1870),
    ("venice", (12.33, 45.44), "ВЕНЕЦИЯ", 800, 1797), ("savoy", (7.69, 45.07), "САВОЙЯ", 1416, 1860),
    ("ottoman", (28.97, 41.01), "ОСМАНСКАЯ ИМПЕРИЯ", 1453, 1922),
    ("aztec", (-99.13, 19.43), "ДЕРЖАВА АЦТЕКОВ", 1428, 1521), ("inca", (-71.97, -13.53), "ИМПЕРИЯ ИНКОВ", 1438, 1533),
    ("usa", (-77.04, 38.9), "США", 1776, 2100),
    ("m0", (-99.13, 19.43), "МЕКСИКА", 1821, 2100), ("m1", (-74.07, 4.71), "ВЕЛИКАЯ КОЛУМБИЯ", 1819, 1831),
    ("m1", (-74.07, 4.71), "КОЛУМБИЯ", 1832, 2100), ("m3", (-77.04, -12.05), "ПЕРУ", 1821, 2100),
    ("m3", (-66.9, 10.48), "ВЕНЕСУЭЛА", 1830, 2100), ("m5", (-65.26, -19.04), "БОЛИВИЯ", 1825, 2100),
    ("m5", (-78.47, -0.18), "ЭКВАДОР", 1830, 2100), ("m2", (-70.67, -33.45), "ЧИЛИ", 1818, 2100),
    ("m4", (-58.38, -34.6), "АРГЕНТИНА", 1816, 2100), ("m4", (-90.51, 14.64), "ЦЕНТРАЛЬНАЯ АМЕРИКА", 1823, 1840),
    ("m1", (-57.58, -25.26), "ПАРАГВАЙ", 1811, 2100), ("m2", (-82.38, 23.13), "КУБА", 1899, 2100),
    ("m2", (9.77, 1.86), "ЭКВАТОРИАЛЬНАЯ ГВИНЕЯ", 1968, 2100),
]

# ---------- камеры ----------
IB = (-3.8, 40.0, 1450)
IB_W = (-4.0, 38.5, 2600)
IB_N = (-2.5, 42.2, 1400)
GRANADA_Z = (-3.8, 37.25, 480)
ASTURIAS_Z = (-5.4, 43.1, 520)
STRAIT = (-5.3, 36.4, 700)
GIB = (-5.35, 36.14, 200)
PALOS_Z = (-7.3, 36.9, 650)
MADRID_Z = (-4.0, 40.4, 420)
PORTUGAL_C = (-7.8, 39.6, 850)
WORLD = (5.0, 12.0, 40000)
WORLD_ATL = (-28.0, 8.0, 22000)
WORLD_AF = (15.0, -2.0, 24000)
ATLANTIC = (-38.0, 27.0, 9500)
AMERICAS = (-78.0, 6.0, 15500)
AM_ATL = (-45.0, 10.0, 15000)
CARIB = (-76.0, 19.5, 3300)
CARIB_W = (-82.0, 13.0, 5200)
HISP_Z = (-71.0, 19.0, 900)
PANAMA_Z = (-78.8, 8.6, 700)
PANAMA_W = (-79.0, 2.0, 3600)
GULF = (-90.0, 20.0, 2700)
MEXICO_C = (-98.4, 19.2, 1300)
VERACRUZ_Z = (-96.7, 19.3, 600)
TENOCH = (-99.1, 19.43, 140)
TENOCH_W = (-98.95, 19.4, 380)
NEW_SPAIN = (-96.0, 20.0, 4400)
NS_N = (-101.5, 21.8, 1500)
INCA_C = (-72.5, -15.0, 5000)
PERU_N = (-78.0, -6.0, 1500)
CAJAMARCA_Z = (-78.5, -7.17, 420)
PERU_C = (-75.0, -12.5, 1500)
CUSCO_W = (-72.5, -13.3, 900)
SAMERICA = (-62.0, -18.0, 9000)
SAM_S = (-67.0, -28.0, 3600)
ANDES_S = (-67.0, -18.0, 2600)
POTOSI_Z = (-65.75, -19.6, 420)
ANDES_C = (-69.6, -33.2, 900)
NSA = (-70.0, 5.0, 3600)
EUROPE = (5.0, 46.0, 3600)
EUROPE_W = (2.0, 45.0, 4600)
EUROPE_SE = (11.0, 43.5, 3400)
FR_N = (2.0, 47.0, 1900)
ITALY_C = (12.0, 42.0, 1600)
PAVIA_Z = (9.2, 45.3, 600)
MED_C = (7.0, 39.0, 2400)
GERMANY_C = (11.0, 50.5, 1300)
NETH = (4.8, 51.6, 650)
ROCROI_Z = (4.5, 50.0, 450)
LEPANTO_Z = (21.4, 38.35, 420)
ARMADA = (-4.0, 48.5, 2800)
CHANNEL_Z = (0.5, 50.6, 650)
ISLES = (-5.0, 54.5, 2700)
SILVER = (-45.0, 26.0, 11500)
PHIL = (122.0, 12.5, 2300)
MANILA_Z = (120.85, 14.55, 360)
PACIFIC_W = (140.0, 11.0, 6500)
CALIF = (-118.5, 34.0, 1900)
NA = (-95.0, 33.0, 5200)
NA_E = (-78.0, 38.5, 2400)
TRAFALGAR_Z = (-6.2, 36.25, 420)
CUBA_C = (-79.0, 21.6, 1700)
HAVANA_Z = (-82.37, 23.12, 160)
SANTIAGO_CU = (-75.9, 19.95, 300)
USA_CUBA = (-85.0, 30.0, 4200)
NW_AFRICA = (-7.0, 26.5, 4300)
MOROCCO_C = (-5.0, 34.6, 1300)
RIF_Z = (-3.6, 35.1, 420)
EQG_Z = (9.6, 2.6, 1100)
WSAHARA = (-12.5, 25.0, 1900)
CANARIES_C = (-9.5, 32.5, 2800)


def P(key, name, years):
    return ("p_" + key, name, years)


ISA_FER = P("isabella_ferdinand", "Изабелла и Фердинанд", "1451 – 1504 · 1452 – 1516")
COLUMBUS = P("columbus", "Христофор Колумб", "≈ 1451 – 1506")
VESPUCCI = P("vespucci", "Америго Веспуччи", "1454 – 1512")
CORTES = P("cortes", "Эрнан Кортес", "1485 – 1547")
MONTEZUMA = P("montezuma", "Монтесума II", "≈ 1466 – 1520")
PIZARRO = P("pizarro", "Франсиско Писарро", "≈ 1478 – 1541")
ATAHUALPA = P("atahualpa", "Атауальпа", "≈ 1502 – 1533")
CHARLES5 = P("charles5", "Карл V", "1500 – 1558")
MAGELLAN = P("magellan", "Фернан Магеллан", "1480 – 1521")
PHILIP2 = P("philip2", "Филипп II", "1527 – 1598")
DRAKE = P("drake", "Фрэнсис Дрейк", "≈ 1540 – 1596")
CHARLES2 = P("charles2", "Карл II", "1661 – 1700")
PHILIP5 = P("philip5", "Филипп V", "1683 – 1746")
NAPOLEON = P("napoleon", "Наполеон Бонапарт", "1769 – 1821")
BOLIVAR = P("bolivar", "Симон Боливар", "1783 – 1830")
SANMARTIN = P("sanmartin", "Хосе де Сан-Мартин", "1778 – 1850")

SP = "spain"
TORDES = ["_Тордес-С", "_Тордес-Ю"]
GALLEON = ["Акапулько", "_гал-1", "_гал-В", "|", "_гал-З", "Гуам", "Манила", "_гал-С1", "_гал-С2", "|", "_гал-С3",
           "_гал-С4", "Акапулько"]
MAG1 = ["Санлукар", "_Канары", "_Бразилия-мыс"]
MAG2 = ["_Бразилия-мыс", "_Рио", "_Патагония", "Магелланов пролив", "_Чили-море"]
MAG3 = ["_Чили-море", "_ТО-1", "_край-В", "|", "_край-З", "Гуам", "Мактан"]
MAG4 = ["Мактан", "_Молукки", "_Тимор", "_Инд-океан", "_мыс", "_Атл-ЮЗ", "_Атл-С", "Санлукар"]
MAG = MAG1 + MAG2[1:] + MAG3[1:] + MAG4[1:]
SILVER_RT = ["Веракрус", "Гавана", "_Флорида-пролив", "_Азоры", "Севилья"]
ARM1 = ["Лиссабон", "_Ла-Корунья", "_Ла-Манш", "Кале"]
ARM2 = ["Кале", "_Сев-море", "_Шотландия-С", "_Ирландия-З", "_Бискай", "_Сантандер"]
WORLD_T = ("ИСПАНСКАЯ ИМПЕРИЯ", (-30.0, 50.0))
STAT_IB = (-4.0, 44.3)  # место плашки над Пиренеями (Бискайский залив)
STAT_W = (-38.0, -32.0)  # место плашки на карте мира (Южная Атлантика)

SCENES = [
    # 1–16 хук
    {"cam": TENOCH_W, "layer": "1519", "badge": "08.11.1519", "labels": ["Теночтитлан"], "clip": "v_tenoch"},
    {"cam": TENOCH, "labels": ["Теночтитлан"], "stats": [("≈ 200 000", (-99.0, 19.5), "y")]},
    {"cam": TENOCH, "labels": ["Теночтитлан"], "inset": "i_tenochtitlan"},
    {"cam": TENOCH_W, "labels": ["Теночтитлан"], "portrait": CORTES,
     "units": [("army", SP, 1519, (-98.9, 19.3), 2, {"to": (-99.07, 19.4)})]},
    {"cam": TENOCH_W, "labels": ["Теночтитлан"], "portrait": CORTES, "stats": [("≈ 400", (-98.8, 19.55), "y")]},
    {"cam": MEXICO_C, "layer": "1519", "reveal": "1521", "reveal_dir": "e", "badge": "1521", "labels": ["Теночтитлан"],
     "units": [("fire", "x", 1521, (-99.13, 19.43), 3)]},
    {"cam": IB_W, "layer": "1479", "badge": "≈ 1490"},
    {"cam": IB, "labels": ["Гранада"], "marks": [("pulse", (-3.6, 37.18))]},
    {"cam": WORLD, "layer": "1600", "badge": "1600", "names_off": True, "labels": ["Мехико", "Манила"], "title": WORLD_T},
    {"cam": WORLD, "names_off": True, "labels": ["Брюссель"],
     "regions": [("ЕВРОПА", "", (15.0, 52.0)), ("АМЕРИКА", "", (-95.0, 40.0)), ("АЗИЯ", "", (95.0, 45.0)),
                 ("АФРИКА", "", (18.0, 5.0))]},
    {"cam": WORLD, "names_off": True, "stats": [("«НАД НЕЙ НЕ ЗАХОДИТ СОЛНЦЕ»", STAT_W, "y")]},
    {"cam": ANDES_S, "layer": "1600", "labels": ["Потоси"], "marks": [("pulse", (-65.75, -19.58))]},
    {"cam": IB, "layer": "1600", "labels": ["Мадрид"], "stats": [("БАНКРОТСТВО", STAT_IB, "y")]},
    {"cam": IB_W, "layer": "1479", "badge": "1479", "marks": [("?", (-4.0, 40.0))]},
    {"cam": WORLD, "layer": "1826", "badge": "1826", "marks": [("?", (-3.7, 40.4))]},
    {"cam": WORLD, "layer": "ALL", "badge": "1492 – 1975", "names_off": True, "title": WORLD_T},
    # 17–40 Пиренеи до Испании
    {"cam": IB_W, "layer": "700", "badge": "≈ 700", "labels": ["Толедо"]},
    {"cam": STRAIT, "badge": "711", "labels": ["Гибралтар"], "arrows": [("Танжер", "_Андалусия", 0.15)],
     "units": [("army", "andalus", 711, (-5.6, 35.5), 3, {"to": (-5.3, 36.6)})]},
    {"cam": IB_W, "layer": "700", "reveal": "720", "reveal_dir": "n", "badge": "711 – 720", "labels": ["Толедо", "Кордова"]},
    {"cam": IB, "layer": "720", "marks": [("pulse", (-5.6, 43.1))]},
    {"cam": ASTURIAS_Z, "badge": "722", "labels": ["Ковадонга", "Овьедо"], "marks": [("x", (-5.05, 43.31))]},
    {"cam": IB, "stats": [("РЕКОНКИСТА: 722 – 1492", STAT_IB, "y")]},
    {"cam": IB, "layer": "720", "reveal": "1160", "reveal_dir": "s", "badge": "≈ 1160"},
    {"cam": IB, "layer": "1160", "units": [("fire", "x", 1160, (-3.5, 39.5), 1), ("fire", "x", 1160, (-1.5, 41.9), 1)]},
    {"cam": IB, "badge": "1094", "labels": ["Валенсия"], "marks": [("pulse", (-0.38, 39.47))]},
    {"cam": IB, "badge": "1212", "labels": ["Лас-Навас-де-Толоса"], "marks": [("x", (-3.58, 38.29))],
     "units": [("army", SP, 1212, (-3.8, 39.4), 3, {"to": (-3.6, 38.6)}), ("army", "andalus", 1212, (-3.6, 37.7), 3)]},
    {"cam": IB, "layer": "1160", "reveal": "1300", "reveal_dir": "s", "badge": "≈ 1250", "labels": ["Гранада"]},
    {"cam": IB, "layer": "1300", "badge": "1469", "portrait": ISA_FER, "labels": ["Вальядолид"]},
    {"cam": IB, "portrait": ISA_FER, "labels": ["Толедо", "Сарагоса"]},
    {"cam": IB, "portrait": ISA_FER, "labels": ["Вальядолид"], "stats": [("18 И 17 ЛЕТ", STAT_IB, "y")]},
    {"cam": IB, "layer": "1300", "reveal": "1479", "reveal_dir": "e", "badge": "1479"},
    {"cam": IB, "names_off": True, "regions": [("КАСТИЛИЯ", "", (-4.2, 40.0)), ("АРАГОН", "", (-0.4, 41.4))]},
    {"cam": IB, "portrait": ISA_FER, "stats": [("«КАТОЛИЧЕСКИЕ КОРОЛИ»", STAT_IB, "y")]},
    {"cam": IB, "badge": "1478", "labels": ["Севилья"], "stats": [("ИНКВИЗИЦИЯ", STAT_IB, "y")]},
    {"cam": GRANADA_Z, "labels": ["Гранада"], "units": [("army", SP, 1482, (-3.9, 37.75), 3, {"to": (-3.68, 37.3)})]},
    {"cam": GRANADA_Z, "layer": "1479", "reveal": "1492", "reveal_dir": "s", "badge": "02.01.1492", "labels": ["Гранада"],
     "inset": "i_granada"},
    {"cam": IB, "layer": "1492", "stats": [("722 – 1492", STAT_IB, "y")]},
    {"cam": IB_W, "badge": "1492", "arrows": [("_Мадрид-с", "_Марокко", 0.15), ("_Мадрид-с", "_Португалия", -0.15, 0.3),
                                              ("_Мадрид-с", "_Средиземное", 0.12, 0.6)]},
    {"cam": ATLANTIC, "layer": "1492A", "marks": [("?", (-45.0, 28.0))]},
    {"cam": IB, "layer": "1492", "portrait": COLUMBUS, "labels": ["Гранада"]},
    # 41–64 Колумб
    {"cam": MED_C, "portrait": COLUMBUS, "labels": ["Генуя", "Палос"]},
    {"cam": WORLD, "layer": "1492A", "badge": "1492", "labels": ["Пекин", "Каликут"], "arrows": [("Палос", "_Запад", 0.12)],
     "marks": [("?", (-62.0, 26.0))]},
    {"cam": WORLD_AF, "labels": ["Лиссабон", "Каликут"],
     "route": ["Лиссабон", "_Зелёный мыс", "_Гвинея-море", "_Атл-Ю", "_мыс", "_Мозамбик", "Каликут"]},
    {"cam": ATLANTIC, "labels": ["Палос"], "arrows": [("Палос", "_Запад", 0.12)]},
    {"cam": WORLD, "stats": [("КОЛУМБ: ≈ 4 500 КМ ДО ЯПОНИИ", (-40.0, -18.0), "w"), ("НА ДЕЛЕ: ≈ 19 000 КМ", STAT_W, "y")]},
    {"cam": IB, "layer": "1492", "portrait": ISA_FER, "labels": ["Гранада"]},
    {"cam": PALOS_Z, "badge": "03.08.1492", "labels": ["Палос"],
     "units": [("ship", SP, 1492, (-7.0, 37.05), 3, {"to": (-8.4, 36.3)})]},
    {"cam": ATLANTIC, "layer": "1492A", "route": ["Палос", "_Канары", "_Атлантика-1"], "stats": [("≈ 70 ДНЕЙ", (-40.0, 20.0), "y")],
     "units": [("ship", SP, 1492, (-38.0, 27.0), 1)]},
    {"cam": CARIB, "badge": "12.10.1492", "labels": ["Сан-Сальвадор"], "inset": "i_columbus_landing",
     "marks": [("pulse", (-74.48, 24.06))]},
    {"cam": CARIB, "labels": ["Сан-Сальвадор"], "regions": [("КАРИБСКОЕ МОРЕ", "", (-75.0, 15.0))]},
    {"cam": WORLD, "labels": ["Сан-Сальвадор"], "marks": [("?", (-74.48, 24.06))]},
    {"cam": CARIB, "stats": [("«ИНДЕЙЦЫ»", (-76.0, 15.5), "y")]},
    {"cam": AMERICAS, "portrait": VESPUCCI, "regions": [("АМЕРИКА", "", (-98.0, 38.0)), ("АМЕРИКА", "", (-60.0, -12.0))]},
    {"cam": HISP_Z, "layer": "1492A", "reveal": "1496", "reveal_dir": "e", "badge": "1493 – 1504", "labels": ["Санто-Доминго"]},
    {"cam": ATLANTIC, "layer": "1496", "labels": ["Лиссабон", "Палос"]},
    {"cam": ATLANTIC, "badge": "1494", "labels": ["Тордесильяс"], "route": TORDES},
    {"cam": WORLD_ATL, "route": TORDES, "regions": [("← ИСПАНИИ", "", (-62.0, 32.0)), ("ПОРТУГАЛИИ →", "", (-30.0, 32.0))]},
    {"cam": SAMERICA, "layer": "1994h", "badge": "СЕГОДНЯ", "route": TORDES},
    {"cam": EUROPE_W, "layer": "1496", "badge": "1494", "labels": ["Лондон", "Париж"]},
    {"cam": CARIB, "layer": "1496", "reveal": "1513", "reveal_dir": "w", "badge": "1508 – 1511", "labels": ["Санто-Доминго"]},
    {"cam": CARIB, "units": [("fire", "x", 1510, (-70.5, 19.0), 2), ("fire", "x", 1512, (-77.5, 21.0), 2)]},
    {"cam": CARIB_W, "marks": [("?", (-97.0, 19.0)), ("?", (-77.0, 4.0))]},
    {"cam": PANAMA_Z, "badge": "1513", "arrows": [("_Дарьен", "_Сан-Мигель", 0.2)]},
    {"cam": PANAMA_Z, "inset": "i_balboa", "regions": [("ТИХИЙ ОКЕАН", "", (-79.4, 7.4))]},
    # 65–86 Кортес и ацтеки
    {"cam": GULF, "layer": "1519", "badge": "1519", "portrait": CORTES, "route": ["_Тринидад-Куба", "_Косумель", "Веракрус"]},
    {"cam": VERACRUZ_Z, "labels": ["Веракрус"], "stats": [("≈ 500 · 16 ЛОШАДЕЙ", (-96.6, 20.15), "y")]},
    {"cam": VERACRUZ_Z, "labels": ["Веракрус"], "inset": "i_ships_scuttled"},
    {"cam": MEXICO_C, "labels": ["Теночтитлан"]},
    {"cam": MEXICO_C, "labels": ["Теночтитлан", "Тласкала"]},
    {"cam": MEXICO_C, "labels": ["Теночтитлан"], "arrows": [("_дань-1", "Теночтитлан", 0.15), ("_дань-2", "Теночтитлан", -0.15, 0.3),
                                                          ("_дань-3", "Теночтитлан", 0.12, 0.6)]},
    {"cam": MEXICO_C, "labels": ["Тласкала"], "marks": [("pulse", (-98.24, 19.32))]},
    {"cam": MEXICO_C, "labels": ["Тласкала", "Теночтитлан"],
     "units": [("army", SP, 1519, (-97.9, 19.35), 1, {"to": (-98.7, 19.4)}), ("army", "tlax", 1519, (-97.9, 19.15), 4, {"to": (-98.7, 19.25)})]},
    {"cam": MEXICO_C, "labels": ["Тласкала"], "stats": [("МАЛИНЧЕ — ПЕРЕВОДЧИЦА", (-97.4, 20.4), "y")]},
    {"cam": TENOCH_W, "labels": ["Теночтитлан"], "marks": [("?", (-98.85, 19.3))]},
    {"cam": TENOCH_W, "badge": "11.1519", "portrait": MONTEZUMA, "labels": ["Теночтитлан"],
     "units": [("army", SP, 1519, (-98.95, 19.3), 2, {"to": (-99.1, 19.41)})]},
    {"cam": TENOCH, "portrait": MONTEZUMA, "labels": ["Теночтитлан"]},
    {"cam": TENOCH, "badge": "1520", "labels": ["Теночтитлан"], "units": [("fire", "x", 1520, (-99.13, 19.43), 3)]},
    {"cam": TENOCH_W, "labels": ["Теночтитлан"], "stats": [("«НОЧЬ ПЕЧАЛИ»", (-99.0, 19.62), "y")],
     "units": [("army", SP, 1520, (-99.13, 19.43), 2, {"to": (-99.3, 19.47)})]},
    {"cam": TENOCH_W, "badge": "1521", "labels": ["Теночтитлан"],
     "units": [("ship", SP, 1521, (-98.98, 19.45), 3, {"to": (-99.07, 19.43)})]},
    {"cam": TENOCH_W, "labels": ["Теночтитлан"], "stats": [("ОСПА", (-99.0, 19.62), "y")]},
    {"cam": MEXICO_C, "stats": [("ОСПА", (-98.4, 20.3), "y")], "units": [("fire", "x", 1520, (-99.13, 19.43), 2)]},
    {"cam": TENOCH, "labels": ["Теночтитлан"], "stats": [("≈ 3 МЕСЯЦА", (-99.05, 19.5), "y")],
     "units": [("fire", "x", 1521, (-99.13, 19.43), 3)]},
    {"cam": TENOCH_W, "layer": "1519", "reveal": "1521", "reveal_dir": "s", "badge": "13.08.1521", "labels": ["Теночтитлан"]},
    {"cam": TENOCH, "layer": "1521", "labels": ["Мехико"]},
    {"cam": NEW_SPAIN, "layer": "1521", "reveal": "1525", "reveal_dir": "e", "badge": "1521 – 1525", "labels": ["Мехико"]},
    {"cam": NEW_SPAIN, "layer": "1525", "labels": ["Мехико"],
     "arrows": [("Мехико", "_Калифорния", 0.15), ("Мехико", "_Гватемала", -0.15, 0.3)]},
    # 87–107 Писарро и инки
    {"cam": PANAMA_W, "labels": ["Панама"], "arrows": [("Панама", "_юг", 0.1)], "marks": [("?", (-78.0, -7.0))]},
    {"cam": PANAMA_W, "portrait": PIZARRO, "labels": ["Панама"]},
    {"cam": INCA_C, "labels": ["Куско"]},
    {"cam": INCA_C, "stats": [("≈ 4 000 КМ", (-84.0, -15.0), "y")]},
    {"cam": CUSCO_W, "labels": ["Куско"], "inset": "i_inca_road"},
    {"cam": INCA_C, "units": [("fire", "x", 1530, (-78.5, -1.5), 2), ("fire", "x", 1531, (-73.5, -12.0), 2)]},
    {"cam": INCA_C, "portrait": ATAHUALPA, "labels": ["Кито", "Куско"],
     "units": [("army", "inca", 1531, (-78.47, -0.4), 3, {"to": (-73.0, -12.5)})]},
    {"cam": PANAMA_W, "badge": "1532", "route": ["Панама", "_Тумбес", "Кахамарка"], "stats": [("≈ 170", (-84.0, -2.0), "y")]},
    {"cam": CAJAMARCA_Z, "labels": ["Кахамарка"], "portrait": ATAHUALPA},
    {"cam": CAJAMARCA_Z, "labels": ["Кахамарка"], "units": [("army", "inca", 1532, (-78.25, -6.95), 4, {"to": (-78.48, -7.13)})]},
    {"cam": CAJAMARCA_Z, "badge": "16.11.1532", "labels": ["Кахамарка"],
     "units": [("army", SP, 1532, (-78.65, -7.3), 2, {"to": (-78.53, -7.18)}), ("fire", "x", 1532, (-78.52, -7.16), 2)]},
    {"cam": CAJAMARCA_Z, "labels": ["Кахамарка"], "inset": "i_gold_room"},
    {"cam": CAJAMARCA_Z, "badge": "1533", "labels": ["Кахамарка"], "marks": [("x", (-78.52, -7.16))]},
    {"cam": INCA_C, "layer": "1525", "reveal": "1533", "reveal_dir": "s", "badge": "1533", "labels": ["Кахамарка", "Куско"],
     "arrows": [("Кахамарка", "Куско", 0.15)]},
    {"cam": PERU_C, "layer": "1533", "badge": "1535", "labels": ["Лима", "Куско"], "marks": [("pulse", (-77.04, -12.05))]},
    {"cam": PERU_C, "labels": ["Куско"], "stats": [("1533 – 1572", (-79.5, -14.5), "y")],
     "units": [("fire", "x", 1536, (-73.2, -13.1), 2)]},
    {"cam": PERU_C, "badge": "1541", "labels": ["Лима"], "marks": [("x", (-77.04, -12.05))]},
    {"cam": AMERICAS, "layer": "1550", "badge": "1550", "labels": ["Мехико", "Лима"]},
    {"cam": AMERICAS, "marks": [("?", (-65.75, -19.58))]},
    {"cam": SAM_S, "badge": "1541", "labels": ["Лима", "Сантьяго"], "arrows": [("Куско", "Сантьяго", 0.15)]},
    {"cam": SAMERICA, "badge": "1541 – 1542", "stats": [("ЭЛЬДОРАДО?", (-62.0, 7.0), "y")],
     "route": ["Кито", "_Напо", "_Амазонка-1", "_Амазонка-2", "_Амазонка-3", "_устье"]},
    # 108–129 Карл V
    {"cam": EUROPE, "layer": "1516a", "badge": "1516"},
    {"cam": EUROPE, "portrait": CHARLES5},
    {"cam": EUROPE, "layer": "1516a", "reveal": "1516b", "reveal_dir": "e", "labels": ["Неаполь"],
     "regions": [("КАСТИЛИЯ", "", (-4.2, 40.2)), ("АРАГОН", "", (-0.4, 41.6))]},
    {"cam": EUROPE, "layer": "1516b", "reveal": "1516c", "reveal_dir": "s", "labels": ["Брюссель"]},
    {"cam": EUROPE, "layer": "1516c", "reveal": "1519e", "reveal_dir": "w", "labels": ["Вена"]},
    {"cam": EUROPE, "layer": "1519e", "reveal": "1519h", "reveal_dir": "e", "badge": "1519", "portrait": CHARLES5},
    {"cam": EUROPE, "layer": "1519h", "stats": [("19 ЛЕТ", (-12.0, 49.0), "y")]},
    {"cam": EUROPE, "labels": ["Париж"], "marks": [("pulse", (2.35, 47.2))]},
    {"cam": PAVIA_Z, "badge": "1525", "labels": ["Павия", "Милан"], "marks": [("x", (9.16, 45.19))],
     "units": [("army", SP, 1525, (9.45, 45.0), 3, {"to": (9.22, 45.17)}), ("army", "france", 1525, (8.95, 45.3), 3)]},
    {"cam": ITALY_C, "badge": "1527", "labels": ["Рим"], "units": [("fire", "x", 1527, (12.48, 41.9), 3)]},
    {"cam": MED_C, "badge": "1535", "labels": ["Барселона", "Тунис"], "arrows": [("Барселона", "Тунис", 0.15)],
     "units": [("ship", SP, 1535, (5.0, 40.0), 3, {"to": (9.6, 37.4)})]},
    {"cam": GERMANY_C, "badge": "1517", "labels": ["Виттенберг"], "marks": [("pulse", (12.65, 51.87))],
     "stats": [("РЕФОРМАЦИЯ", (11.0, 54.4), "y")]},
    {"cam": EUROPE_SE, "badge": "1529", "labels": ["Вена"],
     "units": [("army", "ottoman", 1529, (18.6, 46.4), 3, {"to": (16.6, 48.1)}), ("ship", "ottoman", 1529, (5.5, 38.6), 2, {"to": (1.5, 39.3)})]},
    {"cam": WORLD, "layer": "1519h", "badge": "1519"},
    {"cam": WORLD, "portrait": MAGELLAN, "labels": ["Санлукар"], "route": MAG1},
    {"cam": SAMERICA, "labels": ["Магелланов пролив"], "route": MAG2, "badge": "1520"},
    {"cam": WORLD, "route": MAG3, "stats": [("ГОЛОД", (-120.0, -35.0), "y")]},
    {"cam": PHIL, "badge": "1521", "labels": ["Мактан"], "marks": [("x", (123.97, 10.3))]},
    {"cam": WORLD, "badge": "1522", "route": MAG4, "stats": [("18", STAT_W, "y")]},
    {"cam": WORLD, "route": MAG, "stats": [("1519 – 1522", STAT_W, "y")]},
    {"cam": IB, "layer": "1555", "badge": "1556", "labels": ["Юсте"], "portrait": CHARLES5},
    {"cam": EUROPE, "layer": "1555", "reveal": "1556", "reveal_dir": "e", "labels": ["Вена", "Мадрид"]},
    # 130–150 Серебро
    {"cam": ANDES_S, "layer": "1556", "badge": "1545"},
    {"cam": POTOSI_Z, "badge": "1545", "labels": ["Потоси"], "inset": "i_cerro_rico"},
    {"cam": POTOSI_Z, "labels": ["Потоси"], "stats": [("СЕРРО-РИКО", (-65.6, -19.3), "y")]},
    {"cam": POTOSI_Z, "badge": "≈ 1600", "labels": ["Потоси"], "stats": [("≈ 160 000", (-65.6, -19.3), "y")]},
    {"cam": ANDES_S, "labels": ["Потоси", "Куско"], "stats": [("МИТА", (-71.5, -21.0), "y")],
     "arrows": [("_мита-1", "Потоси", 0.1), ("_мита-2", "Потоси", -0.15, 0.3)]},
    {"cam": POTOSI_Z, "labels": ["Потоси"], "marks": [("x", (-65.75, -19.62))]},
    {"cam": NS_N, "badge": "1546", "labels": ["Сакатекас", "Мехико"], "marks": [("pulse", (-102.58, 22.77))]},
    {"cam": WORLD, "stats": [("> 50 % СЕРЕБРА МИРА", STAT_W, "y")]},
    {"cam": SILVER, "badge": "1566 – 1790", "route": SILVER_RT, "units": [("ship", SP, 1600, (-60.0, 31.0), 3, {"to": (-30.0, 37.0)})]},
    {"cam": SILVER, "labels": ["Гавана", "Севилья"], "route": SILVER_RT},
    {"cam": SILVER, "route": SILVER_RT,
     "units": [("ship", "britain", 1580, (-70.0, 27.0), 1), ("ship", "france", 1580, (-55.0, 31.0), 1),
               ("ship", "netherlands", 1600, (-40.0, 34.0), 1)]},
    {"cam": WORLD, "labels": ["Акапулько", "Манила"], "route": GALLEON},
    {"cam": PHIL, "layer": "1556", "reveal": "1571", "reveal_dir": "s", "badge": "1565"},
    {"cam": MANILA_Z, "layer": "1571", "badge": "1571", "labels": ["Манила"], "inset": "i_galleon"},
    {"cam": WORLD, "labels": ["Севилья", "Мехико", "Манила", "Пекин"], "route": GALLEON},
    {"cam": WORLD, "inset": "i_peso", "stats": [("ПЕСО — «ВОСЬМЁРКА»", STAT_W, "y")]},
    {"cam": WORLD, "regions": [("КИТАЙ", "", (105.0, 33.0)), ("ИНДИЯ", "", (78.0, 21.0)), ("СЕВЕРНАЯ АМЕРИКА", "", (-98.0, 44.0))]},
    {"cam": EUROPE, "layer": "1571"},
    {"cam": EUROPE, "stats": [("«РЕВОЛЮЦИЯ ЦЕН»", (-12.0, 49.0), "y")]},
    {"cam": EUROPE, "labels": ["Севилья", "Генуя", "Аугсбург"],
     "arrows": [("Севилья", "Генуя", 0.15), ("Севилья", "Аугсбург", -0.12, 0.4)]},
    {"cam": EUROPE, "labels": ["Севилья", "Антверпен", "Лондон"],
     "arrows": [("Антверпен", "Севилья", 0.12), ("Лондон", "Севилья", -0.12, 0.3), ("_Франция-ц", "Севилья", 0.1, 0.6)]},
    # 151–179 Филипп II
    {"cam": IB, "badge": "1556", "portrait": PHILIP2, "labels": ["Мадрид"]},
    {"cam": IB, "portrait": PHILIP2, "labels": ["Мадрид"]},
    {"cam": MADRID_Z, "labels": ["Эскориал", "Мадрид"], "inset": "i_escorial"},
    {"cam": MADRID_Z, "badge": "1561", "labels": ["Мадрид", "Толедо"], "marks": [("pulse", (-3.7, 40.42))]},
    {"cam": EUROPE, "badge": "1570"},
    {"cam": EUROPE, "stats": [("ТЕРЦИИ", (-12.0, 49.0), "y")], "units": [("army", SP, 1570, (4.4, 50.7), 3)]},
    {"cam": IB, "labels": ["Мадрид", "Севилья", "Толедо"], "stats": [("«ЗОЛОТОЙ ВЕК»", STAT_IB, "y")]},
    {"cam": LEPANTO_Z, "badge": "07.10.1571", "labels": ["Лепанто"],
     "units": [("ship", SP, 1571, (20.95, 38.22), 3, {"to": (21.25, 38.28)}), ("ship", "ottoman", 1571, (21.62, 38.3), 3),
               ("fire", "x", 1571, (21.4, 38.27), 2)]},
    {"cam": LEPANTO_Z, "labels": ["Лепанто"], "stats": [("СЕРВАНТЕС", (21.0, 38.75), "y")]},
    {"cam": PORTUGAL_C, "badge": "1580", "labels": ["Лиссабон"]},
    {"cam": IB, "layer": "1571", "reveal": "1580", "reveal_dir": "w", "badge": "1580", "labels": ["Лиссабон", "Мадрид"],
     "units": [("army", SP, 1580, (-6.6, 38.9), 3, {"to": (-8.8, 38.8)})]},
    {"cam": WORLD, "layer": "1580", "labels": ["Луанда", "Гоа", "Малакка"]},
    {"cam": WORLD, "layer": "1600", "badge": "1600", "names_off": True},
    {"cam": WORLD, "names_off": True, "stats": [("«НАД НЕЙ НЕ ЗАХОДИТ СОЛНЦЕ»", STAT_W, "y")]},
    {"cam": NETH, "layer": "1571", "badge": "1566", "labels": ["Брюссель", "Амстердам"]},
    {"cam": NETH, "labels": ["Амстердам", "Антверпен"], "stats": [("ПРОТЕСТАНТЫ", (3.6, 53.0), "y")]},
    {"cam": NETH, "labels": ["Брюссель"], "units": [("fire", "x", 1567, (4.4, 51.22), 2)]},
    {"cam": NETH, "badge": "1568", "stats": [("80 ЛЕТ", (3.6, 53.0), "y")],
     "units": [("army", "netherlands", 1568, (5.6, 52.4), 3), ("army", SP, 1568, (4.5, 50.8), 3)]},
    {"cam": NETH, "layer": "1571", "reveal": "1581", "reveal_dir": "n", "badge": "1581", "labels": ["Амстердам", "Брюссель"]},
    {"cam": CHANNEL_Z, "layer": "1581", "labels": ["Лондон"], "arrows": [("Лондон", "Антверпен", 0.15)]},
    {"cam": SILVER, "portrait": DRAKE, "units": [("ship", "britain", 1580, (-68.0, 21.0), 2, {"to": (-76.0, 17.0)})]},
    {"cam": ARMADA, "labels": ["Лондон", "Лиссабон"]},
    {"cam": ARMADA, "badge": "1588", "route": ARM1, "stats": [("≈ 130 КОРАБЛЕЙ", (-13.0, 46.5), "y")]},
    {"cam": CHANNEL_Z, "labels": ["Кале"], "inset": "i_fireships",
     "units": [("ship", SP, 1588, (1.6, 51.08), 3), ("fire", "x", 1588, (1.75, 51.1), 2), ("ship", "britain", 1588, (1.0, 50.8), 2)]},
    {"cam": ISLES, "route": ARM2, "marks": [("x", (-10.2, 53.5))]},
    {"cam": ISLES, "stats": [("≈ ПОЛОВИНА", (-16.0, 50.0), "y")]},
    {"cam": EUROPE, "layer": "1581"},
    {"cam": IB, "labels": ["Мадрид"], "stats": [("БАНКРОТСТВО × 4", STAT_IB, "y")]},
    {"cam": IB, "portrait": PHILIP2, "labels": ["Мадрид"]},
    # 180–196 Закат
    {"cam": WORLD, "layer": "1600", "badge": "1598"},
    {"cam": IB, "labels": ["Мадрид"], "stats": [("ФАВОРИТЫ", STAT_IB, "y")]},
    {"cam": EUROPE, "layer": "1600"},
    {"cam": IB_W, "badge": "1609", "labels": ["Валенсия"],
     "arrows": [("Валенсия", "_Оран", 0.15), ("Севилья", "_Марокко", -0.12, 0.3), ("_Тортоса", "_Алжир", 0.12, 0.6)]},
    {"cam": IB_W, "stats": [("≈ 300 000", (-4.0, 44.0), "y")]},
    {"cam": IB, "labels": ["Валенсия", "Сарагоса"], "marks": [("x", (-0.6, 39.2)), ("x", (-1.3, 41.2))]},
    {"cam": EUROPE, "badge": "1618", "labels": ["Прага"], "marks": [("pulse", (14.42, 50.08))]},
    {"cam": EUROPE, "units": [("army", SP, 1620, (6.0, 50.2), 2), ("army", "habsburg", 1620, (13.0, 49.2), 2),
                              ("army", "netherlands", 1620, (5.6, 52.3), 2), ("army", "france", 1635, (2.5, 48.3), 2)]},
    {"cam": IB, "badge": "1640", "labels": ["Барселона", "Лиссабон"],
     "units": [("fire", "x", 1640, (2.17, 41.39), 2), ("fire", "x", 1640, (-9.14, 38.72), 2)]},
    {"cam": WORLD_ATL, "layer": "1600", "reveal": "1640", "reveal_dir": "w", "badge": "1640"},
    {"cam": ROCROI_Z, "layer": "1640", "badge": "1643", "labels": ["Рокруа"], "marks": [("x", (4.52, 49.93))],
     "units": [("army", "france", 1643, (4.3, 49.78), 3, {"to": (4.48, 49.9)}), ("army", SP, 1643, (4.65, 50.06), 3)]},
    {"cam": NETH, "badge": "1648", "labels": ["Амстердам"], "stats": [("МЮНСТЕРСКИЙ МИР", (3.6, 53.0), "y")]},
    {"cam": FR_N, "layer": "1640", "reveal": "1659", "reveal_dir": "n", "badge": "1659",
     "stats": [("ПИРЕНЕЙСКИЙ МИР", (-5.0, 46.5), "y")]},
    {"cam": IB, "layer": "1659", "badge": "1665", "portrait": CHARLES2, "labels": ["Мадрид"]},
    {"cam": IB, "portrait": CHARLES2, "stats": [("«ОКОЛДОВАННЫЙ»", STAT_IB, "y")]},
    {"cam": EUROPE, "layer": "1700", "badge": "1700", "marks": [("?", (-3.7, 40.4))]},
    {"cam": EUROPE, "labels": ["Париж"], "marks": [("pulse", (2.35, 47.2))]},
    # 197–205 Война за наследство
    {"cam": EUROPE, "badge": "1700", "portrait": PHILIP5, "labels": ["Мадрид", "Париж"], "arrows": [("Париж", "Мадрид", 0.12)]},
    {"cam": EUROPE, "regions": [("ФРАНЦИЯ + ИСПАНИЯ?", "", (-1.0, 44.2))]},
    {"cam": EUROPE, "badge": "1701 – 1714",
     "units": [("army", "britain", 1704, (5.0, 50.3), 2), ("army", "habsburg", 1704, (10.5, 48.6), 2),
               ("army", "france", 1704, (3.0, 48.0), 2), ("army", SP, 1705, (-3.0, 41.0), 2)]},
    {"cam": EUROPE, "labels": ["Лондон", "Амстердам", "Вена"],
     "units": [("army", "britain", 1704, (5.0, 50.3), 2), ("army", "habsburg", 1704, (10.5, 48.6), 2),
               ("army", "france", 1704, (3.0, 48.0), 2), ("army", SP, 1705, (-3.0, 41.0), 2)]},
    {"cam": GIB, "badge": "1704", "labels": ["Гибралтар"], "units": [("ship", "britain", 1704, (-5.2, 36.03), 3, {"to": (-5.32, 36.11)})]},
    {"cam": EUROPE, "layer": "1700", "reveal": "1714", "reveal_dir": "e", "badge": "1713", "labels": ["Утрехт"]},
    {"cam": EUROPE, "layer": "1714", "labels": ["Брюссель", "Милан", "Неаполь"]},
    {"cam": IB, "labels": ["Гибралтар", "Менорка"], "marks": [("pulse", (-5.35, 36.14))]},
    {"cam": WORLD, "layer": "1714", "badge": "1714"},
    # 206–219 Бурбоны
    {"cam": AMERICAS, "badge": "1714 – 1759"},
    {"cam": SAMERICA, "regions": [("НОВАЯ ГРАНАДА", "1739", (-72.0, 4.0)), ("ПЕРУ", "", (-74.0, -11.0)),
                                  ("РИО-ДЕ-ЛА-ПЛАТА", "1776", (-62.0, -28.0))]},
    {"cam": AM_ATL, "labels": ["Кадис", "Гавана"], "arrows": [("Кадис", "Гавана", 0.12), ("Барселона", "_Карибы", 0.15, 0.3)]},
    {"cam": NA, "layer": "1714", "reveal": "1763", "reveal_dir": "e", "badge": "1762", "labels": ["Новый Орлеан"]},
    {"cam": CALIF, "layer": "1763", "badge": "1769", "route": ["Сан-Диего", "Лос-Анджелес", "Сан-Франциско"]},
    {"cam": CALIF, "badge": "1769 – 1781", "labels": ["Сан-Диего", "Лос-Анджелес", "Сан-Франциско"]},
    {"cam": AMERICAS, "layer": "1763", "reveal": "1790", "reveal_dir": "s", "badge": "1790",
     "stats": [("≈ 13 000 000 КМ²", (-42.0, -28.0), "y")]},
    {"cam": AMERICAS, "labels": ["Сан-Франциско", "Буэнос-Айрес"]},
    {"cam": AMERICAS},
    {"cam": SAMERICA, "labels": ["Лима", "Буэнос-Айрес"], "stats": [("КРЕОЛЫ", (-40.0, -28.0), "y")]},
    {"cam": AM_ATL, "labels": ["Мадрид", "Мехико", "Лима"], "arrows": [("Мадрид", "Мехико", 0.15), ("Мадрид", "Лима", -0.12, 0.3)]},
    {"cam": NA_E, "badge": "1776", "labels": ["Филадельфия"], "units": [("fire", "x", 1776, (-75.16, 39.95), 2)]},
    {"cam": PERU_C, "badge": "1780", "labels": ["Куско"], "units": [("fire", "x", 1780, (-71.4, -14.15), 3)]},
    {"cam": PERU_C, "badge": "1781", "labels": ["Куско"], "marks": [("x", (-71.97, -13.53))]},
    # 220–239 Наполеон и распад
    {"cam": EUROPE, "layer": "1790", "badge": "1805"},
    {"cam": TRAFALGAR_Z, "badge": "21.10.1805", "labels": ["Трафальгар", "Кадис"],
     "units": [("ship", "britain", 1805, (-6.5, 36.2), 3), ("ship", SP, 1805, (-6.2, 36.3), 2), ("ship", "france", 1805, (-6.15, 36.08), 2),
               ("fire", "x", 1805, (-6.3, 36.18), 2)]},
    {"cam": ATLANTIC, "route": ["Кадис", "_Азоры", "Гавана"], "marks": [("x", (-30.0, 33.0))]},
    {"cam": IB_N, "badge": "1808", "labels": ["Байонна", "Мадрид"], "portrait": NAPOLEON, "arrows": [("Мадрид", "Байонна", 0.1)]},
    {"cam": IB, "layer": "1790", "reveal": "1808", "reveal_dir": "s", "badge": "1808", "labels": ["Мадрид"],
     "stats": [("ЖОЗЕФ БОНАПАРТ", STAT_IB, "y")]},
    {"cam": IB, "units": [("fire", "x", 1808, (-3.7, 40.42), 2), ("army", SP, 1808, (-5.6, 38.8), 2),
                          ("army", "france", 1808, (-2.8, 41.6), 2)]},
    {"cam": IB, "stats": [("GUERRILLA", STAT_IB, "y")]},
    {"cam": AMERICAS, "layer": "1808", "marks": [("?", (-68.0, -2.0))]},
    {"cam": AMERICAS, "badge": "1810", "labels": ["Каракас", "Буэнос-Айрес", "Богота", "Сантьяго"],
     "units": [("fire", "x", 1810, (-66.9, 10.48), 1), ("fire", "x", 1810, (-58.38, -34.6), 1),
               ("fire", "x", 1810, (-74.07, 4.71), 1), ("fire", "x", 1810, (-70.67, -33.45), 1)]},
    {"cam": NS_N, "badge": "16.09.1810", "labels": ["Долорес", "Мехико"], "units": [("fire", "x", 1810, (-100.93, 21.16), 2)]},
    {"cam": AMERICAS, "stats": [("1810 – 1825", (-42.0, -28.0), "y")]},
    {"cam": NSA, "portrait": BOLIVAR, "labels": ["Каракас", "Богота"],
     "units": [("army", "rebel", 1819, (-68.5, 7.5), 3, {"to": (-73.5, 5.0)})]},
    {"cam": SAM_S, "portrait": SANMARTIN, "labels": ["Буэнос-Айрес", "Сантьяго"]},
    {"cam": ANDES_C, "badge": "1817", "labels": ["Мендоса", "Сантьяго"], "arrows": [("Мендоса", "Сантьяго", 0.25)]},
    {"cam": NEW_SPAIN, "layer": "1808", "reveal": "1821", "reveal_dir": "s", "badge": "1821", "labels": ["Мехико"]},
    {"cam": PERU_C, "layer": "1821", "badge": "09.12.1824", "labels": ["Аякучо", "Лима"], "marks": [("x", (-74.22, -13.16))]},
    {"cam": AMERICAS, "layer": "1821", "reveal": "1826", "reveal_dir": "s", "badge": "1826"},
    {"cam": SAMERICA, "layer": "1826", "portrait": BOLIVAR},
    {"cam": WORLD, "layer": "1826", "badge": "1830", "labels": ["Гавана", "Сан-Хуан", "Манила"]},
    {"cam": AMERICAS, "stats": [("15 ЛЕТ", (-42.0, -28.0), "y")]},
    # 240–256 1898
    {"cam": IB, "layer": "1898", "badge": "XIX", "units": [("fire", "x", 1835, (-3.7, 40.42), 2), ("fire", "x", 1840, (-1.6, 42.8), 2)]},
    {"cam": CUBA_C, "labels": ["Гавана"], "stats": [("САХАР · ТАБАК", (-79.5, 24.3), "y")]},
    {"cam": CUBA_C, "badge": "1868 – 1898", "units": [("fire", "x", 1868, (-77.0, 20.6), 2), ("fire", "x", 1895, (-75.9, 20.3), 2)]},
    {"cam": CUBA_C, "badge": "1895", "stats": [("ЛАГЕРЯ", (-79.5, 24.3), "y")]},
    {"cam": USA_CUBA, "labels": ["Вашингтон", "Гавана"]},
    {"cam": HAVANA_Z, "badge": "15.02.1898", "labels": ["Гавана"], "inset": "i_maine",
     "units": [("fire", "x", 1898, (-82.35, 23.14), 2)]},
    {"cam": HAVANA_Z, "labels": ["Гавана"], "marks": [("?", (-82.35, 23.14))]},
    {"cam": USA_CUBA, "badge": "04 – 08.1898", "stats": [("< 4 МЕСЯЦЕВ", (-91.0, 24.0), "y")]},
    {"cam": USA_CUBA, "stats": [("“REMEMBER THE MAINE!”", (-91.0, 24.0), "y")]},
    {"cam": MANILA_Z, "badge": "01.05.1898", "labels": ["Манила"],
     "units": [("ship", "usa", 1898, (120.7, 14.5), 3, {"to": (120.85, 14.53)}), ("ship", SP, 1898, (120.9, 14.48), 2),
               ("fire", "x", 1898, (120.9, 14.47), 2)]},
    {"cam": SANTIAGO_CU, "badge": "03.07.1898", "labels": ["Сантьяго-де-Куба"],
     "units": [("ship", "usa", 1898, (-75.85, 19.88), 3), ("ship", SP, 1898, (-75.95, 19.93), 2, {"to": (-76.2, 19.9)}),
               ("fire", "x", 1898, (-76.15, 19.91), 2)]},
    {"cam": CUBA_C, "layer": "1898", "reveal": "1899", "reveal_dir": "e", "badge": "10.12.1898",
     "stats": [("ПАРИЖСКИЙ МИР", (-79.5, 24.3), "y")]},
    {"cam": WORLD, "layer": "1899", "labels": ["Сан-Хуан", "Гуам", "Манила"]},
    {"cam": PACIFIC_W, "badge": "1899", "labels": ["Гуам"],
     "regions": [("КАРОЛИНСКИЕ ОСТРОВА", "", (150.0, 7.0)), ("МАРИАНСКИЕ ОСТРОВА", "", (145.7, 17.5))]},
    {"cam": IB, "layer": "1899", "badge": "1898", "stats": [("«КАТАСТРОФА»", STAT_IB, "y")]},
    {"cam": AMERICAS, "stats": [("1492 – 1898", (-42.0, -28.0), "y")]},
    {"cam": IB, "stats": [("«ПОКОЛЕНИЕ 98-ГО ГОДА»", STAT_IB, "y")]},
    # 257–265 Африка
    {"cam": NW_AFRICA, "layer": "1899", "reveal": "1912", "reveal_dir": "s", "badge": "1912"},
    {"cam": MOROCCO_C, "layer": "1912", "labels": ["Тетуан", "Сеута", "Мелилья"]},
    {"cam": RIF_Z, "badge": "1921", "labels": ["Анваль", "Мелилья"], "marks": [("x", (-3.62, 35.12))],
     "units": [("army", "rebel", 1921, (-3.95, 35.1), 3, {"to": (-3.66, 35.12)})]},
    {"cam": RIF_Z, "badge": "1921 – 1926", "labels": ["Мелилья"]},
    {"cam": IB, "badge": "1936 – 1939", "units": [("fire", "x", 1936, (-3.7, 40.42), 3), ("fire", "x", 1937, (-2.9, 43.26), 2)]},
    {"cam": MOROCCO_C, "layer": "1912", "reveal": "1956", "reveal_dir": "e", "badge": "1956"},
    {"cam": EQG_Z, "layer": "1956", "reveal": "1968", "reveal_dir": "e", "badge": "1968", "labels": ["Малабо"]},
    {"cam": WSAHARA, "layer": "1968", "reveal": "1975", "reveal_dir": "s", "badge": "1975", "labels": ["Эль-Аюн"]},
    {"cam": CANARIES_C, "layer": "1994", "badge": "СЕГОДНЯ", "labels": ["Сеута", "Мелилья", "Лас-Пальмас"]},
    # 266–281 Наследие
    {"cam": WORLD, "layer": "ALL", "badge": "1492 – 1975", "names_off": True, "title": WORLD_T},
    {"cam": WORLD, "names_off": True, "labels": ["Севилья", "Мехико", "Манила"], "route": GALLEON},
    {"cam": AMERICAS, "names_off": True},
    {"cam": AMERICAS, "names_off": True, "labels": ["Мехико", "Лима", "Буэнос-Айрес"]},
    {"cam": WORLD, "layer": "1994h", "badge": "СЕГОДНЯ", "stats": [("≈ 500 000 000", STAT_W, "y")]},
    {"cam": WORLD, "stats": [("20 СТРАН", STAT_W, "y")]},
    {"cam": WORLD, "stats": [("1 ИЗ 12", STAT_W, "y")]},
    {"cam": AMERICAS, "labels": ["Мехико", "Богота", "Лима", "Буэнос-Айрес"]},
    {"cam": EUROPE, "layer": "1994", "labels": ["Мадрид"]},
    {"cam": WORLD, "layer": "ALL", "badge": "1492 – 1975", "names_off": True, "marks": [("?", (-3.7, 40.4))]},
    {"cam": TENOCH_W, "layer": "1519", "badge": "1519", "labels": ["Теночтитлан"],
     "units": [("army", SP, 1519, (-98.9, 19.3), 1, {"to": (-99.05, 19.4)}), ("army", "tlax", 1519, (-98.9, 19.22), 4, {"to": (-99.05, 19.33)})]},
    {"cam": WORLD, "layer": "1826", "badge": "1826", "marks": [("?", (-3.7, 40.4))]},
    {"cam": EUROPE, "layer": "1600", "badge": "1600",
     "units": [("army", SP, 1600, (4.6, 50.6), 2), ("ship", SP, 1600, (-8.0, 46.0), 2), ("army", SP, 1600, (9.5, 45.0), 2)]},
    {"cam": IB, "layer": "1994", "badge": "СЕГОДНЯ"},
    {"cam": WORLD, "layer": "ALL", "badge": "1492 – 1975", "names_off": True, "title": WORLD_T, "marks": [("?", (-3.7, 40.4))]},
    {"cam": WORLD, "names_off": True},
]

SCENES = [{k: v for k, v in s.items() if v is not None} for s in SCENES]
assert len(SCENES) == 281, len(SCENES)
