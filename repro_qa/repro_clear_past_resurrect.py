# -*- coding: utf-8 -*-
"""REPRO: «Очистить всё» не очищает блок «прошлого» — он воскресает
при первой же перерисовке (clear_all, строка 4586, не трогает dict past;
rebuild_channel 4799-4808 рисует блок заново). Триггер перерисовки —
любое переключение «Оригинал». Стенд: фальшивый лог в temp."""
import os
import sys
import time
import datetime
import tempfile
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m
import tkinter as tk
from tkinter import ttk

tmp = tempfile.mkdtemp(prefix="wurm_repro_clear_")
logs = os.path.join(tmp, "players", "TestChar", "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")
m.DEFAULTS = dict(m.DEFAULTS, clients=[{"name": "TestChar", "path": logs}],
                  translate=True, no_translate_channels=[])

m.translate_preserving_names = lambda text, dst="ru": (f"ПЕР:{text}", "en")
m.translate_trade_body = m.translate_preserving_names

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
freedom_path = os.path.join(logs, f"Freedom.{month}.txt")

# «прошлое» — в файле до запуска наблюдателя
with open(freedom_path, "a", encoding="utf-8") as f:
    f.write("[11:00:01] <Alter> ALTE ZEIT eins\n")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


tk.Toplevel.wait_window = lambda self, win=None: None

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


def find_widget(root, cls, text=None):
    for w in walk(root):
        if isinstance(w, cls) and (text is None or w.cget("text") == text):
            return w
    return None


def freedom_text(root):
    for w in walk(root):
        if isinstance(w, tk.Text) and "GL-Freedom" in str(w.cget("width")):
            return w
    return None


def step_wait_start(_root):
    time.sleep(1.0)


def step_feed(_root):
    with open(freedom_path, "a", encoding="utf-8") as f:
        f.write("[12:00:02] <Foreigner> hello my friends\n")


def step_wait(_root):
    time.sleep(1.5)


def step_dig(root):
    b = find_widget(root, ttk.Button, "🕑 Прошлое")
    check("кнопка «Прошлое» найдена", b is not None)
    if b:
        b.invoke()
        root.update()
    dlg = next((w for w in root.winfo_children()
                if isinstance(w, tk.Toplevel)), None)
    if dlg is not None:
        btn = None
        for w in walk(dlg):
            if isinstance(w, ttk.Button) and w.cget("text") == "Показать":
                btn = w
        if btn:
            btn.invoke()
            root.update()


def step_wait2(_root):
    time.sleep(1.5)


def freedom_widget(root):
    # виджет, в котором появился текст прошлого
    for w in walk(root):
        if isinstance(w, tk.Text) and "ПЕР:ALTE ZEIT eins" in w.get("1.0", "end"):
            return w
    return None


def step_check_past_shown(root):
    check("блок «прошлого» показан в чате", freedom_widget(root) is not None)


def step_clear(root):
    b = find_widget(root, ttk.Button, "Очистить всё")
    check("кнопка «Очистить всё» найдена", b is not None)
    if b:
        b.invoke()
        root.update()
    w = freedom_widget(root)
    txt = w.get("1.0", "end") if w is not None else ""
    check("после «Очистить всё» прошлое исчезло из виджета",
          w is None or "ПЕР:ALTE ZEIT eins" not in txt)


def step_toggle_orig(root):
    # любая перерисовка: rebuild_channel возвращает блок «прошлого»
    cb = None
    for w in walk(root):
        if isinstance(w, ttk.Checkbutton) and w.cget("text") == "Оригинал":
            cb = w
            break
    check("галочка «Оригинал» найдена", cb is not None)
    if cb:
        cb.invoke()
        root.update()
    w = freedom_widget(root)
    check("после перерисовки прошлое НЕ воскресло (ожидание — исчезло навсегда)",
          w is None)


script = [step_wait_start, step_feed, step_wait, step_dig, step_wait2,
          step_check_past_shown, step_clear, step_toggle_orig]
m.run_gui()

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
