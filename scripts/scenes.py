"""Сцены «Османской империи» (script/script.md): по одной на фразу, в том же порядке.

Поля сцены: cam (lon, lat, ширина_км), layer, reveal (+reveal_dir e/w/s/n), badge, labels, arrows, route, marks,
title, portrait, inset, clip, regions, stats, units, names_off. Не заданные cam/layer/badge наследуются.

Базовые карты aourednik/historical-basemaps для османских земель грубые (Крит османский в 1500, Венгрия целиком
в 1530, Йемен в 1683). Поэтому владения османов на каждом этапе собраны вручную из областей по историческим
атласам; из базовых карт берутся только соседи (Византия 1300, мамлюки 1500, Сефевиды, Габсбурги, Польша…).
"""
import re


def names(*ns):
    return r"^(?:%s)(?: <|$)" % "|".join(re.escape(n) for n in ns)


N = None

CITY = {
    "Сёгют": (30.18, 40.02), "Бурса": (29.06, 40.19), "Никея": (29.72, 40.43), "Никомедия": (29.92, 40.77),
    "Галлиполи": (26.67, 40.41), "Эдирне": (26.56, 41.68), "Константинополь": (28.97, 41.01),
    "Стамбул": (28.97, 41.01), "Косово поле": (21.1, 42.73), "Никополь": (24.9, 43.7), "Анкара": (32.85, 39.93),
    "Варна": (27.91, 43.21), "Трапезунд": (39.72, 41.0), "Отранто": (18.49, 40.15),
    "Рим": (12.48, 41.9), "Румелихисар": (29.06, 41.09), "Чалдыран": (44.0, 39.1), "Тебриз": (46.29, 38.08),
    "Мардж-Дабик": (37.3, 36.53), "Алеппо": (37.16, 36.2), "Каир": (31.24, 30.04), "Мекка": (39.83, 21.42),
    "Медина": (39.61, 24.47), "Дамаск": (36.29, 33.51), "Белград": (20.46, 44.82), "Родос": (28.22, 36.43),
    "Мохач": (18.68, 45.99), "Буда": (19.04, 47.5), "Вена": (16.37, 48.21), "Багдад": (44.37, 33.31),
    "Басра": (47.8, 30.5), "Превеза": (20.75, 38.96), "Алжир": (3.06, 36.75), "Триполи": (13.18, 32.89),
    "Тунис": (10.18, 36.8), "Диу": (70.98, 20.71), "Мальта": (14.45, 35.9), "Сигетвар": (17.8, 46.05),
    "Никосия": (33.36, 35.17), "Лепанто": (21.83, 38.39), "Венеция": (12.33, 45.44), "Кандия": (25.13, 35.34),
    "Каменец": (26.58, 48.68), "Карловиц": (19.98, 45.2), "Бахчисарай": (33.86, 44.75),
    "Александрия": (29.92, 31.2), "Тулон": (5.93, 43.12), "Афины": (23.73, 37.98), "Наварин": (21.69, 36.91),
    "Берлин": (13.4, 52.52), "София": (23.32, 42.7), "Бухарест": (26.1, 44.43), "Салоники": (22.94, 40.64),
    "Кут": (45.82, 32.5), "Иерусалим": (35.23, 31.78), "Акаба": (35.0, 29.53), "Смирна": (27.14, 38.42),
    "Сакарья": (32.0, 39.6), "Мосул": (43.13, 36.34), "Бейрут": (35.5, 33.89),
    "Сараево": (18.41, 43.86), "Конья": (32.49, 37.87), "Мадрид": (-3.7, 40.42), "Суэц": (32.55, 29.97),
    # служебные (с подчёркиванием — без подписи)
    "_Испания": (-4.0, 39.0), "_Анатолия-восток": (38.5, 39.5), "_Средняя Азия": (60.0, 39.0),
    "_Иран": (50.0, 34.0), "_Пролив-А": (26.55, 40.2), "_Пролив-Е": (26.5, 40.55), "_Фракия": (26.6, 41.4),
    "_Болгария": (25.0, 43.0), "_Македония": (21.8, 41.3), "_Аден": (45.0, 12.8), "_Индия": (71.0, 21.0),
    "_Север": (16.4, 49.2), "_Польша": (19.0, 50.5), "_Венеция": (14.5, 44.0), "_Атлантика": (-20.0, 20.0),
    "_мыс": (18.5, -34.4), "_Черногория": (19.2, 42.5), "_Касымпаша": (28.96, 41.04), "_Долмабахче": (29.0, 41.04),
    "_цепь-1": (28.98, 41.02), "_цепь-2": (28.975, 41.035), "_Македония-юг": (22.5, 40.8),
    "_Измир-море": (26.0, 38.4), "_Греция-север": (22.0, 40.3), "_Анкара-запад": (30.5, 39.4),
}

# ---------- ручные области (lon, lat); всё обрезается по суше ----------
# Граница Азии по середине проливов: «и» с ASIA — анатолийский берег; «минус» ASIA — европейский.
ASIA = [(25.0, 39.4), (26.1, 39.92), (26.25, 40.04), (26.395, 40.16), (26.55, 40.3), (26.68, 40.38),
        (26.85, 40.47), (27.5, 40.62), (28.2, 40.75), (28.8, 40.88), (29.0, 40.98), (29.02, 41.03), (29.05, 41.08),
        (29.07, 41.15), (29.1, 41.2), (29.14, 41.26), (29.4, 41.6), (42.0, 42.6), (52.0, 42.6), (52.0, 10.0),
        (25.0, 10.0)]


def A(poly):  # только азиатская часть
    return ("and", poly, ASIA)


def E(poly):  # только европейская часть
    return ("minus", poly, ASIA)


# Анатолия
SOGUT = [(29.6, 39.75), (30.6, 39.7), (30.85, 40.15), (30.3, 40.33), (29.7, 40.25)]
OTT_1326 = [(28.7, 39.9), (29.5, 39.6), (30.6, 39.55), (31.0, 40.15), (30.5, 40.33), (29.85, 40.3), (29.4, 40.33),
            (28.7, 40.36)]
OTT_1340 = A([(26.0, 39.3), (28.5, 39.2), (30.8, 39.4), (31.4, 40.2), (31.0, 41.2), (29.5, 41.3), (29.0, 41.1),
              (28.0, 40.6), (26.5, 40.3)])
OTT_1389A = A([(26.0, 39.0), (28.0, 38.9), (29.5, 38.3), (30.5, 37.6), (31.5, 37.8), (32.0, 38.6), (33.5, 39.0),
               (34.2, 40.2), (33.6, 41.0), (32.0, 41.6), (31.0, 41.2), (29.5, 41.3)])
OTT_1400A = A([(26.0, 37.0), (29.5, 36.5), (32.0, 36.1), (33.6, 36.2), (34.6, 36.8), (36.0, 37.8), (38.0, 38.5),
               (39.5, 39.5), (39.0, 40.6), (37.5, 41.2), (35.0, 42.3), (32.0, 41.9), (29.5, 41.3)])
OTT_1450A = A([(26.0, 37.0), (29.5, 36.5), (30.8, 36.8), (31.5, 37.6), (32.0, 38.3), (33.6, 39.2), (35.0, 39.3),
               (36.5, 39.6), (37.8, 40.0), (37.6, 40.9), (36.2, 41.5), (35.4, 41.1), (34.0, 41.0), (32.5, 40.8),
               (31.8, 41.4), (29.5, 41.3)])
ANAT_ALL = A([(25.5, 35.8), (36.0, 35.8), (36.5, 36.8), (42.3, 37.1), (44.8, 37.2), (44.4, 39.6), (43.6, 41.1),
              (41.6, 41.5), (41.8, 43.0), (26.0, 43.0)])
BYZ_ANAT_1300 = A([(26.6, 40.2), (27.6, 40.0), (29.0, 39.9), (30.5, 40.2), (31.2, 40.6), (31.0, 41.2), (29.2, 41.3),
                   (28.0, 40.6)])
TREBIZOND = A([(37.5, 40.3), (41.6, 40.3), (41.8, 41.6), (37.5, 41.4)])
KARAMAN = A([(31.5, 37.6), (32.3, 38.5), (33.6, 39.2), (35.0, 39.3), (35.5, 38.0), (35.2, 36.7), (33.6, 36.1),
             (32.0, 36.1), (30.8, 36.8)])
E_ANAT_1517 = [(35.8, 37.0), (36.4, 38.6), (37.6, 39.6), (38.5, 40.6), (39.8, 40.5), (40.4, 39.6), (41.2, 38.9),
               (42.3, 38.3), (42.2, 37.1), (41.0, 36.9), (39.5, 36.7), (37.0, 36.7)]
E_ANAT_1555 = [(38.5, 40.6), (40.5, 41.3), (42.5, 41.3), (43.4, 40.3), (44.3, 39.3), (44.2, 38.2), (42.3, 37.2),
               (41.2, 38.9), (40.4, 39.6), (39.8, 40.5)]
IRAQ = [(41.0, 36.6), (42.5, 37.4), (44.5, 37.3), (45.8, 35.6), (46.2, 34.0), (47.7, 32.2), (48.6, 30.4),
        (48.0, 29.5), (46.5, 29.5), (44.0, 31.5), (42.0, 32.5), (39.5, 33.5), (38.8, 35.5)]
CAUCASUS_E = [(43.4, 37.0), (51.0, 37.0), (51.0, 45.0), (41.6, 45.0), (41.6, 42.0), (43.0, 41.2), (43.4, 40.0)]
KARS = [(41.6, 41.6), (43.6, 41.3), (43.7, 40.3), (42.6, 40.2), (41.9, 40.8)]

# Балканы
GALLIPOLI = E([(25.9, 40.0), (26.95, 40.3), (27.0, 40.75), (26.3, 40.75)])
THRACE_1369 = E([(25.4, 40.8), (25.6, 41.6), (26.2, 42.1), (27.0, 42.4), (27.8, 42.2), (28.0, 41.6), (28.2, 41.1),
                 (27.5, 40.8), (26.9, 40.4), (26.1, 40.0)])
BYZ_CITY = E([(28.1, 40.9), (28.15, 41.45), (29.3, 41.4), (29.3, 40.9)])
BALK_1389 = E([(20.8, 40.6), (20.6, 41.4), (21.2, 42.1), (22.3, 42.35), (23.4, 42.5), (24.6, 42.7), (26.2, 42.8),
               (27.5, 42.75), (28.0, 41.6), (28.3, 41.1), (27.0, 40.4), (26.0, 40.0), (24.0, 40.7), (23.0, 40.3),
               (22.6, 39.9), (21.5, 40.0)])
BULG_N = [(22.4, 43.9), (22.7, 44.25), (24.0, 43.72), (25.5, 43.63), (27.0, 44.12), (28.6, 44.0), (28.6, 43.4),
          (27.9, 42.8), (26.2, 42.8), (24.6, 42.7), (23.4, 42.5), (22.3, 42.35)]
SERBIA_1389 = [(19.3, 43.0), (19.2, 44.2), (19.5, 44.9), (20.5, 44.85), (21.4, 44.75), (22.5, 44.4), (22.5, 43.9),
               (22.4, 43.0), (22.1, 42.4), (21.2, 42.1), (20.6, 42.3), (20.0, 42.6)]
