"""Границы Османской империи по годам: владения собраны из областей по историческим атласам, соседи — из базовых карт."""
import re


def names(*ns):
    return r"^(?:%s)(?: <|$)" % "|".join(re.escape(n) for n in ns)


N = None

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
               (39.5, 39.5), (39.0, 40.6), (37.5, 41.2), (35.0, 42.3), (32.0, 41.9), (29.5, 41.3), (29.1, 41.7), (25.8, 40.7), (25.9, 39.6), (26.7, 39.42), (26.75, 38.95), (26.3, 38.7), (26.2, 38.1)])
OTT_1450A = A([(26.0, 37.0), (29.5, 36.5), (30.8, 36.8), (31.5, 37.6), (32.0, 38.3), (33.6, 39.2), (35.0, 39.3),
               (36.5, 39.6), (37.8, 40.0), (37.6, 40.9), (36.2, 41.5), (35.4, 41.1), (34.0, 41.0), (32.5, 40.8),
               (31.8, 41.4), (29.5, 41.3), (29.1, 41.7), (25.8, 40.7), (25.9, 39.6), (26.7, 39.42), (26.75, 38.95), (26.3, 38.7), (26.2, 38.1)])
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
BOHEMIA = [(12.1, 50.3), (13.0, 50.5), (14.3, 51.0), (15.0, 50.95), (16.2, 50.6), (16.9, 50.4), (17.7, 50.3), (18.6, 49.9),
           (18.85, 49.5), (18.1, 49.0), (17.2, 48.75), (16.9, 48.5), (15.0, 48.85), (13.8, 48.6), (12.6, 49.3)]
W_SLOVAKIA = [(16.6, 48.0), (17.6, 47.8), (19.3, 48.8), (19.3, 49.5), (18.2, 49.5), (17.0, 48.9)]
LIKA = [(14.5, 45.2), (16.7, 45.2), (16.75, 44.2), (16.9, 43.0), (15.0, 43.0), (14.5, 44.0)]
STYRIA_S = [(14.6, 45.65), (16.45, 45.65), (16.45, 46.5), (14.9, 46.6)]
SZIGETVAR = [(17.3, 45.85), (18.1, 45.9), (18.05, 46.25), (17.4, 46.35)]  # до осени 1566 — у Габсбургов
TRANS_FILL = [(22.0, 45.2), (25.0, 45.2), (26.7, 45.5), (26.3, 46.5), (25.9, 47.4), (24.5, 47.9), (22.5, 47.9), (21.7, 47.2), (21.9, 46.3)]
OTT_FILL = [(18.3, 44.7), (21.5, 44.7), (21.5, 46.6), (20.6, 47.6), (18.6, 47.3), (18.3, 46.0)]
HABSBURG_1526 = [ROYAL_HUNGARY, CROATIA, AUSTRIA, BOHEMIA, W_SLOVAKIA, LIKA]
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

# европейская граница османов 1878 и 1913 годов (Эдирне и Галлиполи — османские)
THRACE_1880 = E([(24.0, 41.35), (24.4, 41.55), (25.3, 41.6), (25.9, 41.75), (26.3, 41.9), (26.6, 41.98), (27.0, 42.08), (28.1, 41.98),
                 (29.3, 41.5), (29.3, 40.3), (26.3, 39.8), (24.0, 40.3)])
THRACE_1913 = E([(26.0, 39.9), (26.04, 40.73), (26.3, 41.05), (26.33, 41.3), (26.1, 41.4), (26.2, 41.7), (26.35, 41.75), (26.6, 41.95),
                 (27.0, 42.08), (28.1, 41.98), (29.3, 41.5), (29.3, 40.3), (27.0, 39.9)])

