# -*- coding: utf-8 -*-
"""GUI: новая версия даёт только ссылку, приложение не закрывается."""
import json
import os
import sys
import tempfile
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wurm_chat_gui as m
import tkinter as tk
from tkinter import ttk

work = tempfile.mkdtemp(prefix="wurm_update_link_")
logs = os.path.join(work, "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(work, "config.json")
m.DEBUG_FILE = os.path.join(work, "debug.log")
with open(m.CONFIG_FILE, "w", encoding="utf-8") as f:
    json.dump({"clients": [{"name": "Test", "path": logs}]}, f)

results = []
opened = []
root = None
finished = False
m.check_latest_release = lambda timeout=8: (9, 9, 9)
m.os.startfile = lambda url: opened.append(url)


def check(name, condition):
    results.append((name, bool(condition)))
    print(("  [OK ] " if condition else "  [FAIL] ") + name, flush=True)


def walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from walk(child)


def find_button(widget, text):
    return next((w for w in walk(widget)
                 if isinstance(w, ttk.Button) and w.cget("text") == text), None)


def find_dialog(title):
    return next((w for w in walk(root)
                 if isinstance(w, tk.Toplevel) and w.title() == title), None)


class ImmediateThread:
    """Сетевой запрос теста выполняется синхронно, без фонового Tk."""
    def __init__(self, target=None, daemon=None, **kwargs):
        self.target = target

    def start(self):
        self.target()


def check_updates(settings):
    real_thread = m.threading.Thread
    m.threading.Thread = ImmediateThread
    try:
        find_button(settings, m.tr("btn_check_updates")).invoke()
    finally:
        m.threading.Thread = real_thread


def finish():
    global finished
    finished = True


def timeout():
    check("сценарий завершился без зависания", False)
    for win in list(root.winfo_children()):
        if isinstance(win, tk.Toplevel):
            win.destroy()
    finish()


def open_settings():
    try:
        root.after(100, inspect_settings)
        find_button(root, m.tr("btn_settings")).invoke()
    except Exception:
        traceback.print_exc()
        finish()


def inspect_settings():
    try:
        settings = find_dialog(m.tr("settings_title"))
        check("настройки открылись", settings is not None)
        labels = [str(w.cget("text")) for w in walk(settings)
                  if isinstance(w, (ttk.Label, ttk.Checkbutton))]
        check("опции автоматической установки больше нет",
              not any("скачивать" in s.lower() or "устанавливать" in s.lower()
                      for s in labels))
        check("ручная проверка обновлений осталась",
              find_button(settings, m.tr("btn_check_updates")) is not None)
        check_updates(settings)
        root.after(100, decline_and_remember)
    except Exception:
        traceback.print_exc()
        finish()


def decline_and_remember():
    try:
        win = find_dialog(m.tr("update_ask_title"))
        check("появился диалог новой версии", win is not None)
        text = "\n".join(str(w.cget("text")) for w in walk(win)
                         if isinstance(w, ttk.Label))
        check("предлагается страница, а не установка",
              "Открыть страницу загрузки?" in text
              and "установить" not in text.lower())
        next(w for w in walk(win) if isinstance(w, ttk.Checkbutton)).invoke()
        find_button(win, m.tr("update_no")).invoke()
        root.after(100, after_decline)
    except Exception:
        traceback.print_exc()
        finish()


def after_decline():
    try:
        with open(m.CONFIG_FILE, encoding="utf-8") as f:
            cfg = json.load(f)
        check("«не напоминать» сохранено", cfg.get("update_skipped") == "9.9.9")
        check("отказ не открывает браузер", not opened)
        check("приложение осталось открытым", root.winfo_exists())
        # Ручная проверка обязана показать даже ранее пропущенную версию.
        check_updates(find_dialog(m.tr("settings_title")))
        root.after(100, accept_and_open)
    except Exception:
        traceback.print_exc()
        finish()


def accept_and_open():
    try:
        win = find_dialog(m.tr("update_ask_title"))
        check("ручная проверка игнорирует «не напоминать»", win is not None)
        find_button(win, m.tr("update_yes")).invoke()
        root.after(100, after_accept)
    except Exception:
        traceback.print_exc()
        finish()


def after_accept():
    try:
        check("«Да» открывает страницу релизов", opened == [m.RELEASES_PAGE])
        check("приложение не закрылось", root.winfo_exists())
        find_dialog(m.tr("settings_title")).destroy()
    except Exception:
        traceback.print_exc()
    finally:
        finish()


def fake_mainloop(self):
    self.after(100, open_settings)
    self.after(10000, timeout)
    while not finished:
        try:
            self.update()
        except tk.TclError:
            break
        time.sleep(0.01)
    if self.winfo_exists():
        self.destroy()


real_tk = tk.Tk


def capture_tk(*args, **kwargs):
    global root
    root = real_tk(*args, **kwargs)
    return root


real_tk.mainloop = fake_mainloop
tk.Tk = capture_tk
try:
    m.run_gui()
finally:
    tk.Tk = real_tk

bad = [name for name, ok in results if not ok]
if bad:
    print("ПРОВАЛЕНО:", *bad, sep="\n  - ")
    sys.exit(1)
print(f"Итог: все проверки пройдены ({len(results)})")
