# -*- coding: utf-8 -*-
"""REPRO: ПКМ по строке блока «прошлого», выведенного В КОНЕЦ чата,
привязывает «Ответить» не к кликнутому сообщению, а к ПОСЛЕДНЕМУ
сообщению обычной истории (wurm_chat_gui.py:3968-3999 — starts покрывает
только history, render_past_block в entry_starts не пишет).

Стенд: фальшивый лог в temp-папке, переводчик подменён детерминированным.
Сценарий: «прошлое» (ALTE ZEIT, de) в конце, история (hello, en) выше.
ПКМ по строке прошлого -> «Ответить» -> ожидается reply_dst=de,
фактически будет en (язык последней истории-записи)."""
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

tmp = tempfile.mkdtemp(prefix="wurm_repro_past_")
logs = os.path.join(tmp, "players", "TestChar", "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")
m.DEFAULTS = dict(m.DEFAULTS, clients=[{"name": "TestChar", "path": logs}],
                  translate=True, no_translate_channels=[], reply_dst="pt")


def fake_translate(text, dst="ru"):
    lang = "de" if "ALTE" in text else "en"
    return f"ПЕР:{text} ({lang})", lang


m.translate_preserving_names = fake_translate
m.translate_trade_body = fake_translate
m.translate_auto = fake_translate

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
freedom_path = os.path.join(logs, f"Freedom.{month}.txt")

# «прошлое» дописано ДО запуска наблюдателя: файл существует при старте,
# watcher пропустит его до конца — строки станут «прошлым»
with open(freedom_path, "a", encoding="utf-8") as f:
    f.write("[11:00:01] <Alter> ALTE ZEIT eins\n")
    f.write("[11:00:02] <Alter> ALTE ZEIT zwei\n")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


shown_menus = []
_orig_popup = tk.Menu.tk_popup
tk.Menu.tk_popup = lambda self, x, y: shown_menus.append(self)
_orig_release = tk.Menu.grab_release
tk.Menu.grab_release = lambda self: None
# модальные окна в стенде не блокируют шаг сценария: wait_window — заглушка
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
    idx = txt.search(needle, "1.0", stopindex="end")
    check(f"{tag}: строка найдена в виджете", bool(idx))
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


def step_wait_start(_root):
    time.sleep(1.0)   # наблюдатель стартует сам на ~300 мс — дать ему встать


def step_feed_history(_root):
    with open(freedom_path, "a", encoding="utf-8") as f:
        f.write("[12:00:02] <Foreigner> hello my friends\n")
    check("история-строка дописана в лог", True)


def step_wait(root):
    time.sleep(2.0)
    with open(freedom_path, encoding="utf-8") as f:
        data = f.read()
    check("файл лога содержит и прошлое, и историю",
          "ALTE ZEIT" in data and "hello my friends" in data)


def step_dig(root):
    b = find_button(root, "🕑 Прошлое")
    check("кнопка «Прошлое» найдена", b is not None)
    if b:
        b.invoke()
        root.update()
    # диалог модальный: ищем Toplevel, ставим «в конец», жмём «Показать»
    dlg = None
    for w in root.winfo_children():
        if isinstance(w, tk.Toplevel):
            dlg = w
            break
    check("диалог раскопок открылся", dlg is not None)
    if dlg is None:
        return
    picked = False
    for w in walk(dlg):
        if isinstance(w, ttk.Radiobutton) and w.cget("text") == "в конец текущего чата":
            w.invoke()
            picked = True
            break
    check("выбрано «в конец текущего чата»", picked)
    btn = None
    for w in walk(dlg):
        if isinstance(w, ttk.Button) and w.cget("text") == "Показать":
            btn = w
            break
    check("кнопка «Показать» найдена", btn is not None)
    if btn:
        btn.invoke()
        root.update()


def step_wait2(root):
    time.sleep(2.0)
    for w in walk(root):
        if isinstance(w, tk.Text):
            content = w.get("1.0", "end")
            if content.strip():
                print(f"  [dbg] виджет Text ({len(content)} симв.):\n"
                      + "\n".join("        | " + ln for ln in
                                  content.splitlines()[:12]))


def step_click_past(root):
    txt = find_text_with(root, "ПЕР:ALTE ZEIT zwei")
    check("прошлая строка в виджете", txt is not None)
    if txt is None:
        return
    if right_click_on(root, txt, "ПЕР:ALTE ZEIT zwei", "past"):
        menu = shown_menus[-1]
        check("пункт меню — «Ответить»",
              menu.entrycget(0, "label") == "Ответить")
        menu.invoke(0)          # «Ответить» — язык кликнутого сообщения
        root.update()


def step_check(_root):
    cfg = json.load(open(m.CONFIG_FILE, encoding="utf-8"))
    # кликнули по прошлому сообщению на немецком -> ждём de
    check("reply_dst == 'de' (язык кликнутого ПРОШЛОГО сообщения)",
          cfg.get("reply_dst") == "de")
    print(f"  >>> фактический reply_dst={cfg.get('reply_dst')!r} "
          f"(было 'pt'; история-строка — en, прошлое — de)")


script = [step_wait_start, step_feed_history, step_wait, step_dig, step_wait2,
          step_click_past, step_check]
m.run_gui()

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
print(f"(лог отладки: {m.DEBUG_FILE})")
sys.exit(1 if failed else 0)
