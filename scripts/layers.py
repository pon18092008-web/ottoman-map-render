"""Границы эпохи Наполеона: слои карты по годам. Имя слоя начинается с года.
Основа — исторические карты 1783, 1800 и 1815 годов, остальное — правки поверх них."""
import re


def names(*ns):
    return r"^(?:%s)(?: <|$)" % "|".join(re.escape(n) for n in ns)


N = None


def Y(year, *ns):
    return ("year", year, names(*ns), [])


def OR(*a):
    r = a[0]
    for b in a[1:]:
        r = ("or", r, b)
    return r


def AND(a, b):
    return ("and", a, b)


def MINUS(a, b):
    return ("minus", a, b)


def solid(k, *areas):
    return [(k, a, "solid") for a in areas]


def hatch(k, *areas):
    return [(k, a, "hatch") for a in areas]


def L(base=None, keys=(), edits=(), frm=None):
    d = {"edits": list(edits), "keys": list(keys)}
    if frm:
        d["from"] = frm
    else:
        d["base"] = base
    return d


# ---------- области ----------
CORSICA = [(8.3, 41.2), (9.8, 41.35), (9.8, 43.2), (8.3, 43.2)]
ELBA = [(9.95, 42.6), (10.6, 42.6), (10.6, 42.95), (9.95, 42.95)]
SARD_ISL = [(7.8, 38.6), (10.2, 38.6), (10.2, 41.3), (7.8, 41.3)]
GENOA = [(7.45, 43.6), (7.65, 43.95), (8.05, 44.2), (8.35, 44.5), (8.75, 44.68), (9.2, 44.62), (9.55, 44.45), (9.85, 44.25), (10.02, 44.02), (9.7, 43.8), (8.5, 43.7)]
SICILY = [(11.8, 36.4), (15.62, 36.4), (15.64, 38.25), (15.2, 38.9), (11.8, 38.9)]
ITALY_BOX = [(6.0, 46.8), (14.0, 47.0), (19.0, 41.0), (17.0, 37.0), (8.0, 41.0)]
# левый берег Рейна + Австрийские Нидерланды
LEFT_BANK = [(2.55, 51.08), (3.37, 51.37), (4.25, 51.38), (5.1, 51.45), (5.85, 51.15), (6.1, 51.8), (6.7, 51.5),
             (6.95, 50.95), (7.6, 50.35), (7.9, 49.97), (8.27, 50.0), (8.45, 49.3), (8.2, 48.97), (7.0, 49.15),
             (6.4, 49.45), (5.8, 49.5), (4.8, 49.8), (4.2, 49.95), (3.6, 50.35), (2.9, 50.7)]
BELG = OR(Y(1800, "Austrian Netherlands", "Luxembourg"), Y(1783, "Austrian Netherlands", "Luxembourg"))
SAVOY_NICE = OR([(5.3, 44.6), (5.3, 46.1), (5.85, 46.1), (5.95, 46.15), (6.3, 46.4), (6.85, 46.4), (7.05, 45.92), (6.85, 45.75), (7.0, 45.45), (6.9, 45.15), (6.6, 45.1), (6.3, 44.95)],
                [(6.65, 44.1), (6.95, 44.3), (7.4, 44.13), (7.7, 44.05), (7.6, 43.75), (7.2, 43.6), (6.9, 43.8)])