THESSALY = [(21.0, 39.0), (22.5, 38.8), (23.4, 39.2), (23.3, 40.0), (22.6, 40.1), (21.5, 40.0), (20.9, 39.6)]
BALK_1450 = E([(20.2, 39.3), (21.0, 39.0), (22.5, 38.8), (23.4, 39.2), (23.5, 40.0), (20.5, 40.8), (20.6, 41.5),
               (21.2, 42.2), (21.8, 42.4), (22.4, 43.3), (22.6, 44.0), (22.9, 44.2), (24.0, 43.72), (25.5, 43.63),
               (27.0, 44.12), (28.0, 44.2), (28.1, 45.3), (29.7, 45.3), (29.0, 44.0), (28.1, 43.0), (28.0, 42.0),
               (28.2, 41.4), (28.1, 41.0), (27.0, 40.4), (26.0, 40.0)])
MOREA = [(20.9, 36.2), (23.6, 36.2), (23.6, 37.85), (23.0, 37.95), (22.4, 38.25), (21.2, 38.4), (20.9, 37.8)]
BELGRADE_STRIP = [(18.6, 44.55), (20.0, 44.6), (20.6, 44.7), (21.2, 44.75), (21.2, 45.05), (18.6, 45.1)]
HUNGARY_OTT = [(17.0, 45.75), (16.95, 46.45), (17.35, 46.75), (17.75, 46.95), (18.2, 47.25), (18.5, 47.55),
               (18.75, 47.8), (19.15, 47.85), (19.6, 48.15), (20.35, 47.95), (20.8, 47.7), (21.2, 47.3),
               (21.35, 46.9), (21.3, 46.55), (21.2, 46.2), (20.3, 46.15), (20.2, 45.6), (20.3, 45.15),
               (19.4, 44.95), (18.9, 44.95), (17.9, 45.1)]  # Будин, Эгер, Канижа, Славония — без Баната
TRANSYLVANIA = [(21.9, 46.4), (21.5, 47.3), (22.5, 47.9), (24.0, 47.9), (25.5, 47.3), (26.1, 46.0), (25.0, 45.4),
                (23.0, 45.3), (21.9, 45.7)]
ROYAL_HUNGARY = [(16.0, 46.4), (16.9, 46.6), (17.6, 47.4), (18.6, 47.8), (19.6, 48.0), (20.6, 48.0), (21.5, 47.3),
                 (22.5, 47.9), (22.3, 48.9), (21.0, 49.4), (19.0, 49.4), (17.2, 48.3), (16.3, 47.6), (16.0, 46.9)]
CROATIA = [(13.6, 45.3), (14.6, 45.6), (15.6, 46.3), (16.5, 46.5), (17.3, 45.9), (17.0, 45.4), (16.0, 45.2),
           (15.6, 44.8), (15.0, 44.5), (14.6, 45.0)]
AUSTRIA = [(9.5, 47.3), (9.6, 47.6), (12.0, 47.7), (13.0, 48.0), (13.8, 48.6), (14.9, 49.0), (16.9, 48.7),
           (17.1, 48.0), (16.4, 47.6), (16.0, 46.9), (16.5, 46.5), (15.6, 46.3), (14.6, 45.6), (13.6, 45.6),
           (13.3, 46.4), (12.4, 46.7), (11.0, 46.8), (10.4, 46.6)]
HABSBURG_1526 = [ROYAL_HUNGARY, CROATIA, AUSTRIA]
BANAT = [(20.2, 44.8), (21.4, 44.75), (22.6, 44.6), (22.6, 45.6), (21.9, 46.2), (20.9, 46.2), (20.2, 46.1)]
WALLACHIA = [(22.4, 44.6), (22.7, 44.4), (24.0, 43.75), (25.5, 43.65), (27.0, 44.1), (27.9, 44.15), (28.0, 45.2),
             (27.4, 45.4), (26.1, 45.8), (25.0, 45.4), (23.0, 45.3), (22.4, 45.0)]
MOLDAVIA = [(25.5, 47.3), (25.0, 47.8), (26.2, 48.4), (27.6, 48.45), (29.2, 47.3), (28.5, 46.0), (28.2, 45.45),
            (27.4, 45.4), (26.1, 45.8), (26.0, 46.4)]
BUDJAK = [(28.2, 45.45), (28.5, 46.0), (29.5, 46.5), (30.5, 46.4), (30.2, 45.8), (29.7, 45.2)]
BESSARABIA = [(26.6, 48.3), (27.6, 48.45), (29.2, 47.3), (30.0, 46.6), (30.5, 46.4), (29.7, 45.2), (28.2, 45.45),
              (28.5, 46.0), (28.0, 47.0)]
CRIMEA = [(32.5, 44.4), (36.6, 44.9), (36.6, 45.5), (35.0, 46.3), (35.5, 47.2), (33.5, 47.4), (31.0, 47.0),
          (30.6, 46.5), (32.0, 46.0)]
PODOLIA = [(26.0, 48.3), (26.2, 49.3), (27.5, 49.6), (28.8, 49.4), (29.5, 48.4), (28.5, 47.9), (27.3, 48.4)]
BALK_1700 = E([(15.7, 45.2), (17.0, 45.15), (19.0, 45.0), (20.3, 44.85), (21.5, 44.75), (22.6, 44.55), (24.0, 43.72),
               (25.5, 43.63), (27.0, 44.12), (28.0, 44.2), (28.0, 45.3), (29.7, 45.3), (29.8, 44.8), (28.6, 43.4),
               (28.1, 42.0), (29.12, 41.25), (29.0, 40.0), (26.5, 36.0), (24.0, 35.9), (21.3, 36.6), (21.1, 37.0),
               (21.1, 37.95), (21.3, 38.3), (20.75, 38.7), (20.4, 39.3), (20.05, 39.55), (19.95, 39.9), (19.4, 40.3),
               (19.4, 41.8), (18.5, 42.4), (17.8, 43.0), (17.0, 43.5), (16.3, 43.9), (15.8, 44.4)])
SERBIA_1817 = [(19.3, 44.0), (19.2, 44.9), (20.3, 44.85), (21.4, 44.75), (22.5, 44.4), (22.3, 43.9), (21.8, 43.3),
               (21.0, 43.1), (20.2, 43.4), (19.5, 43.6)]
BULG_BOX = [(22.3, 44.6), (29.5, 44.6), (29.5, 41.4), (24.3, 41.4), (24.0, 42.3), (22.3, 42.3)]  # без Македонии
EAST_RUMELIA = [(24.1, 42.55), (26.2, 42.8), (27.9, 42.8), (27.5, 42.05), (26.5, 41.85), (25.8, 41.7),
                (25.0, 41.55), (24.3, 41.8)]
GREECE_1832 = [(20.6, 38.2), (20.9, 39.15), (22.0, 39.2), (23.0, 39.35), (24.5, 38.9), (24.6, 37.6), (23.6, 36.2),
               (20.9, 36.2)]
CYCLADES = [(24.2, 36.3), (26.0, 36.3), (26.0, 37.7), (24.2, 37.7)]
E_THRACE = E([(25.9, 40.0), (26.3, 41.0), (26.0, 41.7), (26.5, 42.1), (27.6, 42.1), (28.1, 41.6), (28.8, 41.4),
              (28.4, 41.1), (27.5, 40.9), (26.9, 40.4)])
SMYRNA_ZONE = A([(26.2, 39.3), (27.2, 39.2), (28.0, 38.9), (28.5, 38.4), (28.3, 37.9), (27.4, 37.7), (26.2, 38.0)])
WILSON_ARMENIA = [(38.5, 41.0), (40.5, 41.3), (42.0, 41.6), (43.6, 41.1), (44.0, 40.0), (43.5, 38.6), (42.0, 38.3),
                  (40.0, 38.6), (38.6, 39.8)]
STRAITS_ZONE = [(26.0, 40.0), (26.4, 40.9), (28.0, 41.3), (29.0, 41.5), (29.6, 41.3), (29.9, 40.7), (28.0, 40.2),
                (27.0, 39.8)]

# острова, Северная Африка, Аравия
RHODES = [(27.6, 35.85), (28.35, 35.85), (28.35, 36.5), (27.6, 36.5)]
CYPRUS = [(32.2, 34.5), (34.7, 34.5), (34.7, 35.75), (32.2, 35.75)]
CRETE = [(23.4, 34.8), (26.4, 34.8), (26.4, 35.7), (23.4, 35.7)]
ALGIERS = [(-1.8, 35.2), (-1.2, 35.9), (3.0, 37.0), (8.6, 37.1), (8.3, 35.0), (5.0, 34.6), (2.0, 34.3), (-1.6, 34.5)]
TUNIS = [(8.3, 37.1), (11.2, 37.4), (11.2, 35.2), (10.2, 33.8), (11.5, 33.1), (9.5, 32.0), (8.0, 33.0), (8.3, 35.0)]
TRIPOLI = [(11.5, 33.1), (13.0, 32.95), (15.2, 32.4), (19.0, 30.3), (20.0, 31.0), (21.5, 33.0), (25.1, 31.7),
           (25.1, 30.0), (20.0, 29.5), (15.0, 29.5), (10.0, 30.5), (9.5, 32.0)]
LIBYA = [(11.5, 33.1), (25.1, 31.7), (25.1, 21.0), (24.0, 19.5), (15.0, 23.0), (11.5, 24.0), (10.0, 30.0),
         (9.5, 32.0)]
YEMEN = [(42.6, 16.5), (42.7, 13.0), (43.3, 12.6), (45.0, 12.8), (45.5, 13.8), (44.8, 15.5), (44.2, 17.3),
         (43.0, 17.5)]
EGYPT = [(24.7, 31.7), (32.3, 31.35), (34.2, 31.35), (34.95, 29.5), (36.9, 22.0), (24.7, 22.0)]
EAST_OF_BARQA = [(23.5, 5.0), (60.0, 5.0), (60.0, 45.0), (23.5, 45.0)]
MAMLUK = ("and", ("year", 1500, names("Mamluke Sultanate"), []), EAST_OF_BARQA)
MAMLUK_W = ("minus", ("year", 1500, names("Mamluke Sultanate"), []), EAST_OF_BARQA)  # в базе мамлюки тянутся до Триполи
HEJAZ = [(34.6, 28.5), (36.5, 29.0), (38.5, 26.0), (40.8, 22.0), (41.5, 19.5), (40.0, 19.0), (37.5, 23.5),
         (35.5, 26.5)]
PALESTINE = A([(34.2, 31.3), (35.6, 33.3), (36.6, 33.3), (36.0, 29.6), (34.9, 29.5)])

# ---------- соседи из базовых карт ----------
K1300 = [(names("Byzantine Empire"), "byz"), (names("Trebizond"), "trebizond"), (names("Seljuk Caliphate"), "seljuk"),
         (names("Mamluke Sultanate"), "mamluk"), (names("Hungary"), "hungary"), (names("Raška"), "serbia"),
         (names("Bulgar Khanate"), "bulgaria"), (names("Venice"), "venice"), (names("Ilkhanate"), "ilkhan"),
         (r".", N)]
K1400 = [(names("Trebizond"), "trebizond"), (names("Mamluke Sultanate"), "mamluk"),
         (names("Kingdom of Hungary"), "hungary"), (names("Bulgar Khanate"), "ottoman"),
         (names("Principality of Wallachia"), "wallachia"), (names("Moldova"), "moldavia"),
         (names("Venice"), "venice"), (names("Timurid Empire"), "timurid"), (names("Bosnia"), "bosnia"),
         (names("Poland-Lithuania"), "poland"), (r".", N)]
K1500 = [(names("Mamluke Sultanate"), "mamluk"), (names("Imperial Hungary"), "hungary"), (names("Venice"), "venice"),
         (names("Crimean Khanate"), "crimea"), (names("Emirate of the White Sheep Turks"), "safavid"),
         (names("Poland-Lithuania"), "poland"), (r".", N)]
