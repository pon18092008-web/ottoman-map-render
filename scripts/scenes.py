"""Сцены «Монголы: от степи до моря»: S("начало фразы", поля…) — по одной на каждую фразу script/text.txt, в том же порядке."""
import math
import pathlib

from layers import LAYERS_SPEC  # noqa: F401

ROOT = pathlib.Path(__file__).resolve().parent.parent
CITY = {
    "Onon": (110.6, 48.6), "Karakorum": (102.83, 47.2), "Ulaanbaatar": (106.9, 47.9), "Zhongdu": (116.4, 39.9), "Dadu": (116.4, 39.9),
    "Beijing": (116.4, 39.9), "Kaifeng": (114.31, 34.8), "Lin'an": (120.15, 30.25), "Hangzhou": (120.15, 30.25), "Xiangyang": (112.14, 32.04),
    "Yamen": (113.08, 22.2), "Zhongxing": (106.27, 38.47), "Yehuling": (114.6, 40.9), "Balasagun": (75.2, 42.75), "Kashgar": (75.99, 39.47),
    "Otrar": (68.3, 42.85), "Bukhara": (64.42, 39.77), "Samarkand": (66.97, 39.65), "Gurganj": (59.15, 42.33), "Merv": (61.84, 37.66),
    "Nishapur": (58.8, 36.21), "Herat": (62.2, 34.35), "Parwan": (69.17, 35.01), "Indus": (71.9, 33.4), "Tbilisi": (44.8, 41.7),
    "Kalka": (37.6, 47.35), "Bolghar": (49.05, 54.98), "Kyiv": (30.52, 50.45), "Legnica": (16.16, 51.21), "Mohi": (20.9, 47.95),
    "Pest": (19.05, 47.5), "Sarai": (47.06, 46.9), "Alamut": (50.59, 36.44), "Baghdad": (44.37, 33.31), "Aleppo": (37.16, 36.2),
    "Damascus": (36.29, 33.51), "Ain Jalut": (35.38, 32.55), "Cairo": (31.24, 30.04), "Tabriz": (46.29, 38.08), "Caffa": (35.38, 45.03),
    "Genoa": (8.93, 44.41), "Venice": (12.33, 45.44), "Messina": (15.55, 38.19), "Constantinople": (28.97, 41.01), "Bach Dang": (106.75, 20.9),
    "Delhi": (77.21, 28.61), "Agra": (78.0, 27.18), "Vienna": (16.37, 48.21), "Rome": (12.5, 41.9), "Paris": (2.35, 48.86),
    "Hakata": (130.4, 33.6), "Diaoyu": (106.3, 30.0), "Baljuna": (113.6, 47.9), "Bergen": (5.32, 60.39), "London": (-0.12, 51.5),
    "Kabul": (69.2, 34.53), "Trau": (16.25, 43.52), "Rey": (51.43, 35.6),
    "_mongol": (111.5, 48.6), "_tatar": (117.5, 47.6), "_kerait": (104.5, 46.9), "_merkit": (106.4, 51.0), "_naiman": (93.0, 47.6),
    "_konkirat": (118.6, 48.4), "_jin": (115.5, 40.0), "_gobi": (108.5, 44.0), "_gobiS": (113.5, 41.6), "_west": (86.0, 46.0), "_kyzyl": (65.6, 41.6),
    "_caspE": (55.5, 38.0), "_abaskun": (53.6, 37.2), "_abas0": (54.8, 37.0), "_hamadan": (48.5, 34.8), "_derbent": (48.3, 42.06), "_kuban": (43.0, 45.2), "_dnieper": (33.5, 47.6),
    "_volga": (47.0, 50.2), "_urals": (57.0, 51.5), "_aral": (62.0, 47.6), "_changS": (117.0, 36.8), "_khing": (69.0, 35.6),
    "_hexi": (101.0, 41.4), "_burkhan": (108.7, 48.75), "_korea": (128.6, 35.4), "_yangtze": (121.8, 30.6), "_iki": (129.5, 33.95), "_kyushuW": (129.2, 33.3),
    "_java": (112.0, -6.9), "_quanzhou": (118.7, 24.8), "_viet": (107.6, 22.6), "_dongguan": (110.3, 34.6), "_galich": (24.7, 49.1), "_ukrW": (27.5, 49.8),
    "_iran": (55.0, 35.5), "_transox": (64.0, 39.5), "_sichuan": (105.5, 32.0), "_syria": (38.6, 35.6), "_amu": (62.0, 38.6),
    "_med": (16.0, 35.8), "_azov": (35.6, 44.5), "_aegean": (25.2, 38.6), "_biscay": (-6.0, 46.5), "_northsea": (3.0, 55.0), "_sicilyS": (15.8, 37.2), "_sard": (9.5, 41.5), "_gib": (-6.5, 36.0),
    "_steppeN": (105.0, 45.0), "_nanjing": (118.8, 32.06), "_caucasusN": (45.0, 43.3), "_caucS": (46.0, 40.3), "_balkh": (67.0, 36.7),
    "_hormuz": (56.4, 27.3), "_kashgar2": (77.0, 39.0), "_dunhuang": (94.7, 40.1), "_lanzhou": (103.8, 36.2), "_shangdu": (116.2, 42.3), "_acre": (35.07, 32.92),
    "_sindhu": (73.0, 33.0), "_tajik": (72.0, 39.4), "_semir": (78.5, 44.0), "_poland": (20.5, 50.4), "_moravia": (17.5, 49.4), "_trans": (24.5, 46.2), "_hungE": (21.8, 47.9),
}
TRACKS = {}
TRACK_SIDE = {}
G = 1160
COUNTRY_NAMES = [
    ("mongol", (111.5, 48.6), "MONGOLS", 1100, 1205), ("mongol", (102.83, 47.2), "MONGOL EMPIRE", 1206, 1299), ("mongol", (106.9, 47.9), "MONGOLIA", 1911, 1996),
    ("tatar", (117.5, 47.6), "TATARS", 1100, 1201), ("kerait", (104.5, 46.9), "KERAITS", 1100, 1202), ("naiman", (93.0, 47.6), "NAIMANS", 1100, 1203), ("merkit", (106.4, 51.0), "MERKITS", 1100, 1203),
    ("jin", (116.4, 39.9), "JIN EMPIRE", 1100, 1214), ("jin", (114.31, 34.8), "JIN", 1215, 1233), ("song", (113.0, 28.0), "SONG CHINA", 1100, 1275), ("xixia", (106.27, 38.47), "WESTERN XIA", 1100, 1226),
    ("dali", (100.2, 25.6), "DALI", 1100, 1252), ("uyghur", (89.5, 42.9), "UYGHURS", 1100, 1208), ("karakhitai", (75.2, 42.75), "QARA KHITAI", 1100, 1217),
    ("khwarazm", (66.97, 39.65), "KHWARAZM", 1100, 1220), ("abbasid", (44.37, 33.31), "CALIPHATE", 1100, 1257), ("mamluk", (31.24, 30.04), "MAMLUKS", 1250, 1500), ("ayyubid", (31.24, 30.04), "AYYUBIDS", 1100, 1249),
    ("hungary", (19.04, 47.5), "HUNGARY", 1000, 1500), ("poland", (19.94, 50.06), "POLAND", 1000, 1500), ("cuman", (38.0, 47.5), "CUMANS", 1100, 1239), ("bulgar", (49.1, 54.98), "VOLGA BULGARIA", 1100, 1239),
    ("georgia", (44.8, 41.7), "GEORGIA", 1100, 1242), ("golden", (47.06, 46.9), "GOLDEN HORDE", 1260, 1449), ("chagatai", (76.9, 43.3), "CHAGATAI KHANATE", 1260, 1500),
    ("ilkhan", (46.29, 38.08), "ILKHANATE", 1260, 1334), ("yuan", (116.4, 39.9), "GREAT KHAN'S LANDS", 1260, 1270), ("yuan", (116.4, 39.9), "YUAN CHINA", 1271, 1367),
    ("nyuan", (102.83, 47.2), "NORTHERN YUAN", 1368, 1499), ("japan", (135.76, 35.0), "JAPAN", 1000, 1499), ("daiviet", (105.85, 21.03), "DAI VIET", 1000, 1499), ("ming", (118.8, 32.06), "MING CHINA", 1368, 1499),
    ("goryeo", (127.0, 37.6), "GORYEO", 1000, 1392), ("timurid", (66.97, 39.65), "TIMURID EMPIRE", 1370, 1499), ("mughal", (77.21, 28.61), "MUGHAL EMPIRE", 1526, 1857),
    ("crimea", (34.0, 45.3), "CRIMEA", 1441, 1499), ("kazan", (49.1, 55.8), "KAZAN", 1438, 1499), ("astra", (47.5, 46.3), "ASTRAKHAN", 1440, 1499), ("nogai", (46.0, 51.0), "GREAT HORDE", 1440, 1499), ("kazakh", (68.0, 50.0), "UZBEK KHANATE", 1440, 1499),
    ("rum", (32.5, 38.6), "RUM", 1100, 1300),
]

# ---------- камеры ----------
WORLD = (76, 40, 14500)
EURA = (74, 42, 11500)
STEP = (106, 46.6, 3400)
ONON = (111, 48.4, 1350)
STEPE = (111, 47.2, 2100)
STEPW = (100, 47.2, 2900)
NCH = (112, 39.6, 3000)
CHN = (112, 33, 4600)
XIAC = (105, 39.4, 1900)
JINC = (115.2, 39.6, 1500)
KHWC = (62.5, 38.6, 3700)
OTR = (67.4, 41.6, 1300)
TRX = (65.5, 40.6, 1500)
KHO = (60.6, 36.2, 1500)
CAS = (50.5, 40.0, 2900)
CAUC = (44.5, 44.0, 2300)
KALK = (38.0, 47.2, 1500)
WESTC = (43, 49, 3900)
EUR = (22, 48.4, 2300)
HUN = (19.6, 47.2, 1100)
EURW = (14, 47.5, 4000)
MID = (47, 34.5, 3000)
IRQ = (44.6, 33.6, 1100)
SYR = (37.0, 33.0, 1700)
PAL = (35.0, 32.2, 900)
SCH = (112, 27.5, 3000)
JAP = (128.6, 33.8, 1500)
KYU = (129.9, 33.6, 620)
VIE = (107.2, 21.6, 1500)
SEA = (113, 12, 5200)
IND = (76, 28.5, 3300)


def _has(n):
    return any((ROOT / "assets/gen" / (n + e)).exists() for e in (".jpg", ".png"))