VEN_W = AND(Y(1800, "Venetia"), [(9.0, 47.0), (11.05, 46.6), (10.95, 45.75), (11.1, 45.35), (11.6, 45.1), (12.6, 44.9), (12.4, 44.6), (9.0, 44.6)])  # западнее Адидже
ROMAGNA = AND(Y(1800, "Papal States"), [(10.8, 45.2), (12.8, 45.2), (12.85, 43.95), (12.2, 43.9), (11.6, 44.0), (11.0, 44.05)])
MARCHE = AND(Y(1800, "Papal States"), [(12.2, 43.9), (12.85, 44.2), (14.2, 43.2), (13.9, 42.7), (13.2, 42.9), (12.9, 43.3), (12.4, 43.6)])
CISALPINE = OR(Y(1800, "Lombardy", "Modena", "Massa", "Lucca", "Fivizzano", "Pontremoli"), ROMAGNA, VEN_W)
KVARNER = [(14.2, 45.2), (14.3, 44.45), (14.8, 44.45), (14.78, 44.9), (14.6, 45.2)]  # острова Црес и Крк
ISTRIA = OR([(13.45, 45.6), (13.4, 44.7), (14.0, 44.7), (14.2, 45.1), (14.05, 45.45), (13.8, 45.55)], KVARNER)
DALMATIA = [(14.3, 44.6), (14.9, 45.0), (15.3, 44.4), (16.2, 44.2), (16.5, 43.9), (17.2, 43.4), (17.7, 43.0), (18.3, 42.7), (18.7, 42.5), (18.6, 42.3), (16.0, 42.4), (14.3, 43.8)]
TYROL = [(9.55, 47.6), (10.4, 47.6), (11.0, 47.4), (12.2, 47.7), (12.75, 47.4), (12.4, 46.7), (11.8, 46.5), (11.9, 46.1), (11.4, 45.8), (10.8, 45.8), (10.5, 46.5), (10.4, 46.9), (9.6, 47.0)]
SALZBURG = [(12.75, 47.4), (12.3, 47.7), (12.9, 47.8), (12.8, 48.2), (13.4, 48.55), (13.75, 48.5), (13.7, 48.0), (13.6, 47.4), (13.6, 47.05), (12.4, 46.95)]
ILLYRIA = [(12.7, 46.7), (13.3, 46.85), (14.1, 46.65), (14.6, 46.4), (15.3, 46.1), (15.7, 45.85), (16.0, 45.75), (16.5, 45.45), (16.95, 45.2), (16.3, 45.0), (15.75, 45.1), (15.75, 44.75),
           (16.2, 44.2), (16.5, 43.9), (17.2, 43.4), (17.7, 43.0), (18.3, 42.7), (18.7, 42.5), (18.6, 42.2), (16.0, 42.4), (14.0, 43.8), (13.3, 44.7), (13.4, 45.6), (13.55, 45.95)]
IONIAN = [(19.3, 39.95), (20.3, 39.55), (20.95, 38.6), (21.05, 37.6), (20.3, 37.6), (19.3, 39.2)]
N_E_PRUSSIA = [(22.7, 55.05), (23.88, 54.9), (24.05, 54.4), (23.85, 53.68), (24.2, 53.4), (24.0, 52.9), (23.3, 52.3), (22.3, 52.55), (21.5, 53.3), (22.6, 54.3)]

WEST_OF_ELBE = [(5.5, 54.0), (9.0, 54.0), (10.7, 53.3), (11.5, 53.05), (12.0, 52.8), (12.05, 52.3), (12.3, 51.9), (12.6, 51.7), (12.3, 51.0), (10.0, 50.0), (5.5, 50.0)]
WARSAW_BOX = [(15.8, 52.3), (16.0, 52.9), (16.9, 53.2), (17.6, 53.5), (18.3, 53.6), (18.9, 53.55), (19.6, 53.3), (20.3, 53.2), (21.4, 53.5), (22.3, 53.8), (22.75, 54.35), (22.75, 55.2), (24.6, 55.2),
              (24.6, 52.0), (24.6, 50.0), (19.1, 49.9), (19.1, 50.35), (18.6, 50.7), (18.3, 51.1), (17.6, 51.6), (16.3, 51.8)]
BIALYSTOK = [(22.45, 53.5), (22.75, 53.75), (23.6, 53.85), (24.3, 53.9), (24.3, 52.3), (23.2, 52.35), (22.5, 52.75)]
W_GALICIA = [(19.15, 50.05), (19.6, 50.5), (19.9, 51.0), (20.0, 51.35), (20.6, 51.6), (21.2, 51.87), (21.2, 52.15), (21.5, 52.45), (22.3, 52.55), (23.2, 52.3), (23.65, 52.05), (23.6, 51.6),
             (24.1, 50.9), (23.95, 50.5), (23.3, 50.4), (22.6, 50.45), (21.75, 50.65), (21.0, 50.3), (20.4, 50.15), (19.95, 50.0)]