K1783 = [(names("Persia"), "safavid"), (names("Austrian Empire"), "habsburg"), (names("Venetia"), "venice"),
         (names("Poland"), "poland"), (r".", N)]
K1880 = [(names("Ottoman Empire"), "ottoman"), (names("Serbia"), "serbia"), (names("Montenegro"), "montenegro"),
         (names("Romania"), "romania"), (names("Bulgaria"), "bulgaria"), (names("Greece"), "greece"),
         (names("Austria Hungary"), "habsburg"), (names("Bosnia-Herzegovina"), "habsburg"),
         (names("Egypt"), "egypt"), (names("Algeria (FR)"), "france"), (names("Persia"), "safavid"),
         (names("Italy"), "italy"), (r".", N)]
K1914 = [(names("Ottoman Empire"), "ottoman"), (names("Serbia"), "serbia"), (names("Montenegro"), "montenegro"),
         (names("Romania"), "romania"), (names("Bulgaria"), "bulgaria"), (names("Greece"), "greece"),
         (names("Albania"), "albania"), (names("Austro-Hungarian Empire"), "habsburg"), (names("Egypt"), "egypt"),
         (names("Algeria"), "france"), (names("Tunisia"), "france"), (names("Libya"), "italy"),
         (names("Kingdom of Italy"), "italy"), (names("Persia"), "safavid"), (names("German Empire"), "germany"),
         (r".", N)]
K1920 = [(names("Ottoman Sultanate"), "ottoman"), (names("Syria (France)"), "france"),
         (names("Mesopotamia (GB)", "Mandatory Palestine (GB)"), "britain"), (names("Hejaz"), "arab"),
         (names("Armenia"), "armenia"), (names("Greece"), "greece"), (names("Egypt"), "egypt"),
         (names("Bulgaria"), "bulgaria"), (names("Iran"), "safavid"), (names("Libya (IT)"), "italy"), (r".", N)]
K1930 = [(names("Republic of Turkey", "Turkey"), "ottoman"), (names("Greece"), "greece"), (names("Bulgaria"), "bulgaria"),
         (names("Syria (France)"), "france"), (names("Mesopotamia (GB)", "Mandatory Palestine (GB)"), "britain"),
         (names("Iran"), "safavid"), (names("Hejaz"), "arab"), (names("Egypt"), "egypt"), (r".", N)]
# современная карта: соседние страны — разные приглушённые цвета (жадная раскраска по соседству)
MODERN_COLORS = {"Russia": 0, "Kazakhstan": 1, "Algeria": 0, "Sudan": 0, "Zaire": 1, "Saudi Arabia": 0, "Iran": 0, "Libya": 1, "Chad": 2, "Mali": 1, "Niger": 3, "Ethiopia": 1, "Egypt": 2, "Mauritania": 2, "Turkey": 1, "Pakistan": 1, "Sweden": 0, "Norway": 1, "Nigeria": 0, "Ukraine": 1, "France": 0, "Afghanistan": 2, "Finland": 2, "Spain": 1, "Somalia": 0, "Central African Republic": 3, "Turkmenistan": 3, "Uzbekistan": 0, "Germany": 1, "Iraq": 2, "Poland": 2, "Morocco": 1, "Cameroon": 1, "Yemen": 1, "Italy": 1, "United Kingdom": 0, "Byelarus": 3, "Romania": 0, "Oman": 2, "Ivory Coast": 0, "Western Sahara": 3, "Burkina Faso": 2, "Guinea": 2, "Ghana": 1, "Syria": 0, "Senegal": 0, "Tunisia": 2, "Bulgaria": 2, "Greece": 0, "Hungary": 2, "Eritrea": 2, "Austria": 0, "Czech Republic": 3, "Serbia": 1, "Portugal": 0, "Benin": 1, "Azerbaijan": 2, "Latvia": 1, "Lithuania": 4, "Ireland": 1, "United Arab Emirates": 1, "Jordan": 1, "Georgia": 3, "Liberia": 1, "Croatia": 0, "Estonia": 2, "Slovakia": 4, "Bosnia and Herzegovina": 2, "Sierra Leone": 0, "Togo": 0, "Denmark": 0, "Netherlands": 0, "Belgium": 2, "Moldova": 2, "Armenia": 4, "Albania": 2, "Israel": 3, "Macedonia": 3, "Slovenia": 3, "Guinea-Bissau": 1, "Djibouti": 3, "Montenegro": 3, "Kuwait": 1, "Lebanon": 1, "Qatar": 2, "Gambia, The": 1, "Cyprus": 0, "Turkish Cypriot-administered area": 1, "Luxembourg": 3, "Andorra": 2, "Malta": 0, "Liechtenstein": 1, "Switzerland": 0}
K1994 = [(names(n), "m%d" % c) for n, c in MODERN_COLORS.items()] + [(r".", N)]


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


OTT_1500 = ("year", 1500, names("Ottoman Empire"), [])
OTT_1650 = ("year", 1650, names("Ottoman Empire"), [])
BYZ_1300 = ("year", 1300, names("Byzantine Empire"), [])
HUNG_1500 = ("year", 1500, names("Imperial Hungary"), [])
VASSALS_1500 = solid("wallachia", WALLACHIA) + hatch("ottoman", WALLACHIA) + solid("moldavia", MOLDAVIA) + \
    hatch("ottoman", MOLDAVIA)
EMPIRE_1700 = solid("ottoman", BALK_1700, ANAT_ALL, IRAQ, MAMLUK, ALGIERS, TUNIS, TRIPOLI, BUDJAK, CRETE, CYPRUS,
                    RHODES) + solid("none", YEMEN)

LAYERS_SPEC = {
    # 1300: бейлики на месте Сельджукского султаната, Византия ещё держит Вифинию
    "1300": L(1300, K1300, solid("beylik", OTT_1400A) + solid("byz", BYZ_ANAT_1300) + solid("ottoman", SOGUT)),
    "1301": L(frm="1300", keys=[(names("Seljuk Caliphate"), "beylik")]),
    "1326": L(frm="1301", edits=solid("ottoman", OTT_1326)),
    "1340": L(frm="1326", edits=solid("ottoman", OTT_1340)),
    "1354": L(frm="1340", edits=solid("ottoman", GALLIPOLI)),
    "1369": L(frm="1354", edits=solid("ottoman", THRACE_1369) + solid("byz", BYZ_CITY)),
    "1389": L(frm="1369", edits=solid("none", BYZ_1300) + solid("beylik", ("minus", OTT_1389A, OTT_1340)) +
              solid("ottoman", OTT_1389A, BALK_1389) + solid("serbia", SERBIA_1389) + solid("byz", BYZ_CITY, MOREA)),
    "1390": L(frm="1389", edits=hatch("ottoman", SERBIA_1389)),
    "1396": L(frm="1390", edits=solid("ottoman", BULG_N, THESSALY) + solid("byz", BYZ_CITY)),
    "1400": L(1400, K1400, solid("beylik", ANAT_ALL) + solid("ottoman", OTT_1400A, BALK_1389, BULG_N, THESSALY) +
              solid("serbia", SERBIA_1389) + hatch("ottoman", SERBIA_1389) + solid("byz", BYZ_CITY, MOREA) +
              solid("trebizond", TREBIZOND)),
    "1402": L(frm="1400", edits=solid("beylik", OTT_1400A) + solid("ottoman", OTT_1340)),
    "1413": L(frm="1402", edits=solid("ottoman", OTT_1389A)),
    "1450": L(frm="1400", keys=[(names("Timurid Empire"), N)],
              edits=solid("beylik", OTT_1400A) + solid("ottoman", OTT_1450A, BALK_1450) + solid("beylik", KARAMAN) +
              solid("serbia", SERBIA_1389) + hatch("ottoman", SERBIA_1389) + solid("byz", BYZ_CITY, MOREA)),
    "1451": L(frm="1450"),
    "1453": L(frm="1450", edits=solid("ottoman", BYZ_CITY)),
    "1481": L(1500, K1500, solid("none", MAMLUK_W) + solid("ottoman", OTT_1500) + VASSALS_1500 + hatch("ottoman", CRIMEA) +
              solid("venice", CRETE, CYPRUS) + solid("knights", RHODES) + solid("hungary", BELGRADE_STRIP)),
    "1500": L(frm="1481"),
    "1514": L(frm="1481", edits=solid("ottoman", E_ANAT_1517)),
    "1517": L(frm="1514", edits=solid("ottoman", MAMLUK)),
    "1521": L(frm="1517", edits=solid("ottoman", BELGRADE_STRIP)),
    "1522": L(frm="1521", edits=solid("ottoman", RHODES)),
    "1526": L(frm="1522", edits=solid("habsburg", HUNG_1500) + solid("ottoman", BELGRADE_STRIP, HUNGARY_OTT) +
              VASSALS_1500 + solid("transylvania", TRANSYLVANIA) + hatch("ottoman", TRANSYLVANIA) +
              solid("habsburg", *HABSBURG_1526)),
    "1534": L(frm="1526", edits=solid("ottoman", IRAQ, E_ANAT_1555)),
    "1551": L(frm="1534", edits=solid("ottoman", ALGIERS, TRIPOLI, YEMEN)),
    "1566": L(frm="1551", edits=solid("ottoman", BANAT)),
    "1571": L(frm="1566", edits=solid("ottoman", CYPRUS, TUNIS)),
    "1669": L(frm="1571", edits=solid("ottoman", CRETE) + solid("none", YEMEN)),
    "1683": L(frm="1669", edits=solid("ottoman", PODOLIA)),
    # 1699 собираем заново: штриховка «Трансильвания — вассал» из цепочки 1526–1683 сюда переходить не должна
    "1699": L(1500, K1500, solid("none", MAMLUK_W) + solid("ottoman", OTT_1500) + VASSALS_1500 + hatch("ottoman", CRIMEA) +
              solid("ottoman", E_ANAT_1517, MAMLUK, BELGRADE_STRIP, RHODES) + solid("habsburg", HUNG_1500) +
              VASSALS_1500 + solid("habsburg", *HABSBURG_1526) +
              solid("ottoman", BANAT, IRAQ, E_ANAT_1555, ALGIERS, TRIPOLI, TUNIS, CYPRUS, CRETE) +
              solid("habsburg", ("minus", HUNGARY_OTT, BANAT), TRANSYLVANIA) + solid("venice", MOREA)),
    "1774": L(1783, K1783, EMPIRE_1700 + solid("habsburg", BANAT, CROATIA, HUNGARY_OTT, TRANSYLVANIA) +
              VASSALS_1500 + solid("crimea", CRIMEA)),
    "1783": L(frm="1774", edits=solid("none", CRIMEA)),
    "1805": L(frm="1783", edits=solid("egypt", EGYPT) + hatch("ottoman", EGYPT)),
    "1817": L(frm="1805", edits=solid("serbia", SERBIA_1817) + hatch("ottoman", SERBIA_1817) + solid("none", BESSARABIA)),
    "1830": L(frm="1817", edits=solid("greece", GREECE_1832, CYCLADES) + solid("france", ALGIERS)),
    # в карте 1880 года Греция и Болгария слишком велики (Македония, Албания, Эпир — ещё османские)
    "1878": L(1880, K1880, solid("ottoman", ("year", 1880, names("Greece"), [])) +
              solid("ottoman", ("minus", ("year", 1880, names("Bulgaria"), []), BULG_BOX)) +
              solid("greece", GREECE_1832, CYCLADES) + hatch("ottoman", ("and", ("year", 1880, names("Bulgaria"), []), BULG_BOX)) +
              solid("britain", CYPRUS) + solid("none", KARS) + hatch("ottoman", ("year", 1880, names("Egypt"), []))),
    "1881": L(frm="1878", edits=solid("france", TUNIS) + solid("greece", THESSALY)),
    "1882": L(frm="1881", edits=hatch("britain", ("year", 1880, names("Egypt"), []))),
    # 1911 собираем заново: Болгария с 1908 года независима — без штриховки
    "1911": L(1880, K1880, solid("ottoman", ("year", 1880, names("Greece"), [])) +
              solid("ottoman", ("minus", ("year", 1880, names("Bulgaria"), []), BULG_BOX)) +
              solid("greece", GREECE_1832, CYCLADES, THESSALY) +
              solid("britain", CYPRUS) + solid("none", KARS) + solid("france", TUNIS) +
              hatch("britain", ("year", 1880, names("Egypt"), [])) + solid("italy", LIBYA)),
    "1914": L(1914, K1914, solid("britain", CYPRUS) + hatch("britain", ("year", 1914, names("Egypt"), []))),
    "1916": L(frm="1914", edits=hatch("arab", HEJAZ)),
    "1918": L(frm="1916", edits=solid("arab", HEJAZ) + hatch("britain", IRAQ, PALESTINE)),
    "1920": L(1920, K1920, solid("ottoman", ANAT_ALL, BYZ_CITY) + solid("greece", SMYRNA_ZONE, E_THRACE) +
              solid("armenia", WILSON_ARMENIA) + solid("britain", CYPRUS) + hatch("britain", STRAITS_ZONE)),
    "1922": L(1930, K1930),
    "1923": L(1930, K1930),
    "1994": L(1994, K1994, hatch("ottoman", ("minus", OTT_1650, CAUCASUS_E))),
}

