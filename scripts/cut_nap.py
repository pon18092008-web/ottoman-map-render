"""Вырезает Наполеона (Ж.-Л. Давид) из f_alps.jpg → build/pd/nap_cut.png (RGBA)."""
import pathlib, cv2, numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent
im = Image.open(R / "assets/gen/f_alps.jpg").convert("RGB"); im = im.resize((1500, int(1500 * im.height / im.width)), Image.LANCZOS)
a = np.array(im)[:1300]; s = 1.5
P = lambda l: np.array([(int(x * s), int(y * s)) for x, y in l])
OUT = [(208,88),(300,84),(400,120),(470,165),(462,108),(480,105),(540,155),(600,170),(645,150),(680,150),(770,215),(735,235),(810,265),(840,325),(870,365),(845,400),(790,445),(765,520),(720,575),(735,600),(720,632),(800,640),(860,700),(860,866),(590,866),(480,866),(420,830),(330,740),(250,720),(100,665),(60,720),(55,800),(0,800),(0,740),(30,690),(100,620),(200,585),(235,600),(240,520),(285,500),(262,440),(330,440),(240,380),(240,350),(290,310),(275,240),(250,160),(215,160)]
CORE = [(270,130),(380,150),(470,200),(530,215),(560,250),(600,240),(650,175),(720,215),(680,230),(690,270),(790,290),(820,350),(790,390),(740,430),(720,520),(690,550),(650,600),(620,640),(780,660),(830,720),(820,860),(600,860),(500,800),(430,770),(340,680),(250,650),(260,560),(330,480),(420,380),(360,290),(310,260),(280,200)]
m = np.full(a.shape[:2], cv2.GC_BGD, np.uint8)
cv2.fillPoly(m, [P(OUT)], cv2.GC_PR_FGD); cv2.fillPoly(m, [P(CORE)], cv2.GC_FGD)
b, f = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(a[:, :, ::-1].copy(), m, None, b, f, 6, cv2.GC_INIT_WITH_MASK)
k = ((m == 1) | (m == 3)).astype(np.uint8)
k = cv2.morphologyEx(cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5))), cv2.MORPH_CLOSE, np.ones((9, 9)))
n, lab, st, _ = cv2.connectedComponentsWithStats(k); k = (lab == 1 + st[1:, 4].argmax()).astype(np.float32)
k = np.clip((cv2.GaussianBlur(k, (0, 0), 1.8) - .35) / .5, 0, 1)
Image.fromarray(np.dstack([a, (k * 255).astype(np.uint8)])).save(R / "build/pd/nap_cut.png")