PRUSSIA_1800 = MINUS(OR(Y(1800, "Prussia"), N_E_PRUSSIA), W_GALICIA)
WARSAW_1807 = AND(PRUSSIA_1800, WARSAW_BOX)
TARNOPOL = [(25.2, 49.95), (26.4, 50.0), (26.4, 48.4), (25.6, 48.6), (25.1, 49.2)]
BESSARABIA = [(26.55, 48.2), (26.2, 48.5), (26.6, 48.8), (27.6, 48.75), (28.5, 48.5), (29.3, 47.6), (30.3, 46.4), (30.1, 45.4), (28.2, 45.3), (28.2, 46.2), (27.6, 47.3)]
FINLAND = [(19.0, 59.4), (19.0, 60.6), (21.0, 63.0), (24.1, 65.8), (23.9, 66.6), (23.6, 67.9), (20.6, 69.1), (28.5, 70.0), (32.0, 62.8), (27.9, 60.3), (25.0, 59.6)]
N_COAST = [(6.6, 53.8), (8.5, 54.1), (9.5, 53.8), (10.0, 53.62), (10.75, 54.15), (11.05, 53.95), (10.7, 53.3), (9.6, 53.0), (9.0, 52.6), (8.3, 52.3), (7.6, 52.1), (6.8, 51.8), (6.0, 52.0), (6.9, 52.6)]
VALAIS = [(6.8, 46.35), (7.1, 46.35), (7.5, 46.4), (8.4, 46.55), (8.3, 46.3), (7.95, 45.98), (7.1, 45.88), (6.85, 46.05)]
IBERIA = [(-10.0, 35.0), (3.6, 35.0), (4.6, 40.4), (3.4, 42.6), (0.6, 42.95), (-1.9, 43.5), (-10.0, 44.5)]
SPAIN_E = AND(Y(1800, "Spain"), IBERIA)
GALICIA_ES = [(-9.6, 41.6), (-6.7, 41.7), (-6.6, 42.6), (-6.4, 43.2), (-6.0, 43.9), (-9.6, 44.2)]
CADIZ = [(-6.9, 36.75), (-6.2, 36.7), (-5.9, 36.4), (-5.3, 36.0), (-6.4, 35.8), (-6.9, 36.3)]
NORTH_OF_EBRO = [(-2.4, 43.6), (-2.9, 42.6), (-2.0, 42.1), (-0.9, 41.7), (0.0, 41.6), (2.1, 41.3), (3.6, 41.8), (3.4, 42.8), (0.0, 43.0)]
SP_CENTRE = [(-6.3, 43.6), (-6.4, 42.5), (-6.2, 41.6), (-6.3, 40.8), (-5.6, 40.0), (-5.0, 39.7), (-3.4, 39.6), (-2.4, 40.4), (-1.6, 41.0), (0.0, 41.4), (2.2, 41.3), (3.6, 41.8), (3.4, 42.8), (0.0, 43.0), (-1.8, 43.6)]
RUS_CORRIDOR = [(23.8, 55.0), (24.6, 55.6), (26.5, 55.6), (28.8, 55.75), (30.3, 55.6), (32.0, 55.4), (34.5, 55.9), (36.6, 56.0), (37.9, 55.95), (37.8, 55.45), (36.0, 55.1), (34.3, 55.0), (32.2, 54.5),
                (30.5, 54.0), (28.5, 53.8), (26.0, 53.8), (24.6, 53.6), (23.9, 53.9)]
EGYPT_N = [(29.0, 31.6), (32.6, 31.6), (32.7, 29.9), (32.2, 29.0), (31.6, 28.0), (32.2, 27.0), (33.2, 26.0), (33.2, 24.1), (32.5, 24.0), (32.0, 25.4), (31.0, 26.8), (30.3, 28.5), (30.0, 30.0), (29.2, 30.8)]
MALTA = [(14.1, 35.7), (14.7, 35.7), (14.7, 36.15), (14.1, 36.15)]
LOUISIANA = [(-89.6, 29.0), (-89.4, 30.2), (-91.2, 30.5), (-91.6, 31.0), (-91.1, 32.5), (-90.2, 34.9), (-89.2, 36.9), (-90.2, 38.7), (-91.4, 40.4), (-91.0, 41.5), (-91.2, 43.5), (-93.0, 45.0), (-94.2, 46.3),
             (-95.2, 47.4), (-95.2, 49.0), (-113.5, 49.0), (-112.5, 46.5), (-112.0, 44.5), (-109.5, 43.0), (-107.5, 41.0), (-106.4, 39.3), (-104.0, 38.2), (-100.0, 38.0), (-100.0, 34.5), (-97.0, 33.8), (-94.0, 33.5), (-94.0, 31.0), (-93.8, 29.5)]