# подписи государств: (ключ, столица, надпись, с какого года, по какой)
COUNTRY_NAMES = [
    ("ottoman", (30.18, 40.02), "ОСМАНСКИЙ БЕЙЛИК", 1299, 1325), ("ottoman", (29.06, 40.19), "ОСМАНСКИЙ БЕЙЛИК", 1326, 1361),
    ("ottoman", (26.56, 41.68), "ОСМАНСКАЯ ИМПЕРИЯ", 1362, 1452), ("ottoman", (28.97, 41.01), "ОСМАНСКАЯ ИМПЕРИЯ", 1453, 1921),
    ("ottoman", (32.85, 39.93), "ТУРЦИЯ", 1922, 2000),
    ("byz", (28.97, 41.01), "ВИЗАНТИЯ", 1200, 1452), ("trebizond", (39.72, 41.0), "ТРАПЕЗУНД", 1300, 1460),
    ("seljuk", (32.49, 37.87), "СЕЛЬДЖУКИ", 1243, 1300), ("mamluk", (31.24, 30.04), "МАМЛЮКСКИЙ СУЛТАНАТ", 1250, 1516),
    ("timurid", (52.0, 34.0), "ДЕРЖАВА ТИМУРА", 1370, 1449), ("safavid", (51.4, 35.7), "ПЕРСИЯ", 1500, 1960),
    ("hungary", (19.04, 47.5), "ВЕНГРИЯ", 1000, 1525), ("habsburg", (16.37, 48.21), "ГАБСБУРГИ", 1526, 1866),
    ("habsburg", (16.37, 48.21), "АВСТРО-ВЕНГРИЯ", 1867, 1918), ("serbia", (21.0, 43.6), "СЕРБИЯ", 1300, 1458),
    ("serbia", (20.46, 44.82), "СЕРБИЯ", 1804, 1918), ("bulgaria", (25.63, 43.08), "БОЛГАРИЯ", 1300, 1395),
    ("bulgaria", (23.32, 42.7), "БОЛГАРИЯ", 1878, 1950), ("wallachia", (26.1, 44.43), "ВАЛАХИЯ", 1330, 1858),
    ("moldavia", (27.6, 47.16), "МОЛДАВИЯ", 1359, 1858), ("romania", (26.1, 44.43), "РУМЫНИЯ", 1859, 1950),
    ("venice", (12.33, 45.44), "ВЕНЕЦИЯ", 1000, 1797), ("greece", (23.73, 37.98), "ГРЕЦИЯ", 1830, 2000),
    ("crimea", (33.86, 44.75), "КРЫМСКОЕ ХАНСТВО", 1441, 1783), ("poland", (19.94, 50.06), "ПОЛЬША", 1300, 1795),
    ("egypt", (31.24, 30.04), "ЕГИПЕТ", 1805, 1960), ("transylvania", (23.6, 46.77), "ТРАНСИЛЬВАНИЯ", 1526, 1698),
    ("france", (3.06, 36.0), "ФРАНЦУЗСКИЙ АЛЖИР", 1830, 1913), ("italy", (14.0, 29.0), "ИТАЛЬЯНСКАЯ ЛИВИЯ", 1911, 1943),
    ("britain", (44.37, 33.31), "БРИТАНСКИЙ МАНДАТ", 1920, 1932), ("france", (37.5, 35.0), "ФРАНЦУЗСКИЙ МАНДАТ", 1920, 1946),
    ("arab", (39.8, 23.5), "ХИДЖАЗ", 1916, 1925), ("armenia", (42.0, 39.8), "АРМЕНИЯ", 1918, 1920),
    ("albania", (19.82, 41.33), "АЛБАНИЯ", 1912, 1993), ("montenegro", (18.92, 42.39), "ЧЕРНОГОРИЯ", 1878, 1918),
    ("germany", (13.4, 52.52), "ГЕРМАНИЯ", 1871, 1918),
]

# ---------- камеры ----------
SOGUT_Z = (30.0, 40.1, 420)
BITHYNIA = (29.4, 40.3, 650)
ANAT = (32.5, 39.0, 1800)
ANAT_W = (30.0, 39.5, 1200)
STRAITS = (27.2, 40.5, 560)
MARMARA = (28.3, 40.6, 750)
THRACE = (27.0, 41.2, 900)
BALKANS = (24.0, 42.2, 1600)
BAL_AN = (27.5, 40.8, 2400)
KOSOVO = (21.1, 42.6, 650)
NICOP = (24.9, 43.7, 800)
ANKARA = (32.8, 39.9, 1000)
EAST = (42.0, 38.0, 4200)
VARNA = (27.6, 43.3, 900)
CPL = (28.98, 41.03, 120)
CPL_W = (28.9, 41.1, 380)
EMPIRE_1500 = (30.0, 39.0, 3000)
EMPIRE = (28.0, 34.0, 6400)
MED = (20.0, 37.0, 4400)
ITALY = (17.0, 40.5, 1400)
SYRIA_EG = (35.0, 32.5, 2400)
CHALD = (42.0, 38.8, 1500)
HUNG = (19.5, 46.2, 1150)
VIENNA = (16.5, 48.0, 620)
DANUBE = (19.5, 46.0, 1900)
IRAQ_C = (43.5, 34.0, 1800)
RHODES_Z = (28.0, 36.4, 520)
MALTA_Z = (14.4, 35.9, 520)
CYPRUS_Z = (33.3, 35.1, 620)
LEPANTO_Z = (21.4, 38.4, 450)
CRETE_Z = (24.9, 35.3, 560)
BAGHDAD_Z = (44.4, 33.3, 900)
RED_SEA = (52.0, 21.0, 6500)
NAFRICA = (8.0, 34.0, 3200)
BLACKSEA = (33.5, 44.5, 2100)
CRIMEA_Z = (34.0, 45.4, 950)
EGYPT_Z = (31.0, 29.5, 1600)
GREECE = (23.0, 38.6, 850)
NAVARINO = (21.7, 36.9, 380)
ALGERIA = (4.0, 35.5, 1700)
TUNIS_Z = (9.8, 35.3, 950)
LIBYA_Z = (17.0, 29.5, 2600)
EUROPE_ME = (25.0, 42.0, 4800)
GALLI15 = (26.4, 40.25, 260)
KUT_Z = (45.3, 32.8, 800)
ARABIA = (40.0, 26.0, 3200)
LEVANT = (36.0, 32.0, 1400)
MIDEAST = (40.0, 33.0, 3600)
SMYRNA = (27.6, 38.6, 650)
TURKEY = (35.0, 39.2, 2300)
SAKARYA = (31.0, 39.4, 650)
WORLD_S = (20.0, 5.0, 16000)


def P(key, name, years):
    return ("p_" + key, name, years)


OSMAN = P("osman", "Осман I", "≈ 1258 – 1326")
BAYEZID = P("bayezid", "Баязид I Молния", "1360 – 1403")
TIMUR = P("timur", "Тимур (Тамерлан)", "1336 – 1405")
MEHMED = P("mehmed2", "Мехмед II Завоеватель", "1432 – 1481")
SELIM = P("selim1", "Селим I Грозный", "1470 – 1520")
SULEIMAN_P = P("suleiman", "Сулейман Великолепный", "1494 – 1566")
BARBAROSSA = P("barbarossa", "Хайреддин Барбаросса", "≈ 1478 – 1546")
SOBIESKI = P("sobieski", "Ян III Собеский", "1629 – 1696")
MALI = P("muhammad_ali", "Мухаммед Али", "1769 – 1849")
ABDULHAMID = P("abdulhamid", "Абдул-Хамид II", "1842 – 1918")
KEMAL = P("kemal", "Мустафа Кемаль", "1881 – 1938")

OT = "ottoman"
MILLETS = [("ПРАВОСЛАВНЫЕ", "", (23.5, 42.5)), ("АРМЯНЕ", "", (40.0, 39.5)), ("ЕВРЕИ", "", (28.97, 41.6)),
           ("МУСУЛЬМАНЕ", "", (32.5, 38.8))]
SHIP_OUT = [("ship", "britain", 1922, (29.02, 41.0), 1, {"to": (28.6, 40.75)})]

