# -*- coding: utf-8 -*-
"""REPRO: гонка фонового детекта языка «Ответить» (wurm_chat_gui.py:4025-4043,
обработка в poll:5266-5275). Сценарий: ПКМ «Ответить» по сообщению с
неизвестным языком (канал «как есть») запускает фоновый детект; не дожидаясь
ответа, пользователь кликает «Ответить» по ДРУГОМУ сообщению с известным
языком — reply_dst ставится сразу. Когда детект доезжает, poll БЕЗУСЛОВНО
перезаписывает reply_dst — последний явный выбор пользователя затёрт.
Ожидание: reply_dst остаётся языком последнего клика ('fr').
Факт: будет 'de' (результат устаревшего детекта)."""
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

tmp = tempfile.mkdtemp(prefix="wurm_repro_race_")
logs = os.path.join(tmp, "players", "TestChar", "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")
m.DEFAULTS = dict(m.DEFAULTS, clients=[{"name": "TestChar", "path": logs}],
                  translate=True, no_translate_channels=["Trade"],
                  reply_dst="pt")

m.translate_preserving_names = lambda text, dst="ru": (f"ПЕР:{text} (fr)", "fr")
m.translate_trade_body = m.translate_preserving_names


def slow_detect(text, dst="ru", src=None):
    time.sleep(1.5)                 # «сеть думает»
    return text, "de"


m.translate_auto = slow_detect

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
trade_path = os.path.join(logs, f"Trade.{month}.txt")
freedom_path = os.path.join(logs, f"Freedom.{month}.txt")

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


def right_click_and_reply(root, needle):
    txt = next((w for w in walk(root)
                if isinstance(w, tk.Text) and needle in w.get("1.0", "end")),
               None)
    if txt is None:
        return False
    idx = txt.search(needle, "1.0", stopindex="end")
    txt.update_idletasks()
    bbox = txt.bbox(idx)
    x, y = bbox[0] + 3, bbox[1] + 3
    before = len(shown_menus)
    txt.event_generate("<Button-3>", x=x, y=y,
                       rootx=txt.winfo_rootx() + x,
                       rooty=txt.winfo_rooty() + y)
    root.update()
    if len(shown_menus) == before:
        return False
    shown_menus[-1].invoke(0)       # «Ответить»
    root.update()
    return True


def step_wait_start(_root):
    time.sleep(1.0)


def step_feed(_root):
    with open(trade_path, "a", encoding="utf-8") as f:
        f.write("[12:00:01] <Foreigner> moin moin\n")      # «как есть», src=None
    with open(freedom_path, "a", encoding="utf-8") as f:
        f.write("[12:00:02] <Franco> bonjour mes amis\n")  # переведено, src=fr


def step_wait(_root):
    time.sleep(1.5)


def step_click_trade(root):
    check("ПКМ «Ответить» по сообщению «как есть» (запуск фонового детекта)",
          right_click_and_reply(root, "moin moin"))


def step_click_freedom_fast(root):
    # сразу, до ответа детекта: известный язык fr ставится синхронно
    check("ПКМ «Ответить» по сообщению с известным языком (fr)",
          right_click_and_reply(root, "ПЕР:bonjour mes amis"))


def step_wait_detect(_root):
    time.sleep(2.5)   # детект (1.5 с) успевает доехать и примениться в poll


def step_check(_root):
    cfg = json.load(open(m.CONFIG_FILE, encoding="utf-8"))
    print(f"  >>> reply_dst={cfg.get('reply_dst')!r} (последний клик — fr; "
          f"детект по первому клику вернул de)")
    check("reply_dst == 'fr' (последний выбор пользователя)",
          cfg.get("reply_dst") == "fr")


script = [step_wait_start, step_feed, step_wait, step_click_trade,
          step_click_freedom_fast, step_wait_detect, step_check]
m.run_gui()

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