HISPANIOLA = [(-74.6, 17.4), (-68.2, 17.4), (-68.2, 20.1), (-74.6, 20.2)]
HAITI = [(-74.6, 18.0), (-71.75, 17.9), (-71.7, 19.8), (-74.6, 20.2)]

RHINE_1806 = Y(1800, "Bavaria", "Württemberg", "Baden", "Swabia", "Hohenzollern")
MID_GER = Y(1800, "Saxony", "Thuringia", "Anhalt", "Mecklenburg-Schwerin", "Brunswick", "Lippe-Detmold", "Schaumburg-Lippe", "Waldeck", "Oldenburg")
HANOVER = Y(1800, "Hanover", "Mecklenburg-Strelitz")  # на карте-основе Ганновер подписан как владение <UK> под чужим именем
# восточный край Западной Галиции: за Бугом — Российская империя
HORN = AND(Y(1800, "Austrian Empire"), [(23.5, 51.8), (23.65, 51.55), (24.1, 50.9), (23.97, 50.5), (24.5, 50.4), (25.3, 50.6), (25.3, 51.9)])
CANADA = Y(1800, "Quebec", "Acadian Peninsula (UK)", "Rupert's Land")
USA_SW = [(-91.5, 31.0), (-84.0, 31.0), (-84.0, 40.0), (-89.0, 40.0), (-90.2, 34.9), (-91.1, 32.5)]  # север Западной Флориды уступлен США в 1795
# Речь Посполитая до первого раздела 1772 года
OLD_GALICIA = AND(Y(1783, "Austrian Empire"), [(18.95, 51.5), (18.95, 49.6), (19.2, 49.45), (19.8, 49.2), (20.3, 49.35), (21.0, 49.4), (22.0, 49.3), (22.6, 49.05), (23.3, 48.75), (24.0, 48.55), (24.6, 48.1), (24.9, 47.8), (25.2, 47.95), (25.9, 48.4), (26.6, 48.6), (27.0, 51.5)])
BUKOVINA = AND(Y(1783, "Austrian Empire"), [(24.9, 47.8), (25.2, 47.95), (25.9, 48.4), (26.6, 48.6), (26.8, 47.9), (26.0, 47.4), (25.3, 47.4)])
W_PRUSSIA = AND(Y(1783, "Prussia"), [(16.3, 52.9), (16.6, 53.25), (17.2, 53.5), (17.3, 54.0), (17.8, 54.3), (18.0, 54.95), (19.2, 54.6), (19.55, 54.3), (20.3, 54.35), (20.9, 54.15), (20.9, 53.75), (20.1, 53.65), (19.7, 53.75), (19.6, 53.4), (20.0, 53.2), (18.9, 52.7), (17.5, 52.6)])
E_POLAND = AND(Y(1783, "Russian Empire"), [(27.0, 56.0), (28.2, 56.4), (30.2, 55.8), (31.0, 55.0), (31.2, 54.2), (32.3, 53.4), (31.7, 52.1), (30.6, 51.4), (27.0, 53.0)])
PRE_1772 = solid("poland", OLD_GALICIA, W_PRUSSIA, E_POLAND) + solid("ottoman", BUKOVINA)
ISLES = solid("denmark", [(8.1, 54.3), (8.8, 54.3), (8.7, 55.7), (8.1, 55.7)], [(10.95, 54.35), (11.35, 54.35), (11.35, 54.6), (10.95, 54.6)]) + solid("russia", [(21.6, 57.85), (23.45, 57.85), (23.45, 59.2), (21.6, 59.2)]) + \
    solid("france", [(-1.6, 45.7), (-1.1, 45.7), (-1.1, 46.3), (-1.6, 46.3)], [(-3.4, 47.2), (-3.0, 47.2), (-3.0, 47.5), (-3.4, 47.5)]) + solid("britain", [(-4.8, 53.0), (-4.0, 53.0), (-4.0, 53.5), (-4.8, 53.5)]) + \
    solid("ottoman", [(23.3, 36.2), (28.4, 35.8), (27.5, 36.9), (26.6, 38.3), (26.6, 39.4), (26.2, 40.7), (24.0, 40.7), (23.3, 39.4)]) + solid("denmark", [(9.6, 56.2), (10.6, 56.2), (12.75, 56.2), (12.75, 55.45), (12.6, 54.5), (10.0, 54.6), (9.75, 55.1), (9.75, 55.5)], [(14.6, 54.9), (15.3, 54.9), (15.3, 55.4), (14.6, 55.4)]) + \
    solid("spain", [(1.0, 38.5), (4.5, 39.6), (4.5, 40.3), (2.0, 40.1)]) + solid("ottoman", [(23.2, 34.7), (26.6, 34.7), (26.6, 35.8), (23.2, 35.8)], [(24.0, 36.2), (28.4, 35.8), (27.5, 36.9), (26.3, 38.3), (26.6, 39.4), (25.0, 40.5), (24.0, 39.0)]) + \
    solid("britain", [(-4.9, 54.0), (-4.2, 54.0), (-4.2, 54.5), (-4.9, 54.5)], [(-1.7, 50.5), (-1.0, 50.5), (-1.0, 50.8), (-1.7, 50.8)], [(-8.0, 56.6), (-6.6, 56.6), (-5.9, 57.9), (-6.1, 58.6), (-8.0, 58.0)]) + solid("sardinia", SARD_ISL)
