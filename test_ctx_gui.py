# -*- coding: utf-8 -*-
"""Дымовая проверка ПКМ «Ответить» по сообщению: меню должно появляться
одинаково во всех каналах (Freedom, Trade). Гоняет реальный GUI через
поддельный mainloop; переводчик подменён детерминированным — без сети."""
import os
import sys
import json
import time
import datetime
import tempfile
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wurm_chat_gui as m
import tkinter as tk
from tkinter import ttk

tmp = tempfile.mkdtemp(prefix="wurm_ctx_")
logs = os.path.join(tmp, "players", "TestChar", "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")
m.DEFAULTS = dict(m.DEFAULTS, clients=[{"name": "TestChar", "path": logs}],
                  translate=True, no_translate_channels=["Trade"],
                  reply_dst="pt")

# детерминированный «перевод»: любое сообщение — иностранное (en)
m.translate_preserving_names = lambda text, dst="ru": (f"ПЕР:{text} (en)", "en")
m.translate_trade_body = lambda body, dst="ru": (f"ТРЕЙД:{body} (en)", "en")
# детерминированный детект языка (для ответа в каналах «как есть»)
m.translate_auto = lambda text, dst="ru", src=None: (text, "de")

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
trade_path = os.path.join(logs, f"Trade.{month}.txt")
freedom_path = os.path.join(logs, f"Freedom.{month}.txt")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


# tk_popup подменяем ДО запуска GUI: ловим меню, не показывая его
shown_menus = []
_orig_popup = tk.Menu.tk_popup
_orig_release = tk.Menu.grab_release


def fake_popup(self, x, y):
    shown_menus.append(self)


def fake_release(self):
    try:
        _orig_release(self)
    except tk.TclError:
        pass


tk.Menu.tk_popup = fake_popup
tk.Menu.grab_release = fake_release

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


def find_button(root, text):
    for w in walk(root):
        if isinstance(w, ttk.Button) and w.cget("text") == text:
            return w
    return None


def find_text_with(root, needle):
    for w in walk(root):
        if isinstance(w, tk.Text) and needle in w.get("1.0", "end"):
            return w
    return None


def right_click_on(root, txt, needle, tag):
    """Имитация ПКМ по строке с подстрокой needle; True — меню показано."""
    idx = txt.search(needle, "1.0", stopindex="end")
    check("Trade: строка найдена в виджете", bool(idx))
    if not idx:
        return False
    txt.update_idletasks()
    bbox = txt.bbox(idx)
    if not bbox:
        check(f"{tag}: координаты строки видимы", False)
        return False
    x, y = bbox[0] + 3, bbox[1] + 3
    before = len(shown_menus)
    txt.event_generate("<Button-3>", x=x, y=y,
                       rootx=txt.winfo_rootx() + x,
                       rooty=txt.winfo_rooty() + y)
    root.update()
    got = len(shown_menus) > before
    check(f"{tag}: меню по ПКМ показано", got)
    return got


# --- шаги сценария ---
def step_start(root):
    b = find_button(root, "▶ Старт")
    check("кнопка «Старт» найдена", b is not None)
    if b:
        b.invoke()
        root.update()


def step_feed(_root):
    with open(trade_path, "a", encoding="utf-8") as f:
        # Trade выключен из перевода: сообщение пройдёт «как есть»,
        # язык придётся угадывать по кириллице
        f.write("[12:00:01] <Trader> (Cad) WTS редкий меч 20s\n")
    with open(freedom_path, "a", encoding="utf-8") as f:
        f.write("[12:00:02] <Foreigner> hello my friends\n")
    check("строки дописаны в логи Trade и Freedom", True)


def step_wait1(_root):
    time.sleep(0.7)


def step_wait2(_root):
    time.sleep(0.7)


def step_click_freedom(root):
    txt = find_text_with(root, "ПЕР:hello my friends")
    check("Freedom: перевод в виджете", txt is not None)
    if txt is None:
        return
    # «end-1c» исключает служебный последний \n виджета Tk, но сохраняет
    # переводы строк, добавленные самим приложением.
    check("Freedom: после перевода нет пустой строки-разделителя",
          "\n\n" not in txt.get("1.0", "end-1c"))
    if right_click_on(root, txt, "ПЕР:hello my friends", "Freedom"):
        menu = shown_menus[-1]
        check("Freedom: пункт «Ответить»",
              menu.entrycget(0, "label") == "Ответить")
        menu.invoke(0)          # «Ответить» — язык сообщения en
        root.update()
        cfg = json.load(open(m.CONFIG_FILE, encoding="utf-8"))
        check("Freedom: язык ответа en (был pt)",
              cfg.get("reply_dst") == "en")


def step_click_trade(root):
    txt = find_text_with(root, "(Cad) WTS редкий меч 20s")
    check("Trade: сообщение «как есть» в виджете", txt is not None)
    if txt is not None:
        right_click_on(root, txt, "(Cad) WTS редкий меч 20s", "Trade")
        if shown_menus:
            menu = shown_menus[-1]
            check("Trade: пункт «Ответить»",
                  menu.entrycget(0, "label") == "Ответить")
            menu.invoke(0)      # «Ответить» — канал «как есть»: язык по детекту


def step_wait_detect(_root):
    time.sleep(0.6)     # детект языка — в фоновом потоке, дадим ему доехать


def step_check_reply_dst(_root):
    cfg = json.load(open(m.CONFIG_FILE, encoding="utf-8"))
    check("«Ответить» (Trade без перевода) определил язык по детекту (de)",
          cfg.get("reply_dst") == "de")


script = [step_start, step_feed, step_wait1, step_wait2,
          step_click_freedom, step_click_trade, step_wait_detect,
          step_check_reply_dst]
m.run_gui()

failed = [n for n, ok in results if not ok]
if not results:
    print("НИ ОДНОЙ проверки не выполнено — сценарий не отработал")
    sys.exit(1)
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ошибки: {failed}")
sys.exit(1 if failed else 0)