def full(*ns, x=0.5, y=0.5, z=0.12):
    """Первая картина, файл которой есть: музейная (f_…) или нарисованная для канала (i_…)."""
    for n in ns:
        if _has(n):
            return (n, x, y, z)
    return None


def P(key, name, years):
    return ("p_" + key, name, years)



def _smooth(pts, n=3, closed=True):
    for _ in range(n):
        out = [] if closed else [pts[0]]
        for i in range(len(pts) if closed else len(pts) - 1):
            (a, b), (c, d) = pts[i], pts[(i + 1) % len(pts)]
            out += [(a * 0.75 + c * 0.25, b * 0.75 + d * 0.25), (a * 0.25 + c * 0.75, b * 0.25 + d * 0.75)]
        pts = out if closed else out + [pts[-1]]
    return pts


def _ell(cx, cy, rx, ry, n=72):
    return [(cx + rx * math.cos(2 * math.pi * i / n) * (1 + 0.03 * math.sin(3 * 2 * math.pi * i / n)), cy + ry * math.sin(2 * math.pi * i / n) * (1 + 0.03 * math.cos(2 * 2 * math.pi * i / n))) for i in range(n + 1)]




def fc(k):
    return "p_" + k


CHI = P("chinggis", "Genghis Khan", "≈ 1162 – 1227")
TEM = P("temujin", "Temujin", "born ≈ 1162")
BOR = P("borte", "Börte", "≈ 1161 – 1230")
JAM = P("jamukha", "Jamukha", "† ≈ 1206")
TOG = P("toghrul", "Toghrul, khan of the Keraits", "† 1203")
JEB = P("jebe", "Jebe", "† ≈ 1223")
SUB = P("subutai", "Subutai", "≈ 1175 – 1248")
YEL = P("yelu", "Yelü Chucai", "1190 – 1244")
SHA = P("shah", "Shah Muhammad II", "† 1220")
JAL = P("jalal", "Jalal al-Din", "† 1231")
OGE = P("ogedei", "Ögedei Khan", "≈ 1186 – 1241")
BAT = P("batu", "Batu Khan", "≈ 1205 – 1255")
MON = P("mongke", "Möngke Khan", "1209 – 1259")
HUL = P("hulegu", "Hulagu Khan", "≈ 1217 – 1265")
KUB = P("kublai", "Kublai Khan", "1215 – 1294")
QUT = P("qutuz", "Sultan Qutuz", "† 1260")
MAR = P("marcopolo", "Marco Polo", "1254 – 1324")
ZHU = P("zhu", "Zhu Yuanzhang", "1328 – 1398")
TIM = P("timur", "Timur (Tamerlane)", "1336 – 1405")
BAB = P("babur", "Babur", "1483 – 1530")

M_, HU, CU, AB, MA, SO, AL = "mongol", "hungary", "cuman", "abbasid", "mamluk", "song", "bulgar"
SEAB = ("sea", [(0, 0), (1920, 0), (1920, 1080), (0, 1080)])
_camp = {"hc": (560, 540), "hk": (560, 540)}
BATTLES = {
    "kalka": {
        "title": "BATTLE OF THE KALKA, 1223",
        "bg": [("river", [(900, -40), (860, 260), (930, 540), (870, 820), (920, 1120)], 40), ("rise", _smooth([(420, 180), (720, 150), (760, 300), (560, 380), (400, 320)]))],
        "tags": [("KALKA", 985, 960)],
        "units": {"m1": (M_, "cav", 300, 90, ""), "m2": (M_, "cav", 300, 90, "MONGOLS · ≈ 20,000"), "m3": (M_, "cav", 300, 90, ""), "sub": (M_, "face:p_subutai", 110, 110, "SUBUTAI"), "jeb": (M_, "face:p_jebe", 110, 110, "JEBE"),
                  "c": (CU, "cav", 230, 110, "CUMANS"), "a1": (AL, "cav", 220, 90, "ALLIED PRINCES"), "a2": (AL, "inf", 220, 90, ""), "a3": (AL, "inf", 220, 90, "CAMP ON THE HILL")},
        "phases": [{"m1": (1450, 300), "m2": (1480, 540), "m3": (1450, 780), "sub": (1720, 430), "jeb": (1720, 660), "c": (1060, 480), "a1": (720, 560), "a2": (420, 760), "a3": (580, 270)},
                   {"m1": (1270, 300), "m2": (1240, 540), "m3": (1270, 780), "sub": (1520, 430), "jeb": (1520, 660), "c": (800, 640), "a1": (690, 520), "a2": (420, 760), "a3": (580, 270)},
                   {"m1": (820, 400), "m2": (760, 580), "m3": (640, 800), "sub": (1080, 480), "jeb": (1000, 760), "c": (240, 900), "a1": (460, 560), "a2": (300, 730), "a3": (580, 270)}],
        "arrows": [[], [(1400, 540, 1080, 520, 0), (1400, 780, 1080, 700, 0.1)], [(1120, 640, 900, 620, 0)]],
        "dead": {2: ["a1", "a2", "c"]}, "mute": {1: ["a1"], 2: ["m2"]}},
    "mohi": {
        "title": "BATTLE OF MOHI, 1241",
        "bg": [("river", [(1130, -40), (1090, 240), (1160, 480), (1100, 760), (1180, 1120)], 60), ("wall", _ell(560, 540, 215, 165), 9), ("road", [(780, 480), (1000, 440), (1130, 440), (1500, 420)], 22), ("wood", _smooth([(1330, 560), (1620, 520), (1700, 700), (1500, 800), (1320, 740)]))],
        "tags": [("SAJÓ RIVER", 1235, 960), ("BRIDGE", 1130, 520), ("TO PEST", 120, 600)],
        "units": {"hc": (HU, "inf", 250, 150, "HUNGARIAN CAMP · RING OF WAGONS"), "hk": (HU, "cav", 180, 70, "KING BÉLA IV"), "xb": (HU, "inf", 120, 80, "CROSSBOWMEN"),
                  "b1": (M_, "cav", 260, 90, "BATU"), "bat": (M_, "face:p_batu", 110, 110, ""), "s1": (M_, "cav", 260, 90, ""), "sub": (M_, "face:p_subutai", 110, 110, "SUBUTAI"), "n1": (M_, "cav", 220, 80, ""), "w1": (M_, "cav", 90, 190, ""), "w2": (M_, "cav", 90, 150, ""),
                  "cat": (M_, "inf", 130, 60, "CATAPULTS")},
        "phases": [{"hc": (560, 540), "b1": (1450, 420), "bat": (1660, 420), "s1": (1560, 860), "sub": (1770, 860)},
                   {"hc": (560, 540), "xb": (985, 445), "b1": (1290, 430), "bat": (1500, 420), "s1": (1560, 860), "sub": (1770, 860)},
                   {"hc": (560, 540), "xb": (985, 445), "b1": (1290, 430), "bat": (1500, 420), "s1": (860, 860), "sub": (1050, 900)},
                   {"hc": (560, 540), "b1": (930, 420), "bat": (1080, 330), "s1": (720, 820), "sub": (930, 860), "n1": (560, 270), "w1": (240, 420), "w2": (250, 710), "cat": (880, 590)},
                   {"hc": (560, 540), "b1": (930, 420), "bat": (1080, 330), "s1": (720, 820), "sub": (930, 860), "n1": (560, 270), "w1": (260, 330), "w2": (290, 790), "cat": (880, 590)},
                   {"hc": (200, 560, 260, 70), "b1": (660, 480), "bat": (860, 400), "s1": (430, 780), "sub": (640, 840), "n1": (420, 330), "w1": (180, 300), "w2": (180, 830), "cat": (880, 590)}],
        "arrows": [[], [(1420, 440, 1160, 445, 0)], [(1520, 900, 1000, 890, 0.15)], [], [(400, 550, 170, 560, 0)], [(420, 420, 260, 500, 0.1), (400, 720, 270, 640, -0.1)]],
        "fires": {3: [(480, 480), (640, 600)], 4: [(480, 480), (640, 600), (600, 480)], 5: [(520, 520), (620, 600)]}, "dead": {5: ["hc"]}, "mute": {4: ["cat"], 5: ["hc", "cat"]}},
    "baghdad": {
        "title": "THE SIEGE OF BAGHDAD, 1258",
        "bg": [("river", _smooth([(700, -60), (760, 200), (690, 420), (820, 620), (760, 850), (860, 1140)], 2, False), 90), ("wall", _smooth([(830, 260), (1180, 220), (1390, 420), (1360, 700), (1120, 830), (880, 790)], 2, False), 12), ("town", [(480, 480), (540, 560), (460, 620), (560, 680), (420, 540)])],
        "tags": [("BAGHDAD", 1090, 520), ("TIGRIS", 640, 190), ("WEST BANK", 480, 420)],
        "units": {"hul": (M_, "face:p_hulegu", 120, 120, "HULAGU"), "e1": (M_, "inf", 330, 90, "MONGOL ARMY"), "e2": (M_, "inf", 90, 260, ""), "e3": (M_, "inf", 330, 90, ""), "w1": (M_, "inf", 90, 330, ""), "cat": (M_, "inf", 130, 70, "CATAPULTS"), "d": (AB, "inf", 230, 90, "GARRISON"), "bo": (M_, "fleet", 130, 70, "BOATS BLOCK THE RIVER")},
        "phases": [{"hul": (1730, 560), "e1": (1560, 215), "e2": (1580, 560), "e3": (1290, 940), "w1": (300, 560), "d": (1080, 620)},
                   {"hul": (1730, 560), "e1": (1560, 215), "e2": (1580, 480), "e3": (1230, 905), "w1": (300, 560), "d": (1080, 620), "cat": (1530, 760), "bo": (720, 900)}],
        "arrows": [[], [(1500, 740, 1400, 690, 0)]], "fires": {1: [(1372, 640), (1360, 700), (1260, 640)]}, "dead": {}, "mute": {}},
    "aynjalut": {
        "title": "BATTLE OF AIN JALUT, 1260",
        "bg": [("hill", _smooth([(60, 760), (520, 700), (900, 760), (1000, 960), (500, 1060), (40, 1000)])), ("hill", _smooth([(200, 110), (760, 100), (820, 230), (420, 300), (160, 240)])), ("river", [(1000, 640), (1300, 600), (1600, 640), (1960, 600)], 12)],
        "tags": [("GILBOA HILLS", 500, 985), ("SPRING OF GOLIATH", 1130, 660)],
        "units": {"k1": (M_, "cav", 330, 90, "KITBUQA"), "k2": (M_, "cav", 260, 80, ""), "k3": (M_, "cav", 260, 80, ""), "v": (MA, "cav", 230, 90, "VANGUARD"), "h1": (MA, "cav", 300, 90, ""), "h2": (MA, "cav", 300, 90, "HIDDEN ARMY"), "h3": (MA, "cav", 260, 90, ""), "q": (MA, "face:p_qutuz", 120, 120, "QUTUZ")},
        "phases": [{"k1": (1560, 500), "k2": (1650, 370), "k3": (1650, 630), "v": (1050, 500), "h1": (480, 220), "h2": (520, 830), "h3": (300, 520), "q": (130, 520)},
                   {"k1": (1000, 500), "k2": (1180, 390), "k3": (1180, 600), "v": (600, 500), "h1": (480, 220), "h2": (520, 830), "h3": (300, 520), "q": (130, 520)},
                   {"k1": (880, 500), "k2": (1010, 400), "k3": (1010, 600), "v": (560, 500), "h1": (820, 270), "h2": (860, 740), "h3": (320, 520), "q": (130, 520)},
                   {"k1": (880, 500), "k2": (1010, 400), "k3": (1010, 600), "v": (620, 420), "h1": (960, 270), "h2": (1000, 740), "h3": (600, 560), "q": (420, 500)}],
        "arrows": [[], [(1480, 500, 1200, 500, 0)], [(500, 280, 700, 290, -0.2), (560, 780, 720, 740, 0.2)], [(480, 500, 700, 500, 0)]], "dead": {3: ["k2", "k3", "k1"]}, "mute": {2: ["v", "h2"], 3: ["v", "h2"]}},
    "yamen": {
        "title": "BATTLE OF YAMEN, 1279",
        "bg": [SEAB, ("land", _smooth([(-60, -60), (560, -60), (620, 200), (520, 480), (560, 800), (430, 1140), (-60, 1140)])), ("land", _smooth([(1380, -60), (1980, -60), (1980, 1140), (1520, 1140), (1400, 820), (1460, 500), (1360, 220)]))],
        "tags": [("YAMEN BAY", 960, 140), ("TO THE OPEN SEA", 960, 940)],
        "units": {"s1": (SO, "shiph", 620, 100, ""), "s2": (SO, "shiph", 620, 100, "SONG FLEET · CHAINED TOGETHER"), "n": (M_, "shiph", 460, 90, "MONGOL FLEET"), "s": (M_, "shiph", 460, 90, "")},
        "phases": [{"s1": (960, 480), "s2": (960, 580), "s": (960, 850)}, {"s1": (960, 480), "s2": (960, 580), "s": (960, 830), "n": (960, 230)}, {"s1": (960, 480), "s2": (960, 580), "s": (960, 710), "n": (960, 350)}],
        "arrows": [[], [], [(960, 250, 960, 300, 0)]], "fires": {2: [(760, 470), (1010, 560), (1160, 480)]}, "dead": {2: ["s1", "s2"]}, "mute": {2: ["s", "n"]}},
}