HANSE = Y(1800, "Hamburg", "Bremen", "Lübeck", "Cuxhaven")
HOLLAND = Y(1800, "Batavian Republic")

# ---------- правила цвета ----------
PATCH = {"Bavaria": 0, "Saxony": 1, "Hanover": 2, "Württemberg": 3, "Baden": 4, "Thuringia": 5, "Mecklenburg-Schwerin": 3,
         "Mecklenburg-Strelitz": 2, "Oldenburg": 1, "Brunswick": 4, "Anhalt": 2, "Electoral Hesse": 1, "Grand Duchy of Hesse": 2,
         "Nassau": 0, "Lippe-Detmold": 3, "Schaumburg-Lippe": 0, "Waldeck": 4, "Hamburg": 1,
         "Bremen": 3, "Lübeck": 4, "Cuxhaven": 2, "Hohenzollern": 5, "Palatinate": 0, "Swabia": 5, "Wetzlar": 3, "Luxembourg": 4, "Republic of Kraków": 2,
         "Tuscany": 5, "Parma": 3, "Modena": 1, "Lucca": 0, "Massa": 2, "Fivizzano": 5, "Pontremoli": 5}
KEYS = [(r"^Venetia <Austrian", "habsburg")] + [(names(n), "m%d" % c) for n, c in PATCH.items()] + [
    (r"^Kingdom of Sardinia", "sardinia"), (r"^Kingdom of the Two Sicilies", "naples"), (names("Papal States"), "papal"), (names("Venetia", "Venice"), "venice"),
    (r"^France|<France>", "france"), (r"^(United Kingdom|Kingdom of Ireland)|<UK>|<United Kingdom", "britain"),
    (r"^(Austrian Empire|Lombardy|Milano)|<Austria>|<Habsburg Austria>|<Austrian Empire>", "habsburg"), (names("Prussia"), "prussia"), (names("Poland"), "poland"),
    (r"^Russian Empire|<Russia", "russia"), (r"^(Denmark|Finnmark|Holstein|Schleswig)|<Denmark", "denmark"), (r"^Sweden", "sweden"), (r"^(Netherlands|Batavian Republic)", "netherlands"),
    (names("Swiss Confederation", "Switzerland", "Helvetic Republic", "Geneva", "Republic of the Seven Zenden"), "swiss"),
    (r"^(Ottoman Empire|Egypt|Tripolitania|Cyrenaica|Tunis|Algiers)|<Ottoman", "ottoman"), (r"^Spain|<Spain>|<Spanish", "spain"), (r"^Portugal|<Portugal>", "portugal"),
    (r"^United States", "usa"), (r".", N)]