# острова, Северная Африка, Аравия
RHODES = [(27.6, 35.85), (28.35, 35.85), (28.35, 36.5), (27.6, 36.5)]
CYPRUS = [(32.2, 34.5), (34.7, 34.5), (34.7, 35.75), (32.2, 35.75)]
CRETE = [(23.4, 34.8), (26.4, 34.8), (26.4, 35.7), (23.4, 35.7)]
ALGIERS = [(-1.8, 35.2), (-1.2, 35.9), (3.0, 37.0), (8.6, 37.1), (8.3, 35.0), (5.0, 34.6), (2.0, 34.3), (-1.6, 34.5)]
TUNIS = [(8.3, 37.1), (11.2, 37.4), (11.2, 35.2), (10.2, 33.8), (11.5, 33.1), (9.5, 32.0), (8.0, 33.0), (8.3, 35.0)]
TRIPOLI = [(11.5, 33.1), (13.0, 32.95), (15.2, 32.7), (17.5, 32.0), (19.6, 32.4), (21.5, 33.3), (25.1, 31.7),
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


WEST_BEY = A([(25.9, 36.6), (28.2, 36.4), (30.4, 36.6), (30.5, 37.6), (29.5, 38.3), (28.0, 38.9), (26.0, 39.0)])
SERB_1355 = E([(19.0, 42.2), (21.2, 42.9), (23.2, 42.4), (24.3, 41.6), (24.2, 40.85), (23.2, 40.9), (22.4, 40.5), (22.9, 39.4), (22.5, 38.8), (20.7, 38.7), (19.0, 40.5)])
ATTICA = [(21.0, 39.1), (21.2, 38.3), (22.6, 38.2), (23.1, 37.9), (24.4, 37.5), (24.8, 38.2), (23.4, 39.2), (22.5, 38.95)]
SINOP = A([(31.5, 40.5), (37.2, 40.6), (35.5, 42.5), (31.8, 42.3)])
JAZIRA = [(36.4, 37.2), (42.6, 37.4), (42.0, 35.8), (39.2, 33.8), (37.6, 34.6), (36.6, 36.0)]
DESERT = [(37.4, 34.6), (39.5, 34.0), (42.0, 33.0), (44.0, 32.0), (46.8, 29.9), (48.4, 29.2), (47.5, 28.0), (43.0, 29.5), (37.5, 32.0)]
MOLD_W = ("minus", MOLDAVIA, BESSARABIA)
OTT_1880 = ("year", 1880, names("Ottoman Empire"), [])
TUNIS_FR = ("and", OTT_1880, [(6.0, 38.0), (11.4, 38.0), (11.6, 33.15), (10.2, 32.2), (6.0, 31.5)])
LIBYA_IT = ("and", OTT_1880, [(8.0, 34.0), (25.2, 34.0), (25.2, 18.0), (8.0, 18.0)])
HATAY = [(35.6, 35.8), (36.7, 35.8), (36.7, 36.9), (36.0, 36.9), (35.6, 36.4)]
TURKEY = ("year", 1994, names("Turkey"), [])
BOSNIA_1400 = ("year", 1400, names("Bosnia"), [])
GREEK_1921 = A([(26.2, 40.4), (28.0, 40.5), (29.8, 40.6), (30.6, 40.3), (31.8, 39.85), (31.95, 39.3), (31.0, 38.7), (29.6, 38.0), (28.2, 37.7), (26.2, 38.0)])

# Лесбос, Хиос, Самос, Икария, Лемнос — греческие с 1912 года; Додеканес — итальянский (на карте серый)
AEGEAN_GR = ("and", ("year", 1930, names("Greece"), []), [(24.9, 37.4), (27.3, 37.4), (27.3, 40.1), (24.9, 40.1)])
DODEC = ("minus", [(26.2, 35.3), (28.4, 35.8), (28.4, 36.6), (27.6, 37.05), (26.9, 37.45), (26.2, 37.3)], TURKEY)
OTT_1500 = ("year", 1500, names("Ottoman Empire"), [])
OTT_1650 = ("year", 1650, names("Ottoman Empire"), [])
BYZ_1300 = ("year", 1300, names("Byzantine Empire"), [])
HUNG_1500 = ("year", 1500, names("Imperial Hungary"), [])
VASSALS_1500 = solid("wallachia", WALLACHIA) + hatch("ottoman", WALLACHIA) + solid("moldavia", MOLDAVIA) + \
    hatch("ottoman", MOLDAVIA)
EMPIRE_1700 = solid("ottoman", BALK_1700, ANAT_ALL, JAZIRA, IRAQ, MAMLUK, ALGIERS, TUNIS, TRIPOLI, BUDJAK, CRETE, CYPRUS,
                    RHODES) + solid("none", YEMEN)

LAYERS_SPEC = {
    # 1300: бейлики на месте Сельджукского султаната, Византия ещё держит Вифинию
    "1300": L(1300, K1300, solid("beylik", OTT_1400A) + solid("byz", BYZ_ANAT_1300) + solid("venice", CRETE) + solid("ottoman", SOGUT)),
    "1301": L(frm="1300", keys=[(names("Seljuk Caliphate"), "beylik")]),
    "1326": L(frm="1301", edits=solid("ottoman", OTT_1326)),
    "1340": L(frm="1326", edits=solid("ottoman", OTT_1340)),
    "1354": L(frm="1340", edits=solid("serbia", SERB_1355) + solid("none", ATTICA) + solid("ottoman", GALLIPOLI)),
    "1369": L(frm="1354", edits=solid("ottoman", THRACE_1369) + solid("byz", BYZ_CITY)),
    "1389": L(frm="1369", edits=solid("none", SERB_1355, BYZ_1300, ATTICA) + solid("beylik", ("minus", OTT_1389A, OTT_1340), WEST_BEY) + solid("venice", CRETE) +
              solid("ottoman", OTT_1389A, BALK_1389) + solid("serbia", SERBIA_1389) + solid("byz", BYZ_CITY, MOREA)),
    "1390": L(frm="1389", edits=hatch("ottoman", SERBIA_1389)),
    "1396": L(1400, K1400, solid("beylik", ANAT_ALL) + solid("ottoman", OTT_1389A, WEST_BEY, BALK_1389, BULG_N, THESSALY) +
              solid("serbia", SERBIA_1389) + hatch("ottoman", SERBIA_1389) + solid("byz", BYZ_CITY, MOREA) +
              solid("trebizond", TREBIZOND) + solid("venice", CRETE)),
    "1400": L(1400, K1400, solid("beylik", ANAT_ALL) + solid("ottoman", OTT_1400A, BALK_1389, BULG_N, THESSALY) +
              solid("serbia", SERBIA_1389) + hatch("ottoman", SERBIA_1389) + solid("byz", BYZ_CITY, MOREA) +
              solid("trebizond", TREBIZOND) + solid("venice", CRETE)),
    "1402": L(frm="1400", edits=solid("beylik", OTT_1400A) + solid("ottoman", OTT_1340)),
    "1413": L(frm="1402", edits=solid("ottoman", OTT_1389A)),
    "1450": L(frm="1400", keys=[(names("Timurid Empire"), N)],
              edits=solid("beylik", OTT_1400A) + solid("ottoman", OTT_1450A, BALK_1450) + solid("beylik", KARAMAN) +
              solid("serbia", SERBIA_1389) + hatch("ottoman", SERBIA_1389) + solid("byz", BYZ_CITY, MOREA)),
    "1451": L(frm="1450"),
    "1453": L(frm="1450", edits=solid("ottoman", BYZ_CITY)),
    "1463": L(frm="1453", edits=solid("ottoman", SERBIA_1389, BOSNIA_1400, MOREA, ATTICA, SINOP, TREBIZOND) + solid("wallachia", WALLACHIA) + hatch("ottoman", WALLACHIA)),
    "1481": L(1500, K1500, solid("none", MAMLUK_W) + solid("ottoman", OTT_1500) + VASSALS_1500 + hatch("ottoman", CRIMEA) +
              solid("venice", CRETE, CYPRUS) + solid("knights", RHODES) + solid("hungary", BELGRADE_STRIP) + solid("habsburg", ("minus", ("minus", AUSTRIA, HUNG_1500), OTT_1500), ("minus", STYRIA_S, HUNG_1500))),
    "1500": L(frm="1481"),
    "1514": L(frm="1481", edits=solid("ottoman", E_ANAT_1517)),
    "1517": L(frm="1514", edits=solid("ottoman", MAMLUK)),
    "1521": L(frm="1517", edits=solid("ottoman", BELGRADE_STRIP)),
    "1522": L(frm="1521", edits=solid("ottoman", RHODES)),
    # после Мохача: запад и север у Габсбургов, середина и восток — у Яноша Запольяи, вассала султана; Буда османская с 1541
    "1529": L(frm="1522", edits=hatch("ottoman", ("minus", ("minus", ("minus", ("minus", ("minus", HUNG_1500, ROYAL_HUNGARY), CROATIA), AUSTRIA), W_SLOVAKIA), LIKA)) + solid("habsburg", *HABSBURG_1526) + solid("ottoman", BELGRADE_STRIP, ALGIERS) + VASSALS_1500),
    "1534": L(frm="1529", edits=solid("none", DESERT) + solid("ottoman", JAZIRA, IRAQ, E_ANAT_1555)),
    "1541": L(frm="1522", edits=solid("habsburg", HUNG_1500) + solid("transylvania", ("and", HUNG_1500, TRANS_FILL)) + hatch("ottoman", ("and", HUNG_1500, TRANS_FILL)) + solid("ottoman", ("and", HUNG_1500, OTT_FILL)) + solid("none", DESERT) + solid("ottoman", BELGRADE_STRIP, HUNGARY_OTT, ALGIERS, JAZIRA, IRAQ, E_ANAT_1555) +
              VASSALS_1500 + solid("transylvania", TRANSYLVANIA, BANAT) + hatch("ottoman", TRANSYLVANIA, BANAT) + solid("habsburg", *HABSBURG_1526) + solid("habsburg", SZIGETVAR)),
    "1551": L(frm="1541", edits=solid("ottoman", TRIPOLI, YEMEN)),
    "1566": L(frm="1551", edits=solid("ottoman", BANAT, SZIGETVAR)),
    "1571": L(frm="1566", edits=solid("ottoman", CYPRUS, TUNIS)),
    "1669": L(frm="1571", edits=solid("ottoman", CRETE) + solid("none", YEMEN)),
    "1683": L(frm="1669", edits=solid("ottoman", PODOLIA)),
    # 1699 собираем заново: штриховка «Трансильвания — вассал» из цепочки 1526–1683 сюда переходить не должна
    "1699": L(1500, K1500, solid("none", MAMLUK_W) + solid("ottoman", OTT_1500) + VASSALS_1500 + hatch("ottoman", CRIMEA) +
              solid("ottoman", E_ANAT_1517, MAMLUK, BELGRADE_STRIP, RHODES) + solid("habsburg", HUNG_1500) +
              VASSALS_1500 + solid("habsburg", *HABSBURG_1526) +
              solid("none", DESERT) + solid("ottoman", BANAT, JAZIRA, IRAQ, E_ANAT_1555, ALGIERS, TRIPOLI, TUNIS, CYPRUS, CRETE) +
              solid("habsburg", ("minus", HUNGARY_OTT, BANAT), TRANSYLVANIA) + solid("venice", MOREA)),
    "1774": L(1783, K1783, EMPIRE_1700 + solid("habsburg", BANAT, CROATIA, HUNGARY_OTT, TRANSYLVANIA) +
              VASSALS_1500 + solid("crimea", CRIMEA)),
    "1783": L(frm="1774", edits=solid("none", CRIMEA)),
    "1805": L(frm="1783", keys=[(names("Venetia"), "habsburg"), (names("Poland"), N)], edits=solid("egypt", EGYPT) + hatch("ottoman", EGYPT)),
    "1817": L(1783, [(names("Venetia"), "habsburg"), (names("Poland"), N)] + K1783, EMPIRE_1700 + solid("habsburg", BANAT, CROATIA, HUNGARY_OTT, TRANSYLVANIA) + solid("none", CRIMEA, BESSARABIA) +
              solid("wallachia", WALLACHIA) + hatch("ottoman", WALLACHIA) + solid("moldavia", MOLD_W) + hatch("ottoman", MOLD_W) +
              solid("egypt", EGYPT) + hatch("ottoman", EGYPT) + solid("serbia", SERBIA_1817) + hatch("ottoman", SERBIA_1817)),
    "1830": L(frm="1817", edits=solid("greece", GREECE_1832, CYCLADES) + solid("france", ALGIERS)),
    "1866": L(frm="1830", keys=[(names("Venetia"), N)]),  # Венеция — уже Италия
    # в карте 1880 года Греция и Болгария слишком велики (Македония, Албания, Эпир — ещё османские)
    "1878": L(1880, K1880, solid("ottoman", ("year", 1880, names("Greece"), [])) +
              solid("ottoman", ("minus", ("year", 1880, names("Bulgaria"), []), BULG_BOX)) +
              solid("greece", GREECE_1832, CYCLADES) + solid("ottoman", THRACE_1880) + hatch("ottoman", ("minus", ("and", ("year", 1880, names("Bulgaria"), []), BULG_BOX), THRACE_1880)) +
              solid("britain", CYPRUS) + solid("none", KARS) + hatch("ottoman", ("year", 1880, names("Egypt"), []))),
    "1881": L(frm="1878", edits=solid("france", TUNIS, TUNIS_FR) + solid("greece", THESSALY)),
    "1882": L(frm="1881", edits=hatch("britain", ("year", 1880, names("Egypt"), []))),
    # 1911 собираем заново: Болгария с 1908 года независима — без штриховки
    "1911": L(1880, K1880, solid("ottoman", ("year", 1880, names("Greece"), [])) +
              solid("ottoman", ("minus", ("year", 1880, names("Bulgaria"), []), BULG_BOX)) +
              solid("greece", GREECE_1832, CYCLADES, THESSALY) + solid("ottoman", THRACE_1880) +
              solid("britain", CYPRUS) + solid("none", KARS) + solid("italy", LIBYA_IT) + solid("france", TUNIS, TUNIS_FR) +
              hatch("britain", ("year", 1880, names("Egypt"), []))),
    "1914": L(1914, K1914, solid("greece", CRETE, AEGEAN_GR) + solid("none", DODEC) + solid("ottoman", THRACE_1913) + solid("britain", CYPRUS) + hatch("britain", ("year", 1914, names("Egypt"), []))),
    "1916": L(frm="1914", edits=hatch("arab", HEJAZ)),
    "1918": L(frm="1916", edits=solid("arab", HEJAZ) + hatch("britain", IRAQ, PALESTINE)),
    "1920": L(1920, K1920, solid("ottoman", ANAT_ALL, BYZ_CITY) + solid("greece", SMYRNA_ZONE, E_THRACE, AEGEAN_GR, CYCLADES) + solid("none", DODEC) +
              solid("armenia", WILSON_ARMENIA) + solid("britain", CYPRUS) + hatch("britain", STRAITS_ZONE)),
    # осень 1920: Карс и восток уже у Анкары; лето 1921: греческая армия у Сакарьи
    "1921": L(frm="1920", edits=solid("ottoman", WILSON_ARMENIA) + hatch("greece", GREEK_1921) + solid("greece", AEGEAN_GR)),
    "1922": L(1930, K1930, solid("ottoman", TURKEY) + solid("france", HATAY) + solid("britain", CYPRUS)),
    "1923": L(frm="1922"),
    "1994": L(1994, K1994, hatch("ottoman", OTT_1500, E_ANAT_1517, MAMLUK, BELGRADE_STRIP, RHODES, HUNGARY_OTT, BANAT, JAZIRA, IRAQ, E_ANAT_1555, ALGIERS, TRIPOLI, TUNIS, CYPRUS, CRETE, YEMEN,
                                PODOLIA, WALLACHIA, MOLDAVIA, TRANSYLVANIA, CRIMEA)),
}

