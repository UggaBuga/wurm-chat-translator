# -*- coding: utf-8 -*-
"""РЕГРЕССИЯ: «Ответить» по сообщению из канала «как есть» НЕ должно
блокировать GUI-поток. Детект языка идёт в фоне (сеть может думать
до ~12 с), окно обязано оставаться живым, язык ответа применяется,
как только детект готов.

Здесь translate_auto подменён на sleep(2): invoke(«Ответить») должен
вернуться мгновенно, а reply_dst смениться на 'de' после ~2 с.
Стенд: фальшивый лог в temp, канал Trade выключен из перевода."""
import os
import sys
import json
import time
import datetime
import tempfile
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m
import tkinter as tk
from tkinter import ttk

tmp = tempfile.mkdtemp(prefix="wurm_repro_freeze_")
logs = os.path.join(tmp, "players", "TestChar", "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")
m.DEFAULTS = dict(m.DEFAULTS, clients=[{"name": "TestChar", "path": logs}],
                  translate=True, no_translate_channels=["Trade"],
                  reply_dst="pt")

m.translate_preserving_names = lambda text, dst="ru": (f"ПЕР:{text} (en)", "en")
m.translate_trade_body = m.translate_preserving_names


def slow_detect(text, dst="ru", src=None):
    time.sleep(2.0)                 # имитация сетевого запроса
    return text, "de"


m.translate_auto = slow_detect

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
trade_path = os.path.join(logs, f"Trade.{month}.txt")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


shown_menus = []
tk.Menu.tk_popup = lambda self, x, y: shown_menus.append(self)
tk.Menu.grab_release = lambda self: None

script = []


def fake_mainloop(self):
    def step():
        try:
            fn = script.pop(0)
        except IndexError:
            self.destroy()
            return
        try:
            fn(self)
        except Exception:
            traceback.print_exc()
            self.destroy()
            return
        self.after(120, step)
    self.after(120, step)
    while script and self.winfo_exists():
        try:
            self.update()
        except tk.TclError:
            break
        time.sleep(0.02)


tk.Tk.mainloop = fake_mainloop


def walk(w):
    yield w
    for c in w.winfo_children():
        yield from walk(c)


def step_wait_start(_root):
    time.sleep(1.0)


def step_feed(_root):
    with open(trade_path, "a", encoding="utf-8") as f:
        f.write("[12:00:01] <Trader> plain trade message\n")


def step_wait(_root):
    time.sleep(1.5)


def step_click(root):
    txt = None
    for w in walk(root):
        if isinstance(w, tk.Text) and "plain trade message" in w.get("1.0", "end"):
            txt = w
            break
    check("сообщение «как есть» в виджете", txt is not None)
    if txt is None:
        return
    idx = txt.search("plain trade message", "1.0", stopindex="end")
    txt.update_idletasks()
    bbox = txt.bbox(idx)
    x, y = bbox[0] + 3, bbox[1] + 3
    txt.event_generate("<Button-3>", x=x, y=y,
                       rootx=txt.winfo_rootx() + x,
                       rooty=txt.winfo_rooty() + y)
    root.update()
    check("меню по ПКМ показано", len(shown_menus) > 0)
    if not shown_menus:
        return
    t0 = time.monotonic()
    shown_menus[-1].invoke(0)       # «Ответить» — src=None -> фоновый детект
    dt = time.monotonic() - t0
    print(f"  >>> invoke(«Ответить») занял {dt:.2f} с "
          f"(детект-заглушка спит 2 с)")
    check("GUI-поток НЕ заблокирован (возврат мгновенный)", dt < 0.5)


def step_wait_detect(_root):
    time.sleep(2.5)                 # фоновый детект (2 с) должен успеть


def step_check_cfg(_root):
    cfg = json.load(open(m.CONFIG_FILE, encoding="utf-8"))
    check("reply_dst переключился на 'de' после детекта",
          cfg.get("reply_dst") == "de")


script = [step_wait_start, step_feed, step_wait, step_click,
          step_wait_detect, step_check_cfg]
m.run_gui()

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