SILESIA = AND(Y(1800, "Prussia"), [(14.6, 51.5), (15.3, 51.95), (16.3, 51.95), (17.6, 51.6), (18.2, 51.2), (18.9, 50.6), (19.0, 49.8), (16.0, 49.8), (14.6, 50.8)])
PIEDMONT = MINUS(MINUS(Y(1800, "Kingdom of Sardinia"), SARD_ISL), OR(GENOA, SAVOY_NICE))
ALLY_1797 = solid("ally", CISALPINE, GENOA, HOLLAND)
SPLIT = solid("sardinia", PIEDMONT) + ISLES + solid("prussia", PRUSSIA_1800) + solid("habsburg", W_GALICIA) + solid("russia", HORN) + solid("britain", CANADA) + solid("usa", USA_SW) + solid("m5", ELBA)
ITALY_1806 = solid("ally", CISALPINE, Y(1800, "Venetia"), ISTRIA, DALMATIA, MARCHE)

# имена с «_» на конце — заготовки: на экран не выводятся и не считаются
OLD = solid("venice", ISTRIA, DALMATIA) + solid("prussia", SILESIA) + solid("m5", ELBA) + ISLES
LAYERS_SPEC = {
    # до революции: Корсика генуэзская → французская
    "1767": L(1783, KEYS, OLD + PRE_1772 + solid("genoa", GENOA, CORSICA)),
    "1769": L(1783, KEYS, OLD + PRE_1772 + solid("genoa", GENOA) + solid("france", CORSICA)),
    "1783": L(1783, KEYS, OLD + solid("genoa", GENOA) + solid("france", CORSICA)),
    "1792": L(frm="1783", edits=solid("france", SAVOY_NICE)),
    # 1795–96: Бельгия и левый берег Рейна французские, Голландия — республика-спутник
    "1795": L(1800, KEYS, SPLIT + solid("genoa", GENOA) + solid("venice", ISTRIA, DALMATIA) + solid("france", BELG, LEFT_BANK, SAVOY_NICE, CORSICA) + solid("ally", HOLLAND)),
    "1796b": L(frm="1795", edits=hatch("france", AND(Y(1800, "Lombardy"), [(8.0, 46.8), (10.7, 46.8), (10.5, 45.0), (8.0, 45.0)]))),
    "1797": L(frm="1795", edits=solid("habsburg", Y(1800, "Venetia"), ISTRIA, DALMATIA) + ALLY_1797),
    "1798": L(frm="1797", edits=solid("ally", Y(1800, "Papal States"), Y(1800, "Helvetic Republic")) + solid("france", IONIAN, MALTA)),
    "1798e": L(frm="1798", edits=hatch("france", EGYPT_N)),
    "1799": L(frm="1797", edits=solid("ally", Y(1800, "Helvetic Republic")) + hatch("france", EGYPT_N) + hatch("habsburg", CISALPINE, PIEDMONT)),
    "1802": L(frm="1797", edits=solid("france", PIEDMONT, ELBA) + solid("ally", GENOA, Y(1800, "Helvetic Republic", "Tuscany", "Parma"))),
    "1803": L(frm="1802", edits=hatch("france", HANOVER)),
    "1803a": L(frm="1803", edits=solid("france", LOUISIANA, HISPANIOLA)),
    "1803b": L(frm="1803", edits=solid("usa", LOUISIANA) + solid("france", HISPANIOLA) + solid("none", HAITI)),
    "1805": L(frm="1803", edits=solid("france", GENOA)),
    "1806n": L(frm="1802", edits=solid("france", GENOA) + solid("prussia", HANOVER) + solid("ally", MINUS(Y(1800, "Kingdom of the Two Sicilies"), SICILY)) + ITALY_1806),
    "1806": L(frm="1806n", edits=solid("ally", RHINE_1806, TYROL)),
    "1806p": L(frm="1806", edits=hatch("france", AND(OR(PRUSSIA_1800, HANOVER), [(5.0, 54.8), (19.2, 54.8), (19.2, 53.6), (21.3, 52.0), (18.0, 50.0), (5.0, 49.0)]), MID_GER)),
    "1807_": L(frm="1806", edits=solid("ally", AND(PRUSSIA_1800, WEST_OF_ELBE), MID_GER, WARSAW_1807) + solid("russia", AND(PRUSSIA_1800, BIALYSTOK)) + solid("m2", HANOVER) +
               solid("france", IONIAN)),
    "1807": L(frm="1807_", edits=hatch("france", HANOVER, HANSE)),
    "1807p": L(frm="1807", edits=solid("france", Y(1800, "Tuscany")) + hatch("france", AND(Y(1800, "Portugal"), IBERIA))),
    "1808": L(frm="1807p", edits=solid("france", Y(1800, "Parma")) + hatch("ally", SPAIN_E)),
    "1808_": L(frm="1807_", edits=solid("france", Y(1800, "Tuscany", "Parma"))),
    "1808b": L(frm="1808_", edits=hatch("france", HANOVER, HANSE) + hatch("ally", AND(SPAIN_E, NORTH_OF_EBRO))),
    "1809": L(frm="1808_", edits=hatch("france", HANOVER, HANSE) + hatch("ally", AND(SPAIN_E, SP_CENTRE)) + solid("russia", FINLAND)),
    "1809_": L(frm="1808_", edits=solid("russia", FINLAND) + solid("france", AND(OR(Y(1800, "Austrian Empire"), OR(ISTRIA, DALMATIA)), ILLYRIA), MINUS(Y(1800, "Papal States"), OR(ROMAGNA, MARCHE))) +
                solid("ally", AND(Y(1800, "Austrian Empire"), SALZBURG), W_GALICIA) + solid("russia", TARNOPOL)),
    "1809b": L(frm="1809_", edits=hatch("france", HANOVER, HANSE) + hatch("ally", AND(SPAIN_E, SP_CENTRE))),
    # вершина: Голландия, северное побережье и Рим — часть Франции; Испания без Галисии и Кадиса
    "1811_": L(frm="1809_", edits=solid("ally", HANOVER) + solid("france", HOLLAND, HANSE, Y(1800, "Oldenburg"), AND(OR(HANOVER, OR(PRUSSIA_1800, Y(1800, "Swabia"))), N_COAST), VALAIS)),
    "1811": L(frm="1811_", edits=hatch("ally", MINUS(SPAIN_E, OR(GALICIA_ES, CADIZ)))),
    "1812": L(frm="1811", edits=solid("russia", AND(Y(1800, "Ottoman Empire"), BESSARABIA))),
    "1812m": L(frm="1812", edits=hatch("france", RUS_CORRIDOR)),
    "1813": L(frm="1811_", edits=solid("russia", AND(Y(1800, "Ottoman Empire"), BESSARABIA)) + hatch("russia", WARSAW_1807, W_GALICIA) + hatch("ally", AND(SPAIN_E, NORTH_OF_EBRO))),
}
# после Лейпцига и дальше — на основе карты 1815 года
NL_1815 = OR(HOLLAND, BELG)
LAYERS_SPEC.update({
    "1815": L(1815, KEYS, ISLES + solid("netherlands", NL_1815) + solid("sardinia", GENOA) + solid("france", CORSICA) + solid("m5", ELBA) + solid("habsburg", KVARNER) + solid("prussia", [(13.0, 54.2), (13.9, 54.2), (13.9, 54.75), (13.0, 54.75)])),
    "1815e": L(frm="1815", edits=solid("france", SAVOY_NICE, ELBA)),
    "1814": L(frm="1815", edits=solid("netherlands", HOLLAND) + solid("france", LEFT_BANK, BELG, SAVOY_NICE, PIEDMONT, GENOA, Y(1800, "Tuscany", "Parma"),
                                                                      MINUS(Y(1800, "Papal States"), OR(ROMAGNA, MARCHE))) +
              solid("ally", CISALPINE, Y(1800, "Venetia"), MARCHE, MINUS(Y(1800, "Kingdom of the Two Sicilies"), SICILY))),
})
