"""Время плашек в конце видео — считается по озвучке (две последние фразы)."""
import json
import pathlib

_t = json.loads((pathlib.Path(__file__).resolve().parent.parent / "build/voice/times.json").read_text())
T_COM0, T_COM1 = _t[-2][0] + 2.0, _t[-2][1] - 0.05  # «Кто был величайшим султаном…»
T_SUB = _t[-1][0] + 0.1                             # «Если было интересно, ставьте лайк…»
T_LIKE, T_SUBC, T_BELL = T_SUB + 1.6, T_SUB + 2.6, T_SUB + 3.8  # клики курсора
