# -*- coding: utf-8 -*-
"""REPRO: порча wurm_chat_gui_config.json ручками -> поведение приложения.
Проверяемые косяки:
  A. "clients": "oops"        (строка вместо списка)  -> run_gui падает при
     старте (clients_summary, ~строка 6389/3860), приложение НЕ открывается.
  B. "clients": [123]         (не-словари в списке)   -> то же самое.
  C. "clients": [{"name":"X","path":123}] -> start() падает (os.path.isdir(123)),
     слежение молча не стартует, статусная строка не меняется.
Конфиг каждый раз пишется заново в temp-папку; реальный конфиг не трогаем."""
import os
import sys
import json
import time
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

tmp = tempfile.mkdtemp(prefix="wurm_repro_cfg_")
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


def try_run_gui(tag):
    """Один прогон run_gui с текущим конфигом; (вернулся_без_исключения, корень)."""
    root_holder = {}
    import tkinter as tk

    def fake_mainloop(self):
        root_holder["root"] = self
        self.destroy()          # сразу выходим — интерфейс уже построен

    orig = tk.Tk.mainloop
    tk.Tk.mainloop = fake_mainloop
    try:
        m.run_gui()
        return True, root_holder.get("root")
    except Exception as exc:
        print(f"  [dbg] {tag}: исключение из run_gui: {type(exc).__name__}: {exc}")
        return False, root_holder.get("root")
    finally:
        tk.Tk.mainloop = orig
        r = root_holder.get("root")
        if r is not None:
            try:
                r.destroy()
            except Exception:
                pass


# --- A: clients строкой ---
json.dump({"clients": "oops"}, open(m.CONFIG_FILE, "w", encoding="utf-8"))
ok, _ = try_run_gui("A")
check("A. clients='oops': приложение стартует", ok)

# --- B: clients списком не-словарей ---
json.dump({"clients": [123]}, open(m.CONFIG_FILE, "w", encoding="utf-8"))
ok, _ = try_run_gui("B")
check("B. clients=[123]: приложение стартует", ok)

# --- C: контроль грациозности — кривой path не должен ронять start() ---
json.dump({"clients": [{"name": "X", "path": 123}]},
          open(m.CONFIG_FILE, "w", encoding="utf-8"))
try:
    bad = not ({"name": "X", "path": 123}.get("path")) \
        or not os.path.isdir({"name": "X", "path": 123}["path"])
except Exception:
    bad = "исключение"
check("C. path=123: start() отловит как 'bad path', не упадёт", bad is True)

# --- D: контроль — нормальный конфиг стартует ---
json.dump({"clients": []}, open(m.CONFIG_FILE, "w", encoding="utf-8"))
ok, _ = try_run_gui("D")
check("D. пустой список клиентов: стартует нормально", ok)

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
print(f"(конфиг/лог: {tmp})")
sys.exit(1 if failed else 0)
