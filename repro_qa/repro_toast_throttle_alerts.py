# -*- coding: utf-8 -*-
"""РЕГРЕССИЯ: антиспам тостов удалён (решение владельца: «приложение не
про это») — каждое уведомление показывается, сигнальные не теряются.

Стенд: cfg с правилом сигнала (pattern 'alert-trig', канал Event,
notify=True, sound=False) + notify_channels=['Freedom']. Подаём сначала
строку в Freedom (обычный тост), следом — строку с alert-trig в Event
(сигнальный тост). Popen подменён счётчиком.

Ожидание: 2 процесса. FAIL = кто-то вернул дросселирование и сигнал
снова проглатывается."""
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

tmp = tempfile.mkdtemp(prefix="wurm_repro_toast_")
logs = os.path.join(tmp, "players", "TestChar", "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")

json.dump({"clients": [{"name": "TestChar", "path": logs}],
           "translate": False,
           "notify_channels": ["Freedom"],
           "alerts": [{"channels": ["Event"], "pattern": "alert-trig",
                       "enabled": True, "sound": False, "notify": True}]},
          open(m.CONFIG_FILE, "w", encoding="utf-8"))

m.translate_preserving_names = lambda text, dst="ru": (text, "en")
m.translate_trade_body = m.translate_preserving_names

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
freedom_path = os.path.join(logs, f"Freedom.{month}.txt")
event_path = os.path.join(logs, f"_Event.{month}.txt")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


calls = {"ps": 0, "log": []}
real_show = m.show_notification
real_popen = real_show.__globals__["subprocess"].Popen


def traced_show(title, message):
    calls["log"].append((round(time.monotonic(), 2), title))
    return real_show(title, message)


m.show_notification = traced_show


def fake_popen(*a, **kw):
    cmd = a[0] if a else kw.get("args", [])
    if isinstance(cmd, (list, tuple)) and "powershell" in str(cmd[0]).lower():
        calls["ps"] += 1
    class Dummy:
        returncode = 0
        def communicate(self, *_a, **_k):
            return b"", b""
        def wait(self, *_a, **_k):
            return 0
    return Dummy()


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


def wait_for(root, cond, timeout=6.0):
    """Ожидание с прокачкой событий главного цикла: без root.update()
    очередь poll замораживается на время шага."""
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if cond():
            return True
        try:
            root.update()
        except tk.TclError:
            break
        time.sleep(0.05)
    return False


def step_wait_start(_root):
    time.sleep(1.0)   # наблюдатель стартует в конец файла


def step_feed_freedom(root):
    with open(freedom_path, "a", encoding="utf-8") as f:
        f.write("[12:00:01] <B> обычное сообщение в Freedom\n")
    ok = wait_for(root, lambda: calls["ps"] == 1)
    print(f"  >>> обычный тост Freedom: процессов={calls['ps']}")
    check("обычный тост Freedom показан (1 процесс)", ok)


def step_feed_event_signal(root):
    # сигнал прилетает в пределах 4 с после обычного тоста -> антиспам
    m._alert_last_fired.clear()
    with open(event_path, "a", encoding="utf-8") as f:
        f.write("[12:00:02] <A> alert-trig важное событие\n")
    wait_for(root,
             lambda: calls["ps"] >= 2 or len(calls["log"]) >= 3, timeout=4.0)


def step_check(root):
    print(f"  >>> вызовы show_notification: {calls['log']}")
    print(f"  >>> всего процессов уведомлений: {calls['ps']}")
    check("обычный и сигнальный тосты показаны оба "
          "(ожидается 2 процесса; 1 = баг)", calls["ps"] == 2)


script = [step_wait_start, step_feed_freedom, step_feed_event_signal,
          step_check]

m.run_gui.__globals__["subprocess"].Popen = fake_popen
try:
    m.run_gui()
finally:
    m.run_gui.__globals__["subprocess"].Popen = real_popen

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