LINES = [ln.strip() for ln in (ROOT / "script" / "text.txt").read_text().splitlines()]
LINES = [ln.lstrip("> ").strip() for ln in LINES if ln and ln[0] not in "#~"]
SC = []
_mood = "a"


def MOOD(m):
    global _mood
    _mood = m


def S(start, **kw):
    n = len(SC)
    assert LINES[n].startswith(start), "фраза %d: %r ≠ %r" % (n + 1, start, LINES[n][:60])
    if "full" in kw and kw["full"] is None:
        kw.pop("full")
    kw.setdefault("mood", _mood)
    kw.setdefault("nohud", True)
    if SC and SC[-1][1].get("reveal") and "layer" not in kw:  # после присоединения земель карта остаётся новой
        kw["layer"] = SC[-1][1]["reveal"]
    SC.append((LINES[n], kw))


def _pt(c):
    return CITY[c] if isinstance(c, str) else c


def army(side, at, n=3, to=None, delay=0.0):
    o = {}
    if to:
        o["to"] = _pt(to)
    if delay:
        o["delay"] = delay
    return ("army", side, 14, _pt(at), n, o)


def ship(side, at, n=3, to=None, delay=0.0, left=False):
    o = {"left": left}
    if to:
        o["to"] = _pt(to)
    if delay:
        o["delay"] = delay
    return ("ship", side, 14, _pt(at), n, o)


def fire(at, n=1, delay=0.0):
    return ("fire", "x", 14, _pt(at), n, {"delay": delay})


def _pt(c):
    return CITY[c] if isinstance(c, str) else c


def X(c):
    return ("x", _pt(c))


def PU(c):
    return ("pulse", _pt(c))


def Q(c):
    return ("?", _pt(c))


def T(name, city, n=1):
    return (name, [i for i, c in enumerate(TRACKS[name]) if c == city][n - 1])



KEEP = ("cam", "layer", "badge", "hud", "nohud", "trk", "mood", "notrk", "fbadge", "reveal", "reveal_dir")


def _strip(n, start):
    assert LINES[n - 1].startswith(start), "фраза %d: %r ≠ %r" % (n, start, LINES[n - 1][:60])
    kw = SC[n - 1][1]
    for k in list(kw):
        if k not in KEEP:
            kw.pop(k)
    return kw


def B(name, ph, **k):
    return dict(battle=(name, ph), **k)