SCENES = [
    # 1–14 хук
    {"cam": CPL_W, "layer": "1451", "badge": "1453", "labels": ["Константинополь"], "clip": "v_siege"},
    {"cam": CPL_W, "labels": ["Константинополь"],
     "units": [("army", OT, 1453, (28.75, 41.15), 4, {"to": (28.88, 41.05)}), ("ship", OT, 1453, (29.1, 40.9), 3)]},
    {"cam": CPL, "labels": ["Константинополь"], "inset": "i_siege1453"},
    {"cam": CPL, "labels": ["Константинополь"], "stats": [("≈ 7 000", (28.95, 41.0), "w"), ("× 10", (28.88, 41.06), "y")]},
    {"cam": CPL_W, "portrait": MEHMED, "labels": ["Константинополь"]},
    {"cam": CPL_W, "layer": "1451", "reveal": "1453", "reveal_dir": "w", "badge": "29.05.1453",
     "labels": ["Константинополь"], "units": [("fire", "x", 1453, (28.97, 41.01), 3)]},
    {"cam": SOGUT_Z, "layer": "1300", "badge": "≈ 1300", "labels": ["Сёгют"], "marks": [("pulse", (30.18, 40.02))]},
    {"cam": SOGUT_Z, "labels": ["Сёгют"], "units": [("army", OT, 1300, (30.3, 39.95), 2)]},
    {"cam": EMPIRE, "layer": "1683", "badge": "1683", "labels": ["Вена"], "names_off": True,
     "title": ("ОСМАНСКАЯ ИМПЕРИЯ", (30.0, 46.0))},
    {"cam": EMPIRE, "labels": ["Алжир", "Багдад"], "names_off": True,
     "regions": [("ЕВРОПА", "", (21.0, 45.0)), ("АЗИЯ", "", (38.0, 38.0)), ("АФРИКА", "", (20.0, 27.0))]},
    {"cam": EMPIRE, "names_off": True, "stats": [("1299 – 1922", (28.0, 30.0), "y")]},
    {"cam": EMPIRE, "names_off": True, "marks": [("?", (30.18, 40.02))]},
    {"cam": EMPIRE, "layer": "1914", "badge": "1914", "stats": [("«БОЛЬНОЙ ЧЕЛОВЕК ЕВРОПЫ»", (28.0, 46.0), "y")]},
    {"cam": ANAT, "layer": "1300", "badge": "≈ 1300", "portrait": OSMAN, "labels": ["Сёгют"]},
    # 15–24 Анатолия до османов
    {"cam": ANAT},
    {"cam": ANAT, "regions": [("ЧЁРНОЕ МОРЕ", "", (34.0, 43.0)), ("СРЕДИЗЕМНОЕ МОРЕ", "", (31.0, 35.0)),
                              ("АНАТОЛИЯ", "", (33.0, 39.0))], "names_off": True},
    {"cam": ANAT, "arrows": [("_Иран", "Конья", 0.12)], "labels": ["Конья"]},
    {"cam": EAST, "badge": "1243", "arrows": [("_Средняя Азия", "_Анатолия-восток", 0.1)], "marks": [("x", (37.9, 39.6))]},
    {"cam": ANAT, "layer": "1301", "badge": "≈ 1300", "names_off": True,
     "regions": [("КАРЕСИ", "", (27.9, 39.6)), ("САРУХАН", "", (27.6, 38.7)), ("АЙДЫН", "", (27.9, 38.0)),
                 ("МЕНТЕШЕ", "", (28.4, 37.3)), ("ГЕРМИЯН", "", (29.9, 39.1)), ("ХАМИД", "", (30.8, 37.9)),
                 ("КАРАМАН", "", (33.0, 37.3)), ("ДЖАНДАР", "", (33.8, 41.3))]},
    {"cam": ANAT, "units": [("fire", "x", 1300, (29.9, 38.9), 1), ("fire", "x", 1300, (32.5, 37.6), 1),
                            ("fire", "x", 1300, (28.0, 38.2), 1)]},
    {"cam": BITHYNIA, "labels": ["Сёгют"], "marks": [("pulse", (30.18, 40.02))]},
    {"cam": BITHYNIA, "labels": ["Сёгют"], "portrait": OSMAN},
    {"cam": SOGUT_Z, "labels": ["Сёгют"], "stats": [("400 ШАТРОВ", (30.1, 39.8), "y")]},
    {"cam": SOGUT_Z, "labels": ["Сёгют"], "regions": [("ВИЗАНТИЯ", "", (29.6, 40.45))]},
    # 25–41 Осман и Орхан
    {"cam": SOGUT_Z, "labels": ["Сёгют"], "inset": "i_osman_dream"},
    {"cam": SOGUT_Z, "labels": ["Сёгют"], "inset": "i_osman_dream"},
    {"cam": BITHYNIA, "badge": "1299", "labels": ["Сёгют"], "portrait": OSMAN},
    {"cam": BITHYNIA, "labels": ["Никея", "Бурса"], "regions": [("ВИЗАНТИЯ", "", (29.3, 40.6))]},
    {"cam": BITHYNIA, "labels": ["Бурса"], "arrows": [("Сёгют", "Бурса", 0.15), ("Сёгют", "Никея", -0.15, 0.4)]},
    {"cam": ANAT_W, "units": [("army", OT, 1310, (32.0, 39.2), 3, {"to": (30.4, 39.9)})]},
    {"cam": BITHYNIA, "labels": ["Бурса", "Никея"]},
    {"cam": BITHYNIA, "labels": ["Бурса", "Никея"]},
    {"cam": BITHYNIA, "layer": "1301", "reveal": "1326", "reveal_dir": "w", "badge": "1326", "labels": ["Бурса"],
     "arrows": [("Сёгют", "Бурса", 0.15)]},
    {"cam": BITHYNIA, "layer": "1326", "labels": ["Бурса"], "marks": [("pulse", (29.06, 40.19))]},
    {"cam": MARMARA, "layer": "1326", "reveal": "1340", "reveal_dir": "n", "badge": "1331 – 1337",
     "labels": ["Никея", "Никомедия"]},
    {"cam": MARMARA, "layer": "1340", "regions": [("МРАМОРНОЕ МОРЕ", "", (28.0, 40.7))], "labels": ["Бурса"]},
    {"cam": MARMARA, "labels": ["Бурса"]},
    {"cam": STRAITS, "badge": "1354", "labels": ["Галлиполи"], "marks": [("pulse", (26.67, 40.41))]},
    {"cam": STRAITS, "layer": "1340", "reveal": "1354", "reveal_dir": "e", "labels": ["Галлиполи"],
     "arrows": [("_Пролив-А", "_Пролив-Е", 0.3)], "units": [("ship", OT, 1354, (26.8, 40.3), 2, {"to": (26.6, 40.45)})]},
    {"cam": STRAITS, "layer": "1354", "labels": ["Галлиполи"],
     "regions": [("ЕВРОПА", "", (26.4, 41.0)), ("АЗИЯ", "", (27.3, 40.0))]},
    {"cam": STRAITS, "labels": ["Галлиполи"], "regions": [("ДАРДАНЕЛЛЫ", "", (26.2, 40.15))]},
    # 42–59 Балканы
    {"cam": THRACE, "labels": ["Галлиполи"], "arrows": [("Галлиполи", "_Фракия", 0.12)],
     "units": [("army", OT, 1362, (26.7, 40.6), 4, {"to": (26.6, 41.3)})]},
    {"cam": THRACE, "layer": "1354", "reveal": "1369", "reveal_dir": "n", "badge": "1360-е", "labels": ["Эдирне"]},
    {"cam": THRACE, "layer": "1369", "labels": ["Эдирне"], "marks": [("pulse", (26.56, 41.68))]},
    {"cam": THRACE, "labels": ["Эдирне"], "inset": "i_janissaries",
     "stats": [("ЯНЫЧАРЫ — «НОВОЕ ВОЙСКО»", (26.7, 42.4), "y")]},
    {"cam": THRACE, "labels": ["Эдирне"], "inset": "i_janissaries"},
    {"cam": THRACE, "labels": ["Эдирне"], "inset": "i_janissaries"},
    {"cam": THRACE, "labels": ["Эдирне"], "units": [("army", OT, 1370, (26.3, 41.7), 4)]},
    {"cam": KOSOVO, "layer": "1389", "badge": "1389", "labels": ["Косово поле"], "marks": [("x", (21.1, 42.73))],
     "units": [("army", OT, 1389, (21.6, 42.4), 3, {"to": (21.2, 42.65)}),
               ("army", "serbia", 1389, (20.9, 43.1), 3, {"to": (21.05, 42.8)})]},
    {"cam": KOSOVO, "labels": ["Косово поле"], "marks": [("x", (21.1, 42.73))]},
    {"cam": KOSOVO, "labels": ["Косово поле"], "marks": [("x", (21.1, 42.73))]},
    {"cam": BALKANS, "layer": "1389", "reveal": "1390", "reveal_dir": "n", "labels": ["Косово поле"]},
    {"cam": BALKANS, "layer": "1390", "portrait": BAYEZID},
    {"cam": BALKANS, "portrait": BAYEZID},
    {"cam": BAL_AN, "portrait": BAYEZID, "stats": [("ЙЫЛДЫРЫМ — «МОЛНИЯ»", (27.5, 44.0), "y")]},
    {"cam": BAL_AN, "layer": "1400", "badge": "1390-е",
     "arrows": [("Эдирне", "Анкара", 0.15), ("Анкара", "_Болгария", 0.2, 0.5)]},
    {"cam": NICOP, "layer": "1396", "badge": "1396", "labels": ["Никополь"], "marks": [("x", (24.9, 43.7))],
     "units": [("army", "hungary", 1396, (24.0, 44.4), 4, {"to": (24.8, 43.85)})]},
    {"cam": THRACE, "layer": "1400", "badge": "1394 – 1402", "labels": ["Константинополь"],
     "units": [("army", OT, 1395, (28.3, 41.3), 3)]},
    {"cam": CPL_W, "labels": ["Константинополь"], "stats": [("8 ЛЕТ", (28.85, 41.2), "y")]},
    # 60–74 Тамерлан
    {"cam": EAST, "layer": "1400", "badge": "1400", "arrows": [("_Средняя Азия", "_Анатолия-восток", 0.1)]},
    {"cam": EAST, "portrait": TIMUR},
    {"cam": ANKARA, "badge": "1402", "labels": ["Анкара"], "marks": [("x", (32.85, 39.93))],
     "units": [("army", OT, 1402, (31.8, 40.1), 4, {"to": (32.6, 39.95)}),
               ("army", "timurid", 1402, (34.2, 39.8), 4, {"to": (33.1, 39.9)})]},
    {"cam": ANKARA, "labels": ["Анкара"], "units": [("army", "beylik", 1402, (32.4, 39.7), 2, {"to": (33.0, 39.85)})]},
    {"cam": ANKARA, "labels": ["Анкара"], "portrait": BAYEZID},
    {"cam": ANAT, "layer": "1400", "reveal": "1402", "reveal_dir": "w", "badge": "1402"},
    {"cam": ANAT, "layer": "1402", "portrait": TIMUR},
    {"cam": BAL_AN, "badge": "1402 – 1413", "units": [("army", OT, 1405, (29.5, 40.2), 2), ("army", OT, 1405, (26.6, 41.7), 2),
                                                       ("army", OT, 1405, (35.8, 40.6), 2)]},
    {"cam": BAL_AN, "layer": "1402", "reveal": "1413", "reveal_dir": "e", "badge": "1413"},
    {"cam": CPL_W, "layer": "1413", "labels": ["Константинополь"]},
    {"cam": BAL_AN, "layer": "1413", "reveal": "1450", "reveal_dir": "e", "badge": "1421 – 1451"},
    {"cam": VARNA, "layer": "1450", "badge": "1444", "labels": ["Варна"], "marks": [("x", (27.91, 43.21))],
     "units": [("army", "hungary", 1444, (26.5, 44.0), 4, {"to": (27.7, 43.3)})]},
    {"cam": VARNA, "labels": ["Варна"], "marks": [("x", (27.91, 43.21))]},
    {"cam": VARNA, "labels": ["Варна"]},
    {"cam": BAL_AN, "badge": "≈ 1450"},
    # 75–104 Мехмед Завоеватель
    {"cam": BAL_AN, "layer": "1451", "badge": "1451", "portrait": MEHMED},
    {"cam": CPL_W, "labels": ["Константинополь"], "portrait": MEHMED},
    {"cam": THRACE, "labels": ["Константинополь"], "marks": [("pulse", (28.97, 41.01))]},
    {"cam": CPL, "labels": ["Константинополь", "Румелихисар"], "marks": [("pulse", (29.06, 41.09))]},
    {"cam": CPL, "labels": ["Константинополь"], "inset": "i_urban_cannon"},
    {"cam": CPL, "labels": ["Константинополь"], "inset": "i_urban_cannon", "stats": [("> 500 КГ", (28.88, 41.06), "y")]},
    {"cam": CPL, "labels": ["Константинополь"], "inset": "i_urban_cannon", "stats": [("60 БЫКОВ", (28.88, 41.06), "y")]},
    {"cam": CPL, "badge": "04.1453", "labels": ["Константинополь"],
     "units": [("army", OT, 1453, (28.88, 41.06), 4), ("ship", OT, 1453, (29.05, 40.97), 3)]},
    {"cam": CPL, "labels": ["Константинополь"], "route": ["_цепь-1", "_цепь-2"],
     "regions": [("ЗОЛОТОЙ РОГ", "", (28.96, 41.055))]},
    {"cam": CPL, "labels": ["Константинополь"], "arrows": [("_Долмабахче", "_Касымпаша", 0.4)], "inset": "i_ships_overland"},
    {"cam": CPL, "labels": ["Константинополь"], "stats": [("≈ 70 КОРАБЛЕЙ", (28.95, 41.08), "y")],
     "units": [("ship", OT, 1453, (28.965, 41.05), 3)]},
    {"cam": CPL, "labels": ["Константинополь"], "stats": [("7 НЕДЕЛЬ", (28.9, 41.06), "y")],
     "units": [("fire", "x", 1453, (28.93, 41.02), 2)]},
    {"cam": CPL, "labels": ["Константинополь"]},
    {"cam": CPL, "labels": ["Константинополь"], "units": [("army", "byz", 1453, (28.93, 41.025), 2)]},
    {"cam": CPL, "badge": "29.05.1453", "labels": ["Константинополь"],
     "units": [("fire", "x", 1453, (28.96, 41.01), 4), ("army", OT, 1453, (28.88, 41.03), 4, {"to": (28.95, 41.015)})]},
    {"cam": CPL, "labels": ["Константинополь"], "units": [("fire", "x", 1453, (28.96, 41.01), 3)]},
    {"cam": CPL, "labels": ["Константинополь"], "units": [("army", OT, 1453, (28.9, 41.04), 2, {"to": (28.94, 41.03)})]},
    {"cam": CPL, "labels": ["Константинополь"]},
    {"cam": CPL, "layer": "1453", "labels": ["Константинополь"], "inset": "i_mehmed_enters"},
    {"cam": CPL, "labels": ["Константинополь"], "inset": "i_mehmed_enters"},
    {"cam": CPL_W, "labels": ["Стамбул"], "marks": [("pulse", (28.97, 41.01))]},
    {"cam": BAL_AN, "labels": ["Стамбул"],
     "arrows": [("Бурса", "Стамбул", 0.15), ("Эдирне", "Стамбул", -0.15, 0.3), ("Салоники", "Стамбул", 0.2, 0.6)]},
    {"cam": CPL_W, "labels": ["Стамбул"]},
    {"cam": BAL_AN, "portrait": MEHMED, "stats": [("ФАТИХ — «ЗАВОЕВАТЕЛЬ»", (27.0, 44.5), "y")]},
    {"cam": BAL_AN, "portrait": MEHMED, "stats": [("КАЙСЕР-И РУМ — «ЦЕЗАРЬ РИМА»", (27.0, 44.5), "y")]},
    {"cam": BALKANS, "layer": "1453", "reveal": "1481", "reveal_dir": "w", "badge": "1459 – 1463",
     "labels": ["Сараево", "Белград"]},
    {"cam": EMPIRE_1500, "layer": "1481", "badge": "1461", "labels": ["Трапезунд"], "marks": [("pulse", (39.72, 41.0))]},
    {"cam": BLACKSEA, "badge": "1475", "labels": ["Бахчисарай"]},
    {"cam": ITALY, "badge": "1480", "labels": ["Отранто", "Рим"], "arrows": [("_Македония", "Отранто", 0.2)],
     "units": [("ship", OT, 1480, (19.3, 40.0), 3, {"to": (18.7, 40.15)})]},
    {"cam": ITALY, "badge": "1481", "labels": ["Отранто", "Рим"], "marks": [("x", (12.48, 41.9))]},
    # 105–120 Селим Грозный
    {"cam": EMPIRE_1500, "layer": "1500", "badge": "1481 – 1512"},
    {"cam": MED, "badge": "1492", "labels": ["Мадрид"]},
    {"cam": MED, "labels": ["Стамбул", "Салоники"],
     "arrows": [("_Испания", "Салоники", 0.15), ("_Испания", "Стамбул", -0.1, 0.4)],
     "units": [("ship", OT, 1492, (8.0, 37.8), 3, {"to": (22.0, 37.0)})]},
    {"cam": MED, "labels": ["Мадрид", "Стамбул"]},
    {"cam": EMPIRE_1500, "badge": "1512", "portrait": SELIM},
    {"cam": CHALD, "labels": ["Тебриз"]},
    {"cam": CHALD, "badge": "1514", "labels": ["Чалдыран", "Тебриз"], "marks": [("x", (44.0, 39.1))],
     "units": [("army", OT, 1514, (42.6, 39.3), 4, {"to": (43.7, 39.1)}),
               ("army", "safavid", 1514, (45.4, 38.9), 3, {"to": (44.3, 39.1)})]},
    {"cam": CHALD, "layer": "1500", "reveal": "1514", "reveal_dir": "e", "labels": ["Тебриз"]},
    {"cam": SYRIA_EG, "layer": "1514", "badge": "1516"},
    {"cam": SYRIA_EG, "labels": ["Мардж-Дабик", "Алеппо", "Дамаск"], "marks": [("x", (37.3, 36.53))],
     "arrows": [("_Анатолия-восток", "Мардж-Дабик", 0.15)]},
    {"cam": SYRIA_EG, "layer": "1514", "reveal": "1517", "reveal_dir": "s", "badge": "1517", "labels": ["Каир"],
     "arrows": [("Дамаск", "Каир", 0.2)]},
    {"cam": ARABIA, "layer": "1517", "labels": ["Мекка", "Медина", "Каир"], "marks": [("pulse", (39.83, 21.42))]},
    {"cam": ARABIA, "labels": ["Мекка", "Медина"]},
    {"cam": EMPIRE_1500, "layer": "1500", "reveal": "1517", "reveal_dir": "s", "badge": "1512 – 1520",
     "stats": [("× 2", (36.0, 44.0), "y")]},
    {"cam": EMPIRE_1500, "layer": "1517", "portrait": SELIM, "stats": [("7 ВЕЛИКИХ ВИЗИРЕЙ КАЗНЕНО", (36.0, 44.0), "y")]},
    {"cam": EMPIRE_1500, "portrait": SELIM},
    # 121–151 Сулейман Великолепный
    {"cam": EMPIRE_1500, "badge": "1520", "portrait": SULEIMAN_P},
    {"cam": EMPIRE_1500, "portrait": SULEIMAN_P, "stats": [("КАНУНИ — «ЗАКОНОДАТЕЛЬ»", (36.0, 44.0), "y")]},
    {"cam": HUNG, "layer": "1517", "reveal": "1521", "reveal_dir": "n", "badge": "1521", "labels": ["Белград"],
     "units": [("army", OT, 1521, (21.0, 44.2), 3, {"to": (20.55, 44.75)})]},
    {"cam": RHODES_Z, "layer": "1521", "reveal": "1522", "reveal_dir": "w", "badge": "1522", "labels": ["Родос"],
     "units": [("ship", OT, 1522, (28.9, 36.7), 3, {"to": (28.4, 36.5)})]},
    {"cam": HUNG, "layer": "1522", "badge": "1526", "labels": ["Мохач"], "marks": [("x", (18.68, 45.99))],
     "units": [("army", OT, 1526, (19.0, 45.3), 4, {"to": (18.75, 45.9)}),
               ("army", "hungary", 1526, (18.6, 46.8), 3, {"to": (18.7, 46.1)})]},
    {"cam": HUNG, "labels": ["Мохач"], "marks": [("x", (18.68, 45.99))], "stats": [("2 ЧАСА", (18.3, 45.6), "y")]},
    {"cam": HUNG, "labels": ["Мохач"]},
    {"cam": HUNG, "layer": "1522", "reveal": "1526", "reveal_dir": "n", "badge": "1526 – 1541", "labels": ["Буда"]},
    {"cam": HUNG, "layer": "1526", "labels": ["Буда", "Вена"]},
    {"cam": VIENNA, "badge": "1529", "labels": ["Вена"], "arrows": [("Буда", "Вена", 0.15)],
     "units": [("army", OT, 1529, (17.8, 47.8), 4, {"to": (16.6, 48.15)})]},
    {"cam": VIENNA, "labels": ["Вена"], "units": [("army", OT, 1529, (16.55, 48.12), 4)]},
    {"cam": VIENNA, "labels": ["Вена"], "units": [("army", OT, 1529, (16.6, 48.1), 3, {"to": (17.6, 47.7)})]},
    {"cam": DANUBE, "labels": ["Вена", "Буда"]},
    {"cam": IRAQ_C, "layer": "1526", "reveal": "1534", "reveal_dir": "e", "badge": "1534", "labels": ["Багдад", "Басра"],
     "arrows": [("Мосул", "Багдад", 0.15)]},
    {"cam": MED, "layer": "1534", "portrait": BARBAROSSA, "labels": ["Алжир"]},
    {"cam": MED, "portrait": BARBAROSSA, "units": [("ship", OT, 1535, (15.0, 37.5), 5, {"to": (19.5, 36.0)})]},
    {"cam": LEPANTO_Z, "badge": "1538", "labels": ["Превеза"], "marks": [("x", (20.75, 38.96))],
     "units": [("ship", OT, 1538, (21.0, 38.7), 3), ("ship", "venice", 1538, (20.2, 39.1), 3, {"left": True})]},
    {"cam": NAFRICA, "layer": "1534", "reveal": "1571", "reveal_dir": "w", "badge": "1529 – 1574",
     "labels": ["Алжир", "Тунис", "Триполи"]},
    {"cam": RED_SEA, "layer": "1551", "badge": "1538", "labels": ["Суэц", "Диу"],
     "arrows": [("Суэц", "_Аден", 0.1), ("_Аден", "Диу", -0.15, 0.6)],
     "units": [("ship", OT, 1538, (40.0, 18.0), 3, {"to": (60.0, 17.0)})]},
    {"cam": EMPIRE, "layer": "1566", "badge": "1520 – 1566", "portrait": SULEIMAN_P, "stats": [("46 ЛЕТ", (30.0, 46.0), "y")]},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_hurrem"},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_hurrem"},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_hurrem"},
    {"cam": EMPIRE, "portrait": SULEIMAN_P, "stats": [("КАНУНИ — «ЗАКОНОДАТЕЛЬ»", (30.0, 46.0), "y")]},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_suleymaniye"},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_suleymaniye", "stats": [("> 300 ЗДАНИЙ", (28.7, 41.25), "y")]},
    {"cam": EMPIRE, "stats": [("15–20 МЛН ЧЕЛОВЕК", (30.0, 46.0), "y")]},
    {"cam": EMPIRE},
    {"cam": MALTA_Z, "badge": "1565", "labels": ["Мальта"], "marks": [("x", (14.45, 35.9))],
     "units": [("ship", OT, 1565, (15.2, 36.3), 4, {"to": (14.6, 35.95)})], "stats": [("4 МЕСЯЦА", (14.4, 36.3), "y")]},
    {"cam": HUNG, "badge": "1566", "labels": ["Сигетвар"], "marks": [("x", (17.8, 46.05))], "portrait": SULEIMAN_P},
    {"cam": HUNG, "labels": ["Сигетвар"], "units": [("army", OT, 1566, (17.9, 45.9), 4)]},
    # 152–167 Как устроена империя
    {"cam": EMPIRE, "layer": "1566", "badge": "1566"},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_topkapi", "stats": [("СУЛТАН", (28.7, 41.25), "y")]},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_topkapi"},
    {"cam": CPL_W, "labels": ["Стамбул"], "stats": [("СУЛТАН", (28.7, 41.25), "w"), ("ВЕЛИКИЙ ВИЗИРЬ", (28.7, 41.15), "y")]},
    {"cam": BALKANS, "stats": [("СИПАХИ", (24.0, 43.0), "y")], "units": [("army", OT, 1560, (23.5, 42.5), 3)]},
    {"cam": BALKANS, "inset": "i_janissaries", "stats": [("ДЕВШИРМЕ — «СБОР МАЛЬЧИКОВ»", (23.0, 43.6), "y")]},
    {"cam": BALKANS, "labels": ["Сараево", "София"],
     "arrows": [("Сараево", "Стамбул", 0.15), ("София", "Стамбул", -0.1, 0.3)]},
    {"cam": BALKANS, "labels": ["Стамбул"]},
    {"cam": BALKANS, "labels": ["Стамбул"]},
    {"cam": BALKANS, "labels": ["Сараево", "Стамбул"], "stats": [("СЫН ПАСТУХА → ВЕЛИКИЙ ВИЗИРЬ", (23.0, 44.2), "y")]},
    {"cam": BALKANS, "labels": ["Сараево", "Стамбул"], "arrows": [("Сараево", "Стамбул", 0.15)]},
    {"cam": EMPIRE_1500, "regions": MILLETS, "names_off": True},
    {"cam": EMPIRE_1500, "regions": MILLETS, "names_off": True},
    {"cam": CPL, "labels": ["Стамбул"]},
    {"cam": EMPIRE_1500},
    {"cam": EMPIRE_1500, "labels": ["Стамбул"], "marks": [("pulse", (28.97, 41.01))]},
    # 168–189 После Сулеймана
    {"cam": EMPIRE_1500, "badge": "1566 – 1574"},
    {"cam": CYPRUS_Z, "layer": "1566", "reveal": "1571", "reveal_dir": "w", "badge": "1571", "labels": ["Никосия"],
     "units": [("ship", OT, 1570, (32.0, 36.2), 3, {"to": (33.0, 35.4)})]},
    {"cam": MED, "layer": "1571", "labels": ["Венеция", "Рим"]},
    {"cam": LEPANTO_Z, "labels": ["Лепанто"], "marks": [("x", (21.4, 38.25))], "inset": "i_lepanto",
     "units": [("ship", "venice", 1571, (20.9, 38.3), 3), ("fire", "x", 1571, (21.3, 38.25), 3)]},
    {"cam": MED, "labels": ["Венеция", "Рим"]},
    {"cam": CPL_W, "labels": ["Стамбул"]},
    {"cam": MED, "stats": [("«ЗАБРАВ КИПР, МЫ ОТРУБИЛИ ВАМ РУКУ…»", (20.0, 41.5), "w")]},
    {"cam": MED, "badge": "1572", "units": [("ship", OT, 1572, (27.5, 38.5), 6)]},
    {"cam": EMPIRE_1500, "badge": "≈ 1600"},
    {"cam": CPL, "labels": ["Стамбул"]},
    {"cam": CPL, "labels": ["Стамбул"], "stats": [("«КЛЕТКА»", (28.9, 41.06), "y")]},
    {"cam": CPL, "labels": ["Стамбул"]},
    {"cam": CPL, "labels": ["Стамбул"], "inset": "i_harem", "stats": [("«ЖЕНСКИЙ СУЛТАНАТ»", (28.9, 41.08), "y")]},
    {"cam": CPL, "labels": ["Стамбул"], "units": [("fire", "x", 1622, (28.95, 41.01), 2)]},
    {"cam": EMPIRE, "arrows": [("_Атлантика", "_Испания", 0.15)]},
    {"cam": WORLD_S, "labels": ["Стамбул"], "arrows": [("_Испания", "_мыс", 0.25), ("_мыс", "_Индия", 0.25, 0.8)]},
    {"cam": EMPIRE},
    {"cam": BAGHDAD_Z, "badge": "1638", "labels": ["Багдад"],
     "units": [("army", OT, 1638, (43.4, 34.3), 3, {"to": (44.2, 33.45)})]},
    {"cam": EMPIRE_1500, "badge": "1656 – 1683"},
    {"cam": CRETE_Z, "layer": "1571", "reveal": "1669", "reveal_dir": "e", "badge": "1669", "labels": ["Кандия"],
     "stats": [("21 ГОД", (25.0, 34.6), "y")]},
    {"cam": EMPIRE, "layer": "1683", "badge": "1683", "title": ("ОСМАНСКАЯ ИМПЕРИЯ", (30.0, 46.5)), "names_off": True},
    {"cam": EMPIRE, "stats": [("≈ 5 000 000 КМ²", (30.0, 46.0), "y")]},
    # 190–201 Вена
    {"cam": DANUBE, "badge": "1683", "labels": ["Белград", "Вена"], "arrows": [("Белград", "Вена", 0.15)],
     "units": [("army", OT, 1683, (20.0, 45.5), 4, {"to": (17.0, 47.9)})]},
    {"cam": DANUBE, "labels": ["Вена"], "stats": [("≈ 150 000", (19.5, 46.8), "y")]},
    {"cam": VIENNA, "badge": "07.1683", "labels": ["Вена"], "stats": [("≈ 15 000", (16.37, 47.9), "w")],
     "units": [("army", OT, 1683, (16.6, 48.1), 4), ("army", OT, 1683, (16.2, 48.1), 3)]},
    {"cam": VIENNA, "labels": ["Вена"], "units": [("fire", "x", 1683, (16.37, 48.21), 2)]},
    {"cam": VIENNA, "labels": ["Вена"], "units": [("fire", "x", 1683, (16.37, 48.21), 3)]},
    {"cam": VIENNA, "badge": "12.09.1683", "labels": ["Вена"], "portrait": SOBIESKI, "arrows": [("_Север", "Вена", 0.1)],
     "units": [("army", "poland", 1683, (16.3, 48.7), 4, {"to": (16.32, 48.28)})]},
    {"cam": VIENNA, "labels": ["Вена"], "inset": "i_hussars"},
    {"cam": VIENNA, "labels": ["Вена"], "inset": "i_hussars", "stats": [("≈ 20 000 ВСАДНИКОВ", (16.4, 48.65), "y")]},
    {"cam": VIENNA, "labels": ["Вена"], "units": [("army", OT, 1683, (16.5, 48.1), 4, {"to": (17.8, 47.6)})]},
    {"cam": VIENNA, "labels": ["Вена"], "inset": "i_coffeehouse"},
    {"cam": DANUBE, "labels": ["Белград"], "marks": [("x", (20.46, 44.82))]},
    {"cam": EMPIRE},
    # 202–219 Отступление
    {"cam": DANUBE, "badge": "1684 – 1699",
     "arrows": [("Вена", "Буда", 0.15), ("_Польша", "Каменец", 0.1, 0.3), ("_Венеция", "_Греция-север", 0.2, 0.6)]},
    {"cam": DANUBE, "stats": [("16 ЛЕТ ВОЙНЫ", (19.5, 48.8), "y")]},
    {"cam": DANUBE, "layer": "1683", "reveal": "1699", "reveal_dir": "s", "badge": "1699", "labels": ["Карловиц"]},
    {"cam": DANUBE, "layer": "1699", "labels": ["Буда", "Белград"]},
    {"cam": EMPIRE_1500},
    {"cam": EMPIRE_1500, "arrows": [("Вена", "Белград", 0.15)]},
    {"cam": CPL_W, "badge": "1718 – 1730", "labels": ["Стамбул"], "inset": "i_tulip_era",
     "stats": [("ЭПОХА ТЮЛЬПАНОВ", (28.7, 41.3), "y")]},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_tulip_era"},
    {"cam": CPL_W, "badge": "1727", "labels": ["Стамбул"], "stats": [("ПЕРВАЯ ТИПОГРАФИЯ", (28.7, 41.3), "y")]},
    {"cam": CPL_W, "labels": ["Стамбул"], "stats": [("ГУТЕНБЕРГ: ≈ 1450", (28.7, 41.3), "w")]},
    {"cam": EUROPE_ME, "layer": "1774", "badge": "1768"},
    {"cam": BLACKSEA, "regions": [("РОССИЙСКАЯ ИМПЕРИЯ", "", (36.0, 49.0))]},
    {"cam": CRIMEA_Z, "badge": "1774", "labels": ["Бахчисарай"]},
    {"cam": CRIMEA_Z, "layer": "1774", "reveal": "1783", "reveal_dir": "s", "badge": "1783", "labels": ["Бахчисарай"]},
    {"cam": MED, "layer": "1783", "badge": "1798", "labels": ["Тулон", "Александрия"], "arrows": [("Тулон", "Александрия", 0.15)],
     "units": [("ship", "france", 1798, (12.0, 37.0), 4, {"to": (28.0, 32.0)})]},
    {"cam": EGYPT_Z, "badge": "1801", "labels": ["Александрия", "Каир"], "units": [("ship", "britain", 1801, (29.0, 32.2), 3)]},
    {"cam": EGYPT_Z, "badge": "1805", "labels": ["Каир"], "portrait": MALI},
    {"cam": EGYPT_Z, "layer": "1783", "reveal": "1805", "reveal_dir": "s", "labels": ["Каир"], "portrait": MALI},
    # 220–257 Больной человек Европы
    {"cam": BALKANS, "layer": "1805", "badge": "1800"},
    {"cam": BALKANS, "layer": "1805", "reveal": "1817", "reveal_dir": "n", "badge": "1804 – 1817", "labels": ["Белград"],
     "units": [("fire", "x", 1804, (20.8, 44.2), 3)]},
    {"cam": GREECE, "layer": "1817", "badge": "1821", "labels": ["Афины"],
     "units": [("fire", "x", 1821, (22.2, 37.6), 3), ("fire", "x", 1821, (21.6, 38.5), 2)]},
    {"cam": GREECE, "labels": ["Афины"]},
    {"cam": NAVARINO, "badge": "1827", "labels": ["Наварин"], "marks": [("x", (21.68, 36.93))],
     "units": [("ship", "britain", 1827, (21.4, 36.85), 3), ("fire", "x", 1827, (21.68, 36.93), 3)]},
    {"cam": GREECE, "layer": "1817", "reveal": "1830", "reveal_dir": "n", "badge": "1830", "labels": ["Афины"]},
    {"cam": ALGERIA, "layer": "1830", "labels": ["Алжир"], "units": [("ship", "france", 1830, (3.5, 38.5), 3, {"to": (3.0, 37.0)})]},
    {"cam": CPL_W, "labels": ["Стамбул"]},
    {"cam": CPL_W, "labels": ["Стамбул"], "units": [("army", "red", 1826, (28.93, 41.01), 3)]},
    {"cam": CPL, "badge": "1826", "labels": ["Стамбул"], "units": [("army", "red", 1826, (28.94, 41.01), 3)]},
    {"cam": CPL, "labels": ["Стамбул"], "units": [("fire", "x", 1826, (28.95, 41.01), 4)]},
    {"cam": CPL, "labels": ["Стамбул"], "stats": [("«БЛАГОДЕТЕЛЬНОЕ ПРОИСШЕСТВИЕ»", (28.95, 41.08), "y")]},
    {"cam": EMPIRE_1500, "badge": "1839", "stats": [("ТАНЗИМАТ — «УПОРЯДОЧЕНИЕ»", (33.0, 44.0), "y")]},
    {"cam": EMPIRE_1500},
    {"cam": EMPIRE_1500, "route": ["Стамбул", "Эдирне", "София", "Белград"]},
    {"cam": BLACKSEA, "badge": "1853 – 1856", "labels": ["Стамбул"],
     "units": [("ship", "britain", 1854, (30.5, 43.5), 3), ("ship", "france", 1854, (32.0, 43.0), 3)]},
    {"cam": EMPIRE_1500},
    {"cam": EMPIRE_1500, "stats": [("«БОЛЬНОЙ ЧЕЛОВЕК ЕВРОПЫ»", (33.0, 44.0), "y")]},
    {"cam": EMPIRE_1500},
    {"cam": EMPIRE_1500, "badge": "1875", "stats": [("БАНКРОТСТВО", (33.0, 44.0), "y")]},
    {"cam": EMPIRE_1500},
    {"cam": CPL_W, "badge": "1876", "labels": ["Стамбул"], "stats": [("КОНСТИТУЦИЯ", (28.7, 41.3), "y")]},
    {"cam": CPL_W, "badge": "1878", "labels": ["Стамбул"], "portrait": ABDULHAMID},
    {"cam": CPL_W, "badge": "1878 – 1908", "labels": ["Стамбул"], "portrait": ABDULHAMID},
    {"cam": BALKANS, "layer": "1830", "reveal": "1878", "reveal_dir": "n", "badge": "1878"},
    {"cam": BALKANS, "layer": "1878", "labels": ["Белград", "Бухарест"]},
    {"cam": BALKANS, "labels": ["София"]},
    {"cam": MIDEAST, "labels": ["Сараево", "Никосия"], "marks": [("pulse", (18.41, 43.86)), ("pulse", (33.36, 35.17))]},
    {"cam": TUNIS_Z, "layer": "1878", "reveal": "1881", "reveal_dir": "w", "badge": "1881", "labels": ["Тунис"]},
    {"cam": EGYPT_Z, "layer": "1881", "reveal": "1882", "reveal_dir": "s", "badge": "1882", "labels": ["Каир", "Александрия"],
     "units": [("ship", "britain", 1882, (29.5, 32.0), 3, {"to": (29.9, 31.4)})]},
    {"cam": BALKANS, "layer": "1882", "badge": "1908", "labels": ["Салоники"], "inset": "i_young_turks"},
    {"cam": EMPIRE_1500},
    {"cam": LIBYA_Z, "layer": "1882", "reveal": "1911", "reveal_dir": "s", "badge": "1911", "labels": ["Триполи"],
     "units": [("ship", "italy", 1911, (13.5, 34.5), 3, {"to": (13.2, 33.1)})]},
    {"cam": BALKANS, "layer": "1911", "badge": "1912",
     "arrows": [("Белград", "_Македония", 0.1), ("София", "Эдирне", 0.15, 0.2), ("Афины", "Салоники", 0.15, 0.4),
                ("_Черногория", "_Македония-юг", -0.1, 0.6)]},
    {"cam": BALKANS, "stats": [("ПЕРВАЯ БАЛКАНСКАЯ ВОЙНА", (23.0, 44.5), "y")]},
    {"cam": BALKANS, "layer": "1911", "reveal": "1914", "reveal_dir": "e", "badge": "1913"},
    {"cam": BALKANS, "layer": "1914", "stats": [("≈ 500 ЛЕТ", (23.0, 44.5), "y")]},
    {"cam": BAL_AN, "arrows": [("_Македония", "Стамбул", 0.15), ("_Болгария", "Анкара", 0.2, 0.4)]},
    # 258–278 Первая мировая
    {"cam": EUROPE_ME, "layer": "1914", "badge": "1914"},
    {"cam": EUROPE_ME, "labels": ["Берлин", "Вена", "Стамбул"]},
    {"cam": GALLI15, "badge": "1915", "labels": ["Галлиполи"], "inset": "i_gallipoli",
     "units": [("ship", "britain", 1915, (25.9, 40.05), 3), ("army", "britain", 1915, (26.2, 40.1), 3, {"to": (26.3, 40.2)})]},
    {"cam": GALLI15, "labels": ["Галлиполи"], "stats": [("9 МЕСЯЦЕВ", (26.6, 40.55), "y")]},
    {"cam": GALLI15, "labels": ["Галлиполи"], "portrait": KEMAL},
    {"cam": TURKEY, "badge": "1915", "stats": [("ГЕНОЦИД АРМЯН", (37.0, 42.3), "y")]},
    {"cam": TURKEY, "stats": [("ГЕНОЦИД АРМЯН", (37.0, 42.3), "y")]},
    {"cam": TURKEY, "stats": [("ГЕНОЦИД АРМЯН", (37.0, 42.3), "y")]},
    {"cam": LEVANT, "labels": ["Бейрут", "Дамаск"]},
    {"cam": KUT_Z, "badge": "1916", "labels": ["Кут", "Багдад"], "marks": [("x", (45.82, 32.5))]},
    {"cam": ARABIA, "layer": "1914", "reveal": "1916", "reveal_dir": "n", "labels": ["Мекка", "Медина"],
     "arrows": [("Мекка", "Медина", 0.1), ("Медина", "Акаба", 0.1, 0.5)]},
    {"cam": ARABIA, "layer": "1916", "labels": ["Медина", "Акаба"],
     "units": [("army", "arab", 1917, (37.5, 27.0), 3, {"to": (35.3, 29.6)})]},
    {"cam": MIDEAST, "stats": [("СОГЛАШЕНИЕ САЙКСА — ПИКО", (38.0, 39.5), "y")], "route": ["Акаба", "Мосул"]},
    {"cam": MIDEAST, "layer": "1916", "reveal": "1918", "reveal_dir": "n", "badge": "1917", "labels": ["Багдад", "Иерусалим"]},
    {"cam": EUROPE_ME, "layer": "1918", "badge": "10.1918"},
    {"cam": CPL_W, "labels": ["Стамбул"], "units": [("ship", "britain", 1918, (29.0, 40.85), 3), ("ship", "france", 1918, (28.7, 40.8), 2)]},
    {"cam": TURKEY, "layer": "1920", "badge": "1920", "stats": [("СЕВРСКИЙ МИР", (35.0, 43.0), "y")]},
    {"cam": MIDEAST, "labels": ["Багдад", "Дамаск", "Иерусалим"]},
    {"cam": TURKEY, "labels": ["Смирна"]},
    {"cam": TURKEY, "labels": ["Анкара"]},
    {"cam": STRAITS, "labels": ["Стамбул", "Галлиполи"],
     "stats": [("ПРОЛИВЫ — ПОД МЕЖДУНАРОДНЫМ КОНТРОЛЕМ", (27.5, 41.4), "y")]},
    # 279–294 Конец империи
    {"cam": TURKEY, "labels": ["Анкара"], "marks": [("pulse", (32.85, 39.93))]},
    {"cam": ANKARA, "labels": ["Анкара"], "portrait": KEMAL},
    {"cam": TURKEY, "badge": "1919 – 1922"},
    {"cam": SAKARYA, "badge": "1921", "labels": ["Сакарья", "Анкара"], "marks": [("x", (32.0, 39.6))],
     "units": [("army", "greece", 1921, (30.6, 39.6), 3, {"to": (31.7, 39.6)}), ("army", OT, 1921, (32.6, 39.8), 3)]},
    {"cam": SMYRNA, "badge": "09.1922", "labels": ["Смирна"], "arrows": [("_Анкара-запад", "Смирна", 0.1)],
     "units": [("fire", "x", 1922, (27.14, 38.42), 3)]},
    {"cam": TURKEY, "layer": "1920", "reveal": "1922", "reveal_dir": "e", "labels": ["Смирна"],
     "arrows": [("Смирна", "_Измир-море", 0.2)]},
    {"cam": CPL_W, "layer": "1922", "badge": "01.11.1922", "labels": ["Стамбул"],
     "stats": [("СУЛТАНАТ УПРАЗДНЁН", (28.7, 41.3), "y")]},
    {"cam": CPL_W, "labels": ["Стамбул"], "inset": "i_last_sultan", "units": SHIP_OUT},
    {"cam": MED, "labels": ["Стамбул", "Рим"], "arrows": [("Стамбул", "Рим", 0.15)]},
    {"cam": ANAT, "stats": [("1299 – 1922: 623 ГОДА", (32.5, 42.5), "y")]},
    {"cam": TURKEY, "layer": "1923", "badge": "1923", "labels": ["Анкара"], "stats": [("ЛОЗАННСКИЙ МИР", (35.0, 43.0), "y")]},
    {"cam": TURKEY, "badge": "29.10.1923", "labels": ["Анкара"], "stats": [("ТУРЕЦКАЯ РЕСПУБЛИКА", (35.0, 43.0), "y")]},
    {"cam": TURKEY, "labels": ["Анкара"], "portrait": KEMAL, "stats": [("АТАТЮРК — «ОТЕЦ ТУРОК»", (36.0, 43.0), "y")]},
    {"cam": TURKEY, "badge": "1924", "labels": ["Анкара", "Стамбул"]},
    {"cam": TURKEY, "labels": ["Анкара"], "portrait": KEMAL},
    {"cam": TURKEY, "labels": ["Анкара"]},
    # 295–309 Наследие
    {"cam": EMPIRE, "layer": "1994", "badge": "СЕГОДНЯ", "names_off": True},
    {"cam": EMPIRE, "names_off": True, "stats": [("30+ ГОСУДАРСТВ", (30.0, 46.5), "y")]},
    {"cam": EMPIRE, "names_off": True,
     "regions": [("ВЕНГРИЯ", "", (19.4, 47.2)), ("ЙЕМЕН", "", (45.0, 15.5)), ("АЛЖИР", "", (3.0, 33.5)),
                 ("ИРАК", "", (43.5, 32.5))]},
    {"cam": EMPIRE, "names_off": True, "inset": "i_coffeehouse", "labels": ["Стамбул", "Вена"]},
    {"cam": EMPIRE, "names_off": True, "inset": "i_tulips"},
    {"cam": BALKANS, "names_off": True},
    {"cam": BALKANS, "names_off": True, "labels": ["Сараево", "Стамбул", "Эдирне"]},
    {"cam": EMPIRE, "names_off": True},
    {"cam": EMPIRE, "layer": "1683", "badge": "1299 – 1922", "names_off": True},
    {"cam": EMPIRE, "names_off": True, "stats": [("36 СУЛТАНОВ · 6 ВЕКОВ", (30.0, 46.5), "y")]},
    {"cam": SOGUT_Z, "layer": "1300", "badge": "≈ 1300", "labels": ["Сёгют"], "units": [("army", OT, 1300, (30.3, 39.95), 1)]},
    {"cam": CPL_W, "layer": "1922", "badge": "1922", "labels": ["Стамбул"], "units": SHIP_OUT},
    {"cam": EMPIRE, "layer": "1683", "badge": "1683", "title": ("ОСМАНСКАЯ ИМПЕРИЯ", (30.0, 46.5)), "names_off": True,
     "marks": [("?", (28.97, 41.01))]},
    {"cam": EMPIRE, "names_off": True},
    {"cam": EMPIRE, "names_off": True},
]

SCENES = [{k: v for k, v in s.items() if v is not None} for s in SCENES]
assert len(SCENES) == 309, len(SCENES)