# ================= ХУК =================
MOOD("c")
S("Февраль 1258", full=full("s_baghdad"), cam=IRQ, layer="1256", badge="FEBRUARY 1258", fbadge=True)
S("Пятьсот лет", cam=MID, layer="1256", badge="1258", labels=["Baghdad"], marks=[PU("Baghdad")], arrows=[("_dunhuang", "Baghdad", 0.12), ("Cairo", "Baghdad", 0.2, 0.4), ("Constantinople", "Baghdad", 0.15, 0.8), ("_hormuz", "Baghdad", -0.15, 1.2)], names_off=True)
S("Теперь его", **B("baghdad", 0), cam=IRQ)
S("Через десять", full=full("i_baghdad"), cam=IRQ)
S("Сделают это", full=full("s_steppe"), cam=STEP)
MOOD("b")
S("Чуть больше", cam=EURA, layer="1206", reveal="PEAK", badge="1206 → 1279", names_off=True)
S("Это самая", cam=EURA, layer="PEAK", badge="1279", names_off=True, title=("MONGOL EMPIRE", (85.0, 50.0)), stats=[("LARGEST CONTIGUOUS EMPIRE IN HISTORY", (85.0, 43.0), "y")])
S("Как мальчик", full=full("i_escape", x=0.3, z=0.2), cam=ONON)
S("Почему города", full=full("s_archers"), cam=KHWC)
S("И почему", cam=EURA, layer="PEAK", reveal="1394", badge="1279 → 1394", names_off=True)
S("Это монголы", cam=EURA, layer="PEAK", badge="1162 – 1368", names_off=True, title=("THE MONGOLS", (85.0, 48.0)))
# ================= СТЕПЬ =================
MOOD("a")
S("Конец двенадцатого", cam=STEP, layer="1160", badge="≈ 1160")
S("Зимой здесь", full=full("i_steppe"), cam=STEP)
S("Народы степи", full=full("i_steppe", x=0.35, y=0.7, z=0.2), cam=STEP)
S("Монголы здесь", cam=STEPE, layer="1160", badge="≈ 1160", marks=[PU("_tatar")])
S("На западе", cam=STEPW)
S("На севере", cam=(107, 50.0, 1900), marks=[PU("_merkit")])
S("Все воюют", full=full("s_archers", x=0.45, z=0.2), cam=STEP)
S("А на юге", cam=NCH, marks=[PU("Zhongdu")], labels=["Zhongdu"])
S("Цзинь платит", cam=(111, 43.5, 3000), arrows=[("Zhongdu", "_tatar", 0.15), ("Zhongdu", "_kerait", 0.15, 0.6)], labels=["Zhongdu"])
S("Рядом с ней", cam=CHN)
S("Никто из", cam=(111, 40, 4600), names_off=True, marks=[PU("_mongol")])
# ================= МАЛЬЧИК С КОЛОДКОЙ =================
S("Около 1162", cam=ONON, badge="≈ 1162", labels=["Onon"], marks=[PU("Onon")])
S("Говорят, он", cam=ONON, labels=["Onon"], portrait=TEM)
S("Когда мальчику", cam=STEPE, badge="≈ 1171", arrows=[("Onon", "_konkirat", 0.2)], labels=["Onon"], stats=[("AGE 9", (111.0, 45.6), "y")])
MOOD("c")
S("На обратном", cam=STEPE, arrows=[("_konkirat", "Onon", 0.2)], marks=[X((116.2, 48.0))], stats=[("YESUGEI IS POISONED", (114.0, 45.4), "w")])
S("Род сразу", full=full("s_steppe", x=0.6, z=0.2), cam=ONON)
S("Мать Темучина", cam=ONON, badge="1170s", labels=["Onon"], marks=[PU("Onon")], stats=[("HÖELÜN AND HER CHILDREN, ALONE", (111.0, 46.6), "w")])
S("Они копали", full=full("i_steppe", x=0.75, y=0.6, z=0.3), cam=ONON)
S("Голод сделал", cam=ONON, portrait=TEM, labels=["Onon"], marks=[X("Onon")], stats=[("HE KILLS HIS HALF-BROTHER BEKTER", (111.8, 46.6), "w")])
S("Мать кричала", full=full("i_steppe", x=0.2, y=0.5, z=0.3), cam=ONON)
S("Кроме собственной", full=full("i_steppe", x=0.2, y=0.5, z=0.3), cam=ONON, quote=("Apart from your shadows, you have no friends!", "HÖELÜN, SECRET HISTORY OF THE MONGOLS"))
MOOD("b")
S("Потом за", cam=ONON, badge="≈ 1177", labels=["Onon"], arrows=[("_merkit", "Onon", 0.2)], units=[army("huns", (109.2, 49.6), 3, to=(110.0, 48.95))], names_off=True, stats=[("THE TAYICHIUD HUNT HIM", (111.5, 46.7), "w")])
S("Ему надели", full=full("i_escape", x=0.25, y=0.35, z=0.3), cam=ONON)
S("Но ночью", full=full("i_escape", x=0.7, y=0.3, z=0.3), cam=ONON)
S("Он спрятался", full=full("i_escape", x=0.3, y=0.4), cam=ONON)
S("Один из", full=full("i_escape", x=0.8, y=0.25, z=0.45), cam=ONON)
S("Этот человек", cam=ONON, labels=["Onon"], arrows=[("Onon", "Baljuna", -0.2)], stats=[("SORKHAN-SHIRA SAVES HIM", (111.4, 46.6), "y")])
S("Темучин запомнил", cam=ONON, portrait=TEM, stats=[("LOYALTY OVER BLOOD", (112.0, 46.7), "y")])
# ================= БОРТЭ =================
MOOD("a")
S("Он вырос", trio=[TEM, BOR], full=full("i_steppe"), cam=STEP)
MOOD("b")
S("Но вскоре", cam=(108.6, 49.6, 1500), badge="≈ 1180", units=[army("merkit", (107.0, 50.8), 4, to=(109.6, 48.9))])
S("Темучин ускакал", cam=(108.6, 49.6, 1500), arrows=[("_burkhan", "_merkit", -0.25)], portrait=BOR)
S("Он мог", full=full("s_steppe", x=0.35, z=0.25), cam=STEP)
S("Но он решил", cam=STEP, portrait=TEM, names_off=False)
S("Помог Тогорил", cam=STEP, portrait=TOG, marks=[PU("_kerait")])
S("И Джамуха", trio=[TEM, JAM], full=full("i_steppe"), cam=STEP)
S("Ночью их", cam=(107.5, 49.4, 1700), arrows=[("_kerait", "_merkit", 0.15), ("_mongol", "_merkit", 0.2, 0.4)], marks=[X("_merkit")], names_off=True)
S("В темноте", full=full("i_escape", x=0.75, y=0.25, z=0.5), cam=(107.5, 49.4, 1700))
MOOD("a")
S("Скоро Бортэ", cam=ONON, badge="≈ 1182", portrait=BOR, stats=[("JOCHI IS BORN", (112.2, 46.7), "y")])
S("Темучин признал", cam=ONON, portrait=TEM, stats=[("WHOSE SON?", (112.2, 46.7), "w")])
# ================= ДВА ПОБРАТИМА =================
S("Полтора года", trio=[TEM, JAM], full=full("s_steppe"), cam=STEP)
S("Джамуха верил", hero=JAM + (["TRUSTS NOBLE BIRTH"],), full=full("s_steppe"), cam=STEP)
S("Пастух у", hero=TEM + (["TRUSTS LOYALTY", "A SHEPHERD MAY COMMAND PRINCES"],), full=full("s_steppe"), cam=STEP)
MOOD("c")
S("Около 1187", cam=ONON, badge="≈ 1187", labels=["Onon"], marks=[X((112.4, 47.6))], stats=[("70 CAULDRONS", (111.4, 46.4), "w")])
S("Он победил", cam=STEPE, portrait=TEM, arrows=[("_kerait", "Onon", 0.2), ("_konkirat", "Onon", -0.2, 0.4)])
MOOD("b")
S("В 1196", cam=STEPE, badge="1196", arrows=[("_kerait", "_tatar", -0.12), ("_mongol", "_tatar", 0.12, 0.3)], marks=[X("_tatar")])
S("В одном из", full=full("i_archers"), cam=STEPE, badge="≈ 1201", fbadge=True)
S("Потом он", hero=JEB + (["“WHO SHOT THAT ARROW?”"],), full=full("i_archers"), cam=STEPE)
S("Это я", full=full("i_archers", x=0.75, z=0.3), cam=STEPE, quote=("It was I. Spare me, and I will cut the deep water and shatter the rock for you.", "JEBE, SECRET HISTORY OF THE MONGOLS"))
S("Темучин взял", hero=JEB + (["“WHO SHOT THAT ARROW?”", "HIS NEW NAME: JEBE, “THE ARROW”"],), full=full("i_archers"), cam=STEPE)
S("Через двадцать", cam=(76, 43, 7200), layer="1160", badge="1201 → 1221", names_off=True, arrows=[("_mongol", "_iran", 0.12), ("_iran", "_caucasusN", 0.15, 1.1)])
S("В 1202", cam=STEPE, layer="1160", reveal="1202", badge="1202")
S("Но теперь", cam=STEP, layer="1202", portrait=TOG)
MOOD("c")
S("В 1203", cam=STEPE, badge="1203", arrows=[("_kerait", "_konkirat", -0.12)], marks=[X((116.4, 46.6))])
S("С ним осталась", cam=ONON, labels=["Baljuna"], marks=[PU("Baljuna")], stats=[("A HANDFUL OF MEN", (111.4, 46.6), "w")])
MOOD("b")
S("Через несколько", cam=STEP, layer="1202", reveal="1203", reveal_dir="w", badge="AUTUMN 1203", arrows=[("Baljuna", "_kerait", 0.12)])
S("В 1204", cam=STEPW, layer="1203", reveal="1204", reveal_dir="w", badge="1204", arrows=[("_kerait", "_naiman", 0.12)])
S("Джамуху предали", cam=STEP, layer="1204", badge="≈ 1206", portrait=JAM)
S("Темучин казнил", trio=[TEM, JAM], full=full("i_steppe"), cam=STEP)
S("На небе", full=full("i_steppe", x=0.5, y=0.2, z=0.3), cam=STEP, quote=("There is one sun in the sky. In the steppe there can be only one khan.", "ATTRIBUTED TO JAMUKHA"))
MOOD("c")
S("Джамуха сам", full=full("s_steppe", x=0.3, y=0.3, z=0.3), cam=STEP)
# ================= ЧИНГИСХАН =================
MOOD("a")
S("Весна 1206", cam=STEP, layer="1204", reveal="1206", badge="SPRING 1206", labels=["Onon"], marks=[PU("Onon")])
S("Подняли белое", full=full("i_kurultai"), cam=STEP, badge="1206", fbadge=True)
S("Ему около", hero=CHI + (["≈ 44 YEARS OLD", "ONE RULER FOR THE WHOLE STEPPE"],), full=full("i_kurultai"), cam=STEP)
MOOD("b")
S("Первым делом", cam=STEP, layer="1160", reveal="1206", badge="1206", names_off=True)
S("Всех мужчин", cam=STEP, layer="1206", names_off=True, stats=[("10", (95.0, 47.5), "w"), ("100", (100.5, 47.5), "w"), ("1,000", (106.5, 47.5), "w"), ("10,000 · TUMEN", (115.0, 47.5), "y")])
S("Татары, кереиты", cam=STEP, names_off=True, units=[army("tatar", (100.5, 47.5), 4), army("kerait", (106, 47.5), 4, delay=0.4), army("mongol", (111.5, 47.5), 4, delay=0.8)])
S("Если из", cam=STEP, names_off=True, stats=[("ONE RUNS → ALL TEN DIE", (106.0, 47.2), "w")])
S("Командиров он", hero=SUB + (["A BLACKSMITH'S SON", "ONE OF THE GREATEST GENERALS EVER"],), full=full("s_archers"), cam=STEP)
S("Воин садился", full=full("i_steppe", x=0.4, y=0.75, z=0.35), cam=STEP)
S("У каждого", full=full("s_steppe", x=0.7, y=0.65, z=0.35), cam=STEP)
S("Тугой лук", full=full("s_archers", x=0.35, z=0.3), cam=STEP)
S("Любимый приём", full=full("i_archers", x=0.3, z=0.25), cam=STEP)
S("А тем", cam=STEP, layer="1206", names_off=True, stats=[("OPEN THE GATES → LIVE", (100.0, 47.4), "y"), ("FIGHT → NO MERCY", (112.5, 47.4), "w")])
S("Слухи об", full=full("i_archers", x=0.5, z=0.25), cam=STEP)
# ================= СТЕНА КИТАЯ =================
S("Сначала Чингисхан", cam=XIAC, layer="1206", badge="1209", labels=["Zhongxing"], arrows=[("_hexi", "Zhongxing", 0.12)], units=[army(M_, (104.0, 40.4), 4, to=(105.2, 39.2))])
S("Брать стены", cam=(106.3, 38.8, 800), labels=["Zhongxing"], units=[army(M_, (105.3, 39.4), 4)], stats=[("THEY TURN THE YELLOW RIVER", (106.3, 37.75), "w")])
S("Но дамбу", cam=(106.3, 38.8, 800), labels=["Zhongxing"], units=[army(M_, (105.3, 39.4), 4, to=(104.4, 40.0))], marks=[X((106.0, 39.35))], stats=[("THEIR OWN CAMP IS FLOODED", (106.3, 37.75), "w")])
S("Царь всё", cam=(103, 43, 4300), layer="1206", reveal="1209", reveal_dir="s", badge="1209 – 1210")
S("А в 1211", cam=NCH, layer="1209", badge="1211", arrows=[("_gobi", "_gobiS", 0.1)], units=[army(M_, (108.0, 44.0), 5, to=(111.6, 42.4))])
S("У этой", cam=NCH, names_off=True, stats=[("JIN: ≈ 50 MILLION PEOPLE", (115.5, 38.2), "w"), ("MONGOLS: UNDER 1 MILLION", (106.8, 45.0), "y")])
S("Огромная армия", cam=JINC, labels=["Yehuling", "Zhongdu"], units=[army("jin", (115.0, 40.25), 8), army(M_, (113.0, 41.9), 4)])
S("Чингисхан ударил", full=full("i_yehuling"), cam=JINC)
MOOD("c")
S("Говорят, и", full=full("i_yehuling", x=0.75, y=0.75, z=0.35), cam=JINC)
MOOD("b")
S("Но города", cam=NCH, labels=["Zhongdu", "Kaifeng"], marks=[PU("Zhongdu"), PU("Kaifeng")], portrait=CHI)
S("Пленные китайские", full=full("i_xiangyang", x=0.3, z=0.25), cam=NCH)
S("В 1215", cam=JINC, badge="1215", labels=["Zhongdu"], units=[army(M_, (115.2, 40.9), 5, to=(115.9, 40.35)), fire("Zhongdu", 3, 2.0)], names_off=True)
S("Город горел", full=full("i_zhongdu"), cam=JINC)
S("Двор Цзинь", cam=NCH, layer="1209", reveal="1215", reveal_dir="s", badge="1215", labels=["Kaifeng"], arrows=[("Zhongdu", "Kaifeng", -0.15)])
MOOD("a")
S("Среди пленных", hero=YEL + (["PRISONER FROM ZHONGDU", "REMEMBER HIM"],), full=full("i_zhongdu"), cam=NCH)
S("В 1218", cam=(83, 43, 4400), layer="1215", reveal="1218", reveal_dir="w", badge="1218", portrait=JEB, arrows=[("_west", "Balasagun", 0.15), ("Balasagun", "Kashgar", 0.2, 0.9)])
S("Там монголов", cam=(77, 41, 2300), layer="1218", labels=["Balasagun", "Kashgar"], names_off=True, stats=[("WELCOMED AS LIBERATORS", (78.0, 43.9), "y")])
S("И теперь", cam=KHWC, layer="1218", badge="1218")
# ================= КАРАВАН В ОТРАР =================
S("Это Хорезм", cam=(72, 40, 5600), labels=["Samarkand"], arrows=[("_dunhuang", "Samarkand", 0.1), ("Samarkand", "_hamadan", 0.1, 0.8)], names_off=False)
S("Шах Мухаммед", cam=KHWC, portrait=SHA, labels=["Samarkand"])
S("Чингисхан не", trio=[CHI, SHA], full=full("i_silkroad"), cam=KHWC)
S("Я правитель", full=full("i_silkroad"), cam=KHWC, quote=("I rule the lands of the rising sun, and you those of the setting sun. Let there be peace between us.", "GENGHIS KHAN TO THE SHAH, 1218"))
S("В 1218", cam=OTR, badge="1218", labels=["Otrar"], arrows=[("_tajik", "Otrar", 0.2)], stats=[("≈ 450 MERCHANTS", (68.3, 40.6), "y")])
MOOD("c")
S("Наместник объявил", full=full("i_otrar"), cam=OTR)
S("Спасся один", full=full("i_otrar", x=0.65, y=0.45, z=0.35), cam=OTR)
S("Хан отправил", cam=(82, 43, 5200), labels=["Samarkand"], arrows=[("Karakorum", "Samarkand", 0.15)], portrait=CHI, names_off=True)
S("Шах казнил", hero=SHA + (["ENVOY EXECUTED", "BEARDS CUT OFF"],), full=full("i_bukhara"), cam=OTR)
S("Чингисхан поднялся", hero=CHI + (["THREE DAYS OF PRAYER", "ALONE ON THE MOUNTAIN"],), full=full("i_steppe"), cam=STEP)
MOOD("b")
S("Когда он", cam=(80, 42, 5600), layer="1218", badge="1219", names_off=True, arrows=[("Karakorum", "Otrar", 0.12)], marks=[X("Samarkand")])
# ================= КОНЕЦ ХОРЕЗМА =================
S("Осенью 1219", cam=OTR, badge="AUTUMN 1219", labels=["Otrar"], units=[army(M_, (70.6, 43.3), 8, to=(69.3, 43.0))])
S("Войск у", cam=KHWC, portrait=SHA, labels=["Samarkand"])
S("Поэтому он", cam=KHWC, labels=["Otrar", "Bukhara", "Samarkand", "Gurganj", "Merv", "Herat"], units=[army("khwarazm", (67.9, 43.8), 1), army("khwarazm", (63.6, 40.5), 1, delay=0.2), army("khwarazm", (66.4, 38.7), 1, delay=0.4), army("khwarazm", (58.4, 43.0), 1, delay=0.6), army("khwarazm", (61.2, 36.6), 1, delay=0.8), army("khwarazm", (61.6, 33.3), 1, delay=1.0)], names_off=True)
S("Пока сыновья", cam=TRX, labels=["Otrar", "Bukhara"], units=[army(M_, (68.9, 42.2), 3)], marks=[Q((66.4, 42.5))], portrait=CHI)
S("Он прошёл", cam=TRX, labels=["Otrar", "Bukhara"], arrows=[("Otrar", "_kyzyl", 0.15)], stats=[("KYZYLKUM DESERT", (63.4, 42.3), "w")], names_off=True)
S("И в феврале", cam=TRX, badge="FEBRUARY 1220", labels=["Otrar", "Bukhara", "Samarkand"], arrows=[("_kyzyl", "Bukhara", 0.2)], units=[army(M_, (64.8, 40.8), 5, to=(64.5, 40.25))], names_off=True)
S("Город сдался", full=full("i_bukhara"), cam=TRX)
S("Я наказание", full=full("i_bukhara", y=0.4, z=0.25), cam=TRX, quote=("I am the punishment of God. Had you not sinned, God would not have sent me upon you.", "GENGHIS KHAN AT BUKHARA, AS TOLD BY JUVAYNI"))
S("Потом Бухара", cam=TRX, labels=["Bukhara", "Samarkand"], units=[fire("Bukhara", 4)], names_off=True)
S("Следом пала", cam=TRX, badge="MARCH 1220", labels=["Bukhara", "Samarkand"], arrows=[("Bukhara", "Samarkand", 0.25)], units=[fire("Samarkand", 3, 1.2)], names_off=True)
S("А наместнику", cam=OTR, labels=["Otrar"], units=[fire("Otrar", 3)], stats=[("OTRAR FALLS", (68.3, 40.9), "w")], names_off=True)
S("Шах бежал", trio=[JEB, SUB], full=full("s_archers"), cam=CAS)
S("Они гнали", cam=(58, 37, 2900), badge="1220", labels=["Nishapur", "Rey"], arrows=[("Samarkand", "Nishapur", 0.12), ("Nishapur", "Rey", 0.12, 0.8), ("Rey", "_abas0", 0.25, 1.6)], names_off=True)
MOOD("c")
S("Повелитель Хорезма", cam=(53.0, 38.0, 1100), badge="DECEMBER 1220", marks=[PU("_abaskun")], portrait=SHA, stats=[("DIES ON AN ISLAND", (54.4, 36.2), "w")], names_off=True)
S("Потом настала", cam=KHO, badge="1221", labels=["Merv", "Nishapur", "Herat"], units=[fire("Merv", 3), fire("Nishapur", 3, 0.7), fire("Herat", 3, 1.4)], names_off=True)
S("Летописцы пишут", cam=KHO, labels=["Merv", "Nishapur", "Herat"], units=[fire("Merv", 3), fire("Nishapur", 3), fire("Herat", 3)], names_off=True)
MOOD("b")
S("Сдаваться не", cam=(66, 34.6, 2000), portrait=JAL)
S("Он сумел", cam=(68.8, 34.8, 1100), labels=["Parwan", "Kabul"], marks=[X("Parwan")], units=[army("khwarazm", (68.4, 34.55), 3), army(M_, (69.8, 35.7), 3)], names_off=True)
S("Тогда за", cam=(70.0, 34.0, 1300), badge="NOVEMBER 1221", labels=["Indus"], arrows=[("_khing", "Indus", 0.15)], portrait=CHI, names_off=True)
S("Когда надежды", full=full("i_indus"), cam=(70.0, 34.0, 1300))
S("Лучники подняли", full=full("i_indus", x=0.85, y=0.25, z=0.35), cam=(70.0, 34.0, 1300))
S("Вот каким", full=full("i_indus", x=0.85, y=0.25, z=0.35), cam=(70.0, 34.0, 1300), quote=("Such a son must a father have!", "GENGHIS KHAN ON JALAL AL-DIN"))
S("За три", cam=KHWC, layer="1218", reveal="1221", reveal_dir="w", badge="1219 – 1221")
# ================= РЕЙД ВОКРУГ МОРЯ =================
S("А что стало", trio=[JEB, SUB], full=full("i_archers"), cam=CAS)
S("Они попросили", cam=CAS, layer="1221", badge="1220", marks=[Q((51.0, 42.2))], units=[army(M_, (52.4, 36.2), 4)], stats=[("≈ 20,000 HORSEMEN", (56.0, 34.6), "y")], names_off=True)
S("Они прошли", cam=(47.5, 39.6, 1900), badge="1221", labels=["Tbilisi", "Tabriz"], arrows=[("Rey", "Tabriz", 0.15), ("Tabriz", "Tbilisi", 0.15, 0.9)], marks=[X((45.3, 41.2))])
S("Зимой перевалили", cam=CAUC, badge="1222", arrows=[("_caucS", "_derbent", 0.1), ("_derbent", "_caucasusN", 0.2, 0.8)], units=[army("cuman", (43.6, 44.6), 3)])
S("Вместе они", cam=CAUC, units=[army("cuman", (43.6, 45.1), 4), army(M_, (46.6, 43.6), 4)], stats=[("“WE ARE BROTHERS”", (45.0, 41.0), "y")], names_off=True)
S("Половцы ушли", cam=CAUC, marks=[X((44.0, 43.2))], arrows=[("_caucasusN", "_kuban", 0.2), ("_kuban", "_dnieper", -0.12, 0.8)], names_off=True)
S("Те бросились", cam=(34.0, 49.0, 2300), badge="1223", labels=["Kyiv"], arrows=[("_kuban", "Kyiv", 0.12)], units=[army("huns", (31.4, 49.7), 4, delay=1.2)], names_off=True)
S("Монголы начали", cam=(35.2, 48.2, 1500), labels=["Kalka"], arrows=[("_dnieper", "Kalka", 0.1)], units=[army("huns", (32.6, 48.2), 4, to=(35.4, 47.9))], stats=[("9 DAYS OF RETREAT", (35.2, 49.6), "y")], names_off=True)
S("Тридцать первого", **B("kalka", 0), cam=KALK, badge="31 MAY 1223")
S("Союзники шли", **B("kalka", 1), cam=KALK)
S("И победители", **B("kalka", 2), cam=KALK)
S("Они проехали", cam=(53, 43.5, 4100), layer="1221", badge="1220 – 1223", arrows=[("Samarkand", "Rey", 0.12), ("Rey", "Tbilisi", 0.12, 0.6), ("Tbilisi", "Kalka", 0.15, 1.2), ("Kalka", "_volga", 0.15, 1.8), ("_volga", "_aral", 0.15, 2.4)], stats=[("≈ 8,000 KM", (62.0, 36.5), "y")], names_off=True)
MOOD("c")
S("Джэбэ умер", trio=[JEB, SUB], full=full("s_steppe"), cam=CAS)
# ================= СМЕРТЬ ХАНА =================
MOOD("a")
S("Чингисхану было", hero=CHI + (["≈ 60 YEARS OLD", "ONLY OLD AGE IS LEFT"],), full=full("i_steppe"), cam=STEP)
S("Из Китая", cam=(92, 40, 6400), layer="1221", badge="1220 – 1222", arrows=[("_changS", "Zhongdu", 0.1), ("Zhongdu", "_west", 0.12, 0.6), ("_west", "Samarkand", 0.15, 1.3), ("Samarkand", "_khing", 0.15, 2.0)], names_off=True, stats=[("MASTER CHANGCHUN", (100.0, 31.0), "w")])
S("Хан спросил", full=full("i_steppe", x=0.35, y=0.5, z=0.25), cam=(92, 40, 6400))
S("Есть способы", full=full("i_steppe", x=0.35, y=0.5, z=0.25), cam=(92, 40, 6400), quote=("There are ways to preserve life, but no medicine for immortality.", "MASTER CHANGCHUN, 1222"))
S("Хан поблагодарил", hero=CHI + (["HE VALUES THE TRUTH"],), full=full("i_steppe"), cam=STEP)
MOOD("c")
S("Надо было", cam=STEP, layer="1221", badge="≈ 1219 – 1223", names_off=True, stats=[("JOCHI", (95.0, 47.5), "w"), ("CHAGATAI", (102.0, 47.5), "w"), ("ÖGEDEI", (109.0, 47.5), "w"), ("TOLUI", (115.5, 47.5), "w")])
S("Второй сын", cam=STEP, names_off=True, stats=[("CHAGATAI", (111.0, 47.5), "w"), ("JOCHI", (101.0, 47.5), "w")], marks=[X((106.2, 47.5))])
S("Отец выбрал", hero=OGE + (["THIRD SON", "HE COULD RECONCILE ANYONE"],), full=full("i_kurultai"), cam=STEP)
S("Старший, Джучи", cam=(68, 46, 4400), layer="1221", badge="≈ 1227", portrait=BAT, stats=[("JOCHI'S LANDS", (68.0, 49.5), "y")], names_off=True)
MOOD("b")
S("Последний поход", cam=XIAC, layer="1221", badge="1226", labels=["Zhongxing"], arrows=[("_hexi", "Zhongxing", 0.15)], units=[army(M_, (102.2, 41.2), 5, to=(104.8, 39.4))])
S("На охоте", cam=XIAC, labels=["Zhongxing"], portrait=CHI)
MOOD("c")
S("В августе", hero=CHI + (["DIES IN AUGUST 1227", "HIS DEATH IS KEPT SECRET"],), full=full("i_funeral"), cam=XIAC)
S("Царство тангутов", cam=XIAC, layer="1221", reveal="1227", badge="1227", units=[fire("Zhongxing", 3, 1.0)], names_off=True)
S("Тело увезли", full=full("i_funeral"), cam=STEP)
S("А по могиле", cam=ONON, layer="1227", badge="1227", marks=[Q("_burkhan")], stats=[("THE GRAVE WAS NEVER FOUND", (111.0, 46.6), "w")], names_off=True)
MOOD("a")
S("Он начинал", cam=(92, 42, 8000), layer="1206", reveal="1227", badge="1206 → 1227", names_off=True, portrait=CHI)
S("Обычно на", cam=(92, 42, 8000), layer="1227", badge="1227", names_off=True, title=("MONGOL EMPIRE", (90.0, 47.0)))
# ================= ГОРОД ПОСРЕДИ СТЕПИ =================
S("В 1229", cam=(92, 42, 8000), layer="1227", badge="1229", portrait=OGE, names_off=False)
S("Он построил", full=full("i_karakorum"), cam=STEP, badge="1235", fbadge=True)
S("Во дворце", full=full("i_karakorum", x=0.45, y=0.35, z=0.4), cam=STEP)
MOOD("c")
S("Одни полководцы", cam=NCH, layer="1227", badge="1230s", stats=[("TURN THE FIELDS INTO PASTURE?", (114.5, 37.6), "w")], marks=[Q((114.5, 39.2))], names_off=True)
MOOD("a")
S("И тут", hero=YEL + (["THE PRISONER FROM ZHONGDU", "NOW THE KHAN'S ADVISER"],), full=full("i_karakorum"), cam=NCH)
S("Империю можно", full=full("i_karakorum", x=0.5, y=0.6, z=0.25), cam=NCH, quote=("An empire can be won on horseback, but it cannot be ruled on horseback.", "YELÜ CHUCAI"))
S("Он посчитал", cam=NCH, stats=[("SILVER", (110.0, 39.6), "w"), ("SILK", (114.5, 39.6), "w"), ("GRAIN", (118.5, 39.6), "w")], names_off=True)
S("Возможно, один", hero=YEL + (["ONE ADVISER", "MILLIONS OF LIVES SAVED?"],), full=full("i_silkroad"), cam=NCH)
S("Через всю", cam=(92, 43, 6800), layer="1227", badge="1234", labels=["Karakorum", "Samarkand", "Zhongdu"], route=["Zhongdu", "Karakorum", "_west", "Otrar", "Samarkand"], names_off=True)
S("Гонец менял", cam=(92, 43, 6800), labels=["Karakorum", "Samarkand", "Zhongdu"], route=["Zhongdu", "Karakorum", "_west", "Otrar", "Samarkand"], stats=[("200+ KM A DAY", (92.0, 36.0), "y")], names_off=True)
MOOD("b")
S("В 1234", cam=NCH, layer="1227", reveal="1234", reveal_dir="s", badge="1234", labels=["Kaifeng"], arrows=[("Zhongdu", "Kaifeng", 0.1), ("Xiangyang", "Kaifeng", 0.1)])
S("А через", cam=EURA, layer="1234", reveal="1235", badge="1235", arrows=[("Karakorum", "_volga", 0.12)], names_off=True)
# ================= ПОХОД НА ЗАПАД =================
S("Войско вёл", trio=[BAT, SUB], full=full("s_archers"), cam=WESTC)
S("Ему шестьдесят", hero=SUB + (["60 YEARS OLD", "TRAVELS IN A WAGON", "PLANS THE WHOLE WAR"],), full=full("i_archers"), cam=WESTC)
S("В 1236", cam=(50, 51, 2700), layer="1235", badge="1236", labels=["Bolghar"], arrows=[("_urals", "Bolghar", 0.12), ("_urals", "_volga", -0.12, 0.8)], units=[fire("Bolghar", 3, 1.6)])
S("Монголы шли", cam=WESTC, badge="WINTER 1237 – 1238", arrows=[("_volga", "Kyiv", -0.12)], units=[army(M_, (47.0, 51.6), 5, to=(39.0, 51.4))], names_off=True)
S("В декабре", cam=(31.5, 50.2, 1300), badge="DECEMBER 1240", labels=["Kyiv"], units=[army(M_, (33.2, 50.1), 5, to=(31.9, 49.9)), fire("Kyiv", 3, 2.0)], names_off=True)
S("Восточные княжества", cam=WESTC, layer="1235", reveal="1240", reveal_dir="w", badge="1240", labels=[])
S("Субэдэй разделил", cam=EUR, layer="1240", badge="1241", portrait=SUB, arrows=[("_galich", "_poland", -0.15), ("_galich", "_hungE", 0.1, 0.4), ("_galich", "_trans", 0.2, 0.8)])
S("Девятого апреля", cam=(18.0, 50.6, 1000), badge="9 APRIL 1241", labels=["Legnica"], marks=[X("Legnica")], units=[army(M_, (18.2, 51.2), 4, to=(17.4, 51.2)), army("poland", (15.0, 51.1), 3)])
S("Рыцари поскакали", full=full("i_legnica"), cam=(18.0, 50.6, 1000))
S("Князь Генрих", full=full("i_legnica", x=0.75, y=0.3, z=0.35), cam=(18.0, 50.6, 1000))
S("А через", cam=EUR, labels=["Legnica", "Mohi"], marks=[X("Legnica"), PU("Mohi")], badge="11 APRIL 1241")
# ================= МОХИ =================
S("Река Шайо", **B("mohi", 0), cam=HUN, badge="11 APRIL 1241")
S("Венгры поставили", **B("mohi", 0), cam=HUN, note="WAGONS CHAINED INTO A FORTRESS")
S("Ночью Батый", **B("mohi", 1), cam=HUN)
S("Но это", **B("mohi", 1), cam=HUN, note="ONLY HALF OF THE PLAN")
S("Субэдэй в", **B("mohi", 2), cam=HUN)
S("Утром лагерь", **B("mohi", 3), cam=HUN)
S("И вдруг", **B("mohi", 4), cam=HUN, note="A WAY OUT?")
S("Венгры побежали", **B("mohi", 5), cam=HUN)
MOOD("c")
S("Их расстреливали", full=full("i_mohi"), cam=HUN)
S("Король спасся", cam=(18.4, 45.8, 1250), layer="1240", reveal="1241", reveal_dir="w", badge="1241 – 1242", labels=["Pest", "Trau"], arrows=[("Mohi", "Pest", 0.1), ("Pest", "Trau", 0.15, 0.8)], names_off=True)
S("Дальше лежали", cam=EURW, layer="1241", labels=["Vienna", "Rome", "Paris"], marks=[Q("Vienna"), Q("Rome"), Q("Paris")], names_off=True)
S("Весной 1242", cam=(26, 47.4, 2700), layer="1241", reveal="1240", badge="SPRING 1242", arrows=[("Pest", "_dnieper", 0.15)], names_off=True)
S("За тысячи", cam=(60, 45, 12800), layer="1240", badge="DECEMBER 1241", labels=["Karakorum"], marks=[PU("Karakorum")], portrait=OGE, names_off=True)
S("Чингизиды спешили", cam=(60, 45, 12800), badge="1242", labels=["Karakorum"], arrows=[("Pest", "Karakorum", -0.12)], marks=[Q((20.0, 45.3))], names_off=True)
S("Батый остался", cam=WESTC, badge="1240s", labels=["Sarai"], marks=[PU("Sarai")], portrait=BAT, names_off=True)
# ================= ЖЕНЩИНЫ ИМПЕРИИ =================
MOOD("a")
S("Пока мужчины", full=full("i_karakorum", x=0.6, y=0.45, z=0.3), cam=EURA)
S("Пять лет", cam=(60, 45, 12800), layer="1243", badge="1241 – 1246", labels=["Karakorum"], stats=[("TÖREGENE KHATUN · REGENT", (90.0, 41.0), "y")])
S("Папа римский", cam=(60, 45, 12800), badge="1246", labels=["Rome", "Karakorum"], arrows=[("Rome", "Karakorum", -0.12)], names_off=True)
S("Приходи к", full=full("i_karakorum", x=0.6, y=0.45, z=0.3), cam=EURA, quote=("Come yourself, at the head of all your kings, and serve us. Then we shall recognise your submission.", "GÜYÜK KHAN TO THE POPE, 1246"))
S("Но Гуюк", cam=STEP, layer="1243", badge="1246 – 1248", labels=["Karakorum"], stats=[("GÜYÜK KHAN † 1248", (104.0, 43.6), "w")], names_off=True)
S("И тут", cam=STEP, badge="1248", stats=[("SORGHAGHTANI BEKI", (105.0, 48.6), "y"), ("WIDOW OF TOLUI, THE YOUNGEST SON", (105.0, 45.0), "w")], names_off=True)
S("Она отказалась", full=full("i_steppe", x=0.3, y=0.6, z=0.25), cam=STEP)
S("Каждого она", trio=[MON, KUB, HUL], full=full("i_karakorum"), cam=STEP)
S("Она договорилась", cam=EURA, layer="1243", badge="1251", labels=["Sarai", "Karakorum"], arrows=[("Sarai", "Karakorum", -0.12)], portrait=MON, names_off=True)
S("Запомните братьев", trio=[MON, KUB, HUL], full=full("i_kurultai"), cam=STEP, cap="AND THE YOUNGEST BROTHER, ARIQ BÖKE")
# ================= БАГДАД =================
MOOD("b")
S("Мункэ отправил", cam=(74, 40, 11500), layer="1243", reveal="1253", badge="1253", arrows=[("Karakorum", "_sichuan", 0.15), ("Karakorum", "Cairo", 0.12, 0.5)], labels=["Karakorum", "Cairo"], names_off=True)
S("В 1256", cam=(51, 36, 1700), layer="1256", badge="1256", labels=["Alamut"], marks=[X("Alamut")], portrait=HUL, units=[fire("Alamut", 2, 1.5)], names_off=True)
S("Потом он", cam=MID, layer="1256", badge="1257", labels=["Baghdad"], arrows=[("_hamadan", "Baghdad", 0.2)], names_off=False)
S("Мальчик, ты", full=full("s_baghdad", x=0.65, y=0.3, z=0.25), cam=MID, quote=("Young man, you think yourself master of the world. Do you not know that from east to west all the faithful serve me?", "CALIPH AL-MUSTA'SIM TO HULAGU"))
S("Но на", cam=(41, 33.5, 3000), labels=["Baghdad", "Cairo", "Damascus"], marks=[Q("Cairo"), Q("Damascus")], names_off=True)
S("В январе", **B("baghdad", 0), cam=IRQ, badge="JANUARY 1258")
S("Китайские мастера", **B("baghdad", 1), cam=IRQ)
MOOD("c")
S("Десятого февраля", **B("baghdad", 1), cam=IRQ, badge="10 FEBRUARY 1258", note="THE CALIPH SURRENDERS")
S("Город отдали", full=full("i_baghdad", x=0.7, y=0.35, z=0.3), cam=IRQ)
S("Говорят, книг", full=full("i_books"), cam=IRQ)
S("По легенде", hero=HUL + (["LOCKS THE CALIPH", "IN HIS OWN TREASURY"],), full=full("i_books"), cam=IRQ)
S("Ешь своё", full=full("i_books", x=0.7, y=0.6, z=0.3), cam=IRQ, quote=("Eat your gold. Why did you not give it to the soldiers who could have defended you?", "HULAGU, AS TOLD BY MARCO POLO"))
S("Кровь правителя", cam=IRQ, layer="1256", badge="20 FEBRUARY 1258", labels=["Baghdad"], units=[fire("Baghdad", 4)], names_off=True, stats=[("THE LAST CALIPH OF BAGHDAD †", (44.6, 31.9), "w")])
S("Халифат, которому", cam=MID, layer="1256", reveal="1258", reveal_dir="w", badge="750 – 1258", labels=["Baghdad"], names_off=True)
# ================= АЙН-ДЖАЛУТ =================
MOOD("b")
S("В 1260", cam=SYR, layer="1258", reveal="1260", reveal_dir="s", badge="1260", labels=["Aleppo", "Damascus", "Cairo"], arrows=[("_syria", "Aleppo", 0.15), ("Aleppo", "Damascus", 0.15, 0.9)], names_off=True)
S("Там правили", cam=SYR, layer="1260", labels=["Cairo"], portrait=QUT)
S("Многие из", cam=(37, 39.5, 4400), arrows=[("_dnieper", "Cairo", 0.2)], labels=["Cairo"], units=[army("cuman", (34.6, 47.0), 3)], names_off=True)
S("Послы Хулагу", hero=QUT + (["KILLS THE MONGOL ENVOYS", "MARCHES TO MEET THEM"],), full=full("i_aynjalut"), cam=SYR)
S("И тут", cam=CHN, layer="1260", badge="AUGUST 1259", labels=["Diaoyu"], marks=[X("Diaoyu")], portrait=MON, names_off=True)
S("Хулагу увёл", cam=(43, 35, 2600), layer="1260", badge="1260", arrows=[("Damascus", "Tabriz", -0.15)], units=[army(M_, (36.9, 34.0), 2)], stats=[("KITBUQA: UP TO 20,000", (40.0, 30.6), "w")], names_off=True)
S("Третье сентября", **B("aynjalut", 0), cam=PAL, badge="3 SEPTEMBER 1260")
S("Мамлюки показали", **B("aynjalut", 1), cam=PAL)
S("Китбуга бросился", **B("aynjalut", 2), cam=PAL)
S("Говорят, в", full=full("i_aynjalut"), cam=PAL)
S("Китбугу взяли", **B("aynjalut", 3), cam=PAL)
S("Миф о", cam=SYR, layer="1260", reveal="1261", badge="1260", labels=["Ain Jalut", "Cairo", "Damascus"], marks=[X("Ain Jalut")])
# ================= БРАТ НА БРАТА =================
MOOD("c")
S("А за", cam=EURA, layer="1261", badge="1260", portrait=KUB, names_off=True, stats=[("KUBLAI", (113.0, 37.0), "y"), ("ARIQ BÖKE", (100.0, 50.0), "w")])
S("За младшим", cam=(108, 42, 4300), labels=["Karakorum", "Dadu"], stats=[("ARIQ BÖKE", (103.0, 49.4), "w"), ("KUBLAI", (115.0, 37.6), "y")], names_off=True)
S("Хубилай перекрыл", cam=(108, 42, 4300), labels=["Karakorum", "Dadu"], arrows=[("Dadu", "Karakorum", 0.15)], marks=[X("_gobi")], names_off=True)
S("В 1264", cam=(108, 42, 4300), badge="1264", labels=["Karakorum", "Dadu"], arrows=[("Karakorum", "_shangdu", -0.15)], portrait=KUB, names_off=True)
S("Так кто", full=full("i_kurultai", y=0.3, z=0.25), cam=(108, 42, 4300), quote=("So who was right, brother?  —  We were then. Today, you are.", "KUBLAI AND ARIQ BÖKE, AS TOLD BY RASHID AL-DIN"))
S("А на", cam=(47, 41.5, 2700), layer="1262", badge="1262", arrows=[("Sarai", "_derbent", -0.12), ("Tabriz", "_derbent", 0.15)], marks=[X("_derbent")])
S("Монголы убивали", cam=(47, 41.5, 2700), marks=[X("_derbent")], units=[army("golden", (46.6, 44.2), 4), army("ilkhan", (47.4, 40.0), 4)], names_off=True)
S("Единая империя", cam=EURA, layer="PEAK", reveal="1262", badge="1260s", names_off=True)
MOOD("a")
S("Золотая Орда", cam=(58, 49, 5400), layer="1262")
S("Чагатайский улус", cam=(76, 42, 4000))
S("Государство ильханов", cam=(54, 35, 3700), badge="1260s")
S("И земли", cam=(108, 38, 5800), portrait=KUB, badge="1264")
# ================= ХУБИЛАЙ =================
S("Хубилай вырос", hero=KUB + (["GRANDSON OF GENGHIS", "BUILDS A NEW CAPITAL: DADU"],), full=full("i_zhongdu"), cam=CHN)
S("В 1271", cam=CHN, layer="1262", badge="1271", labels=["Dadu"], marks=[PU("Dadu")], stats=[("YUAN DYNASTY", (107.0, 39.0), "y")], names_off=True)
MOOD("b")
S("Но на", cam=SCH, layer="1262", labels=["Lin'an"], names_off=False)
S("Ключом к", cam=(112.2, 32.2, 1300), badge="1268 – 1273", labels=["Xiangyang"], units=[army(M_, (111.9, 33.4), 5), army(M_, (114.3, 32.2), 3, delay=0.5)], stats=[("5 YEARS OF SIEGE", (112.2, 30.2), "y")], names_off=True)
S("Конница против", cam=(112.2, 32.2, 1300), labels=["Xiangyang"], units=[ship(M_, (112.7, 30.8), 6)], names_off=True)
S("А из", cam=(82, 36, 9000), arrows=[("Tabriz", "Xiangyang", -0.12)], labels=["Tabriz", "Xiangyang"], names_off=True)
S("Первый же", full=full("i_xiangyang"), cam=SCH)
S("В 1273", cam=SCH, badge="1273", labels=["Xiangyang", "Lin'an"], arrows=[("Xiangyang", "Lin'an", 0.12)], names_off=True)
S("В 1276", cam=SCH, layer="1262", reveal="1276", reveal_dir="s", badge="1276", labels=["Lin'an"], marks=[PU("Lin'an")], names_off=True)
S("Но верные", cam=SCH, layer="1276", labels=["Lin'an", "Yamen"], arrows=[("Lin'an", "_quanzhou", 0.15), ("_quanzhou", "Yamen", 0.15, 0.8)], names_off=True)
S("Девятнадцатое марта", **B("yamen", 0), cam=(113.2, 22.0, 900), badge="19 MARCH 1279")
S("Монголы отрезали", **B("yamen", 2), cam=(113.2, 22.0, 900))
MOOD("c")
S("Когда всё", full=full("i_yamen"), cam=(113.2, 22.0, 900))
S("И прыгнул", full=full("i_yamen", x=0.35, y=0.6, z=0.35), cam=(113.2, 22.0, 900))
MOOD("a")
S("Впервые весь", cam=CHN, layer="1276", reveal="1279", reveal_dir="s", badge="1279", names_off=True)
S("Посмотрите на", cam=EURA, layer="1279", badge="1279", names_off=False)
S("Около двадцати", cam=EURA, layer="PEAK", badge="1279", names_off=True, stats=[("≈ 24,000,000 KM²", (85.0, 47.0), "y"), ("1/6 OF ALL LAND ON EARTH", (85.0, 41.0), "w")])
S("Больше была", cam=EURA, layer="PEAK", names_off=True, title=("MONGOL EMPIRE", (85.0, 48.0)))
# ================= БОЖЕСТВЕННЫЙ ВЕТЕР =================
MOOD("b")
S("Хубилаю этого", cam=(125, 36, 3200), layer="1279", badge="1274", portrait=KUB)
S("В 1274", cam=JAP, badge="1274", labels=["Hakata"], units=[ship(M_, (128.9, 35.0), 6, to=(129.9, 34.15))], arrows=[("_korea", "Hakata", 0.12)], names_off=True)
S("Самураи выезжали", cam=KYU, labels=["Hakata"], marks=[X("Hakata")], units=[army("japan", (130.75, 33.3), 3), ship(M_, (129.9, 34.2), 5)], names_off=True)
S("Но монголы", full=full("s_kamikaze", x=0.4, z=0.2), cam=KYU)
S("Японцы построили", cam=KYU, badge="1276", labels=["Hakata"], stats=[("20 KM OF STONE WALL", (130.4, 32.8), "y")], marks=[PU("Hakata")], names_off=True)
S("В 1281", cam=(126.0, 33.0, 2200), badge="1281", labels=["Hakata"], arrows=[("_korea", "Hakata", 0.15), ("_yangtze", "_kyushuW", -0.12, 0.5)], units=[ship(M_, (123.4, 31.4), 6, to=(127.6, 32.8))], names_off=True)
S("Стена удержала", cam=KYU, labels=["Hakata"], units=[ship(M_, (129.7, 34.1), 6), army("japan", (130.8, 33.3), 4)], stats=[("ALMOST 2 MONTHS", (130.3, 32.6), "w")], names_off=True)
MOOD("c")
S("А в", full=full("i_kamikaze"), cam=JAP, badge="AUGUST 1281", fbadge=True)
S("Японцы назвали", full=full("s_kamikaze"), cam=JAP, cap="KAMIKAZE · “DIVINE WIND”")
MOOD("b")
S("Во Вьетнаме", cam=VIE, layer="1279", badge="1285 – 1288", units=[army(M_, (107.6, 23.0), 4, to=(106.3, 21.7))])
S("В 1288", cam=(106.8, 21.0, 650), badge="1288", labels=["Bach Dang"], marks=[PU("Bach Dang")], units=[ship(M_, (107.4, 20.55), 4)], names_off=True)
S("В прилив", full=full("i_bachdang"), cam=VIE)
S("Не вышло", cam=(114, 6, 6600), layer="1279", badge="1293", arrows=[("_quanzhou", "_java", 0.12)], units=[ship(M_, (113.0, 6.0), 4, to=(111.8, -4.2))], marks=[X("_java")], names_off=True)
MOOD("c")
S("А потом", hero=KUB + (["LOSES HIS WIFE, CHABI", "LOSES HIS HEIR, ZHENJIN"],), full=full("i_kamikaze"), cam=CHN)
S("Он стал", cam=CHN, layer="1279", badge="1294", portrait=KUB, labels=["Dadu"], names_off=True)
# ================= МИР НА ДОРОГАХ =================
MOOD("a")
S("Но у", full=full("i_silkroad", x=0.3, z=0.15), cam=EURA)
S("Впервые почти", cam=EURA, layer="PEAK", badge="≈ 1300", labels=["Caffa", "Sarai", "Samarkand", "Dadu"], route=["Caffa", "Sarai", "Gurganj", "Samarkand", "Kashgar", "_dunhuang", "_lanzhou", "Dadu"], names_off=True)
S("Говорили, что", full=full("i_silkroad", x=0.5, z=0.15), cam=EURA)
S("С особой", full=full("i_silkroad", x=0.68, y=0.5, z=0.5), cam=EURA)
S("Из Венеции", cam=(63, 41, 13600), layer="1279", badge="1271 – 1275", labels=["Venice", "Dadu"], route=["Venice", "_sicilyS", "_acre", "Tabriz", "_hormuz", "_balkh", "Kashgar", "_dunhuang", "_lanzhou", "Dadu"], names_off=True)
S("Он прожил", hero=MAR + (["17 YEARS WITH KUBLAI", "PAPER MONEY · COAL · HUGE CITIES"],), full=full("i_silkroad"), cam=EURA)
S("Дома ему", cam=(12.4, 44.8, 1500), layer="1279", badge="1324", labels=["Venice"], portrait=MAR, names_off=True)
S("Я не", full=full("i_silkroad", x=0.8, z=0.25), cam=EURA, quote=("I have not told half of what I saw.", "ATTRIBUTED TO MARCO POLO"))
S("На запад", cam=EURA, layer="PEAK", badge="≈ 1300", stats=[("SILK", (103.0, 40.5), "y"), ("PORCELAIN", (78.0, 46.0), "y"), ("GUNPOWDER", (54.0, 41.0), "y")], arrows=[("Dadu", "Caffa", 0.12)], names_off=True)
MOOD("c")
S("А потом", cam=EURA, layer="PEAK", badge="1340s", marks=[PU("_semir")], arrows=[("_semir", "Caffa", 0.12)], names_off=True)
# ================= ЧЁРНАЯ СМЕРТЬ =================
S("В 1346", cam=(35.0, 45.6, 1000), layer="1335", badge="1346", labels=["Caffa"], units=[army("golden", (34.4, 45.9), 5, to=(34.7, 45.45)), ship("genoa", (36.0, 44.55), 2)], names_off=True)
S("И вдруг", cam=(35.0, 45.6, 1000), labels=["Caffa"], units=[army("golden", (34.7, 45.45), 5)], marks=[X((34.7, 46.0))], stats=[("THE PLAGUE", (33.6, 46.4), "w")], names_off=True)
S("Один итальянец", full=full("i_caffa"), cam=(35.0, 45.6, 1000))
S("Генуэзцы бежали", cam=(28, 42.5, 3000), badge="1347", labels=["Caffa", "Constantinople"], arrows=[("Caffa", "Constantinople", 0.2)], units=[ship("genoa", (34.3, 43.9), 3, to=(30.2, 42.0), left=True)], names_off=True)
S("Константинополь. Сицилия", cam=(16, 49.4, 7900), badge="1347 – 1350", labels=["Constantinople", "Messina", "Genoa", "Bergen"], arrows=[("Constantinople", "_aegean", 0.1), ("_aegean", "Messina", 0.2, 0.4), ("Messina", "Genoa", 0.2, 1.0), ("Genoa", "Paris", 0.15, 1.7), ("Paris", "Bergen", 0.15, 2.4)], names_off=True)
S("Европа потеряла", cam=(16, 49.4, 7900), stats=[("AT LEAST 1 IN 3 DEAD", (14.0, 50.0), "w")], names_off=True)
S("Дороги, которые", cam=EURA, layer="PEAK", badge="1340s", labels=["Dadu", "Caffa"], route=["Dadu", "_lanzhou", "_dunhuang", "Kashgar", "Samarkand", "Gurganj", "Sarai", "Caffa"], names_off=True)
# ================= ПОЧЕМУ ОНА ИСЧЕЗЛА =================
S("Монгольские державы", cam=EURA, layer="1279", badge="1300s", names_off=False)
S("В Персии", cam=(54, 35, 3700), layer="1279", reveal="1335", badge="1335", names_off=True, stats=[("ABU SAID † NO HEIR", (54.0, 33.0), "w")])
S("В Китае", cam=CHN, layer="1335", badge="1340s", names_off=False, stats=[("INFLATION · FAMINE · FLOODS", (112.0, 27.2), "w")])
MOOD("b")
S("Крестьяне повязали", cam=CHN, badge="1351", units=[fire((115.8, 32.8), 3), fire((112.0, 31.0), 2, 0.5), fire((119.5, 32.5), 2, 1.0)], stats=[("RED TURBAN REBELLION", (112.0, 27.2), "w")], names_off=True)
S("Их возглавил", hero=ZHU + (["ORPHAN", "BEGGAR MONK", "FUTURE EMPEROR"],), full=full("i_zhongdu"), cam=CHN)
S("В 1368", cam=(111, 37.5, 5000), layer="1335", badge="1368", labels=["Dadu"], arrows=[("_nanjing", "Dadu", 0.12), ("Dadu", "_steppeN", 0.15, 1.6)], names_off=True)
S("Монголы вернулись", cam=(108, 38, 5400), layer="1335", reveal="1368", badge="1368", names_off=True)
S("В Средней", cam=(62, 39, 4600), layer="1368", reveal="1394", reveal_dir="w", badge="1370 – 1394", portrait=TIM, names_off=True)
S("В 1395", cam=(55, 43, 4300), layer="1394", badge="1395", labels=["Sarai", "Samarkand"], arrows=[("_caucS", "_derbent", 0.1), ("_derbent", "Sarai", 0.15, 0.8)], units=[fire("Sarai", 3, 1.8)], names_off=True)
S("После этого", cam=(48, 49.5, 3700), layer="1394", reveal="1450", badge="≈ 1450", names_off=True, regions=[("CRIMEA", "", (33.6, 46.7)), ("GREAT HORDE", "", (45.0, 50.6)), ("ASTRAKHAN", "", (46.6, 46.4)), ("KAZAN", "", (49.6, 55.4)), ("UZBEK KHANATE", "", (60.5, 49.5))])
MOOD("a")
S("Так почему", cam=EURA, layer="PEAK", badge="1279", names_off=True, title=("WHY DID IT DISAPPEAR?", (85.0, 47.0)))
S("Каждый внук", cam=EURA, layer="1279", badge="1279", names_off=False)
# ================= НАСЛЕДИЕ =================
S("Но имя", hero=CHI + (["HIS NAME OPENS THE WAY TO THE THRONE"],), full=full("i_kurultai"), cam=STEP)
S("В 1526", cam=IND, layer="1526", badge="1526", labels=["Kabul", "Delhi"], arrows=[("Kabul", "Delhi", 0.15)], portrait=BAB)
S("Они построят", cam=IND, layer="1700", badge="1632 – 1857", labels=["Agra"], marks=[PU("Agra")])
S("В 2003", cam=EURA, layer="PEAK", badge="2003", names_off=True, stats=[("A SHARED GENETIC TRACE", (85.0, 47.0), "y"), ("NOT PROVEN", (85.0, 41.0), "w")])
S("Сегодня в", cam=STEP, layer="1994", badge="TODAY", labels=["Ulaanbaatar"], stats=[("≈ 3.5 MILLION PEOPLE", (103.5, 44.6), "y")])
S("Посреди степи", full=full("i_statue"), cam=STEP)
S("Для одних", hero=CHI + (["FATHER OF A NATION", "OR DESTROYER OF WORLDS?"],), full=full("i_statue"), cam=STEP)
S("Он погубил", cam=EURA, layer="PEAK", badge="1206 – 1368", names_off=True, route=["Dadu", "_lanzhou", "_dunhuang", "Kashgar", "Samarkand", "Gurganj", "Sarai", "Caffa"])
S("Мальчик, у", full=full("i_steppe", x=0.2, y=0.5, z=0.3), cam=STEP)
S("Напиши в", hero=CHI + (["GENIUS OR MONSTER?"],), full=full("i_kurultai"), cam=STEP)
S("И подпишись", cam=EURA, layer="PEAK", names_off=True, badge="1162 – 1368", title=("THE MONGOLS", (85.0, 48.0)))


assert len(SC) == len(LINES), "сцен %d, фраз %d" % (len(SC), len(LINES))
SCENES = [kw for _, kw in SC]
