# -*- coding: utf-8 -*-
"""REPRO: журнал срабатываний — tree диалога помнит iid=индекс alert_log
на момент открытия, jump читает ЖИВУЮ deque. Пока записей ≤ 200 всё совпадает,
но deque maxlen=200: 201-е срабатывание выталкивает старейшую запись и ВСЕ
индексы съезжают на 1 — двойной клик по строке N прыгает в запись N+1.
Стенд: 201 правило (trig0..trig200), чётные — Event, нечётные — Trade.
Открываем журнал на 200 записях, затем добиваем 201-ю -> сдвиг -> клик
по строке trig0(Event) фактически прыгает в trig1(Trade)."""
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

tmp = tempfile.mkdtemp(prefix="wurm_repro_alog_")
logs = os.path.join(tmp, "players", "TestChar", "logs")
os.makedirs(logs)
m.CONFIG_FILE = os.path.join(tmp, "cfg.json")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")

N_RULES = 201
rules = [{"channels": ["Event" if i % 2 == 0 else "Trade"],
          "pattern": f"trig{i:03d}",
          "enabled": True, "sound": False, "notify": False}
         for i in range(N_RULES)]
json.dump({"clients": [{"name": "TestChar", "path": logs}],
           "translate": False, "alerts": rules},
          open(m.CONFIG_FILE, "w", encoding="utf-8"))

m.translate_preserving_names = lambda text, dst="ru": (text, "en")
m.translate_trade_body = m.translate_preserving_names

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
event_path = os.path.join(logs, f"_Event.{month}.txt")
trade_path = os.path.join(logs, f"Trade.{month}.txt")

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


def feed(indices):
    # строки идут ПАРАМИ: нечётные — в Trade, чётные — в Event. Один скан
    # отдаёт сначала Trade-файл, потом Event-файл -> порядок в deque
    # известен: [o0..o9, e0..e9, o10..o19, ...]
    with open(trade_path, "a", encoding="utf-8") as f:
        for i in indices:
            if i % 2 == 1:
                f.write(f"[12:00:{i%60:02d}] <B> trig{i:03d} here\n")
    with open(event_path, "a", encoding="utf-8") as f:
        for i in indices:
            if i % 2 == 0:
                f.write(f"[12:00:{i%60:02d}] <A> trig{i:03d} here\n")
    m._alert_last_fired.clear()


def step_wait_start(_root):
    time.sleep(1.0)


def step_fire_200(_root):
    for r in range(20):
        feed(range(r * 10, r * 10 + 10))
        time.sleep(0.75)   # дождаться скана, прежде чем писать следующую партию


def step_wait(_root):
    time.sleep(2.5)


def step_open_log(root):
    btn = None
    for w in walk(root):
        if isinstance(w, ttk.Button) and w.cget("text") == "Срабатывания":
            btn = w
            break
    check("кнопка «Срабатывания» найдена", btn is not None)
    if btn:
        btn.invoke()
        root.update()
    dlg = next((w for w in root.winfo_children()
                if isinstance(w, tk.Toplevel)), None)
    check("журнал открыт", dlg is not None)
    tree = next((w for w in walk(dlg) if isinstance(w, ttk.Treeview)), None)
    kids = tree.get_children() if tree is not None else []
    print(f"  >>> строк в журнале на момент открытия: {len(kids)}")
    check("в журнале 200 строк", tree is not None and len(kids) == 200)
    if len(kids) >= 2:
        v0 = tree.item(kids[0], "values")
        v1 = tree.item(kids[1], "values")
        print(f"  >>> строка 0: {v0!r}")
        print(f"  >>> строка 1: {v1!r}")
        # после 201-го срабатывания deque сдвинется: alert_log[0] станет
        # бывшей записью №1 — двойной клик по строке 0 прыгнет в канал
        # строки 1, а не строки 0
        root._alog_expect = (v0[1], v1[1])
    root._alog = (dlg, tree)


def step_fire_201st(_root):
    feed([200])          # 201-е срабатывание: deque выталкивает trig000
    time.sleep(1.5)


def step_double_click_first(root):
    dlg, tree = root._alog
    if tree is None:
        return
    # кликаем по trig009 (Trade) — последняя запись первого Trade-блока.
    # Доска: [o0..o9, e0..e9, ...]; trig009 на индексе 9. После сдвига
    # alert_log[9] = бывшая запись №10 = trig000 (Event) -> jump в Event
    target = None
    for iid in tree.get_children():
        if "trig009" in tree.item(iid, "values")[2]:
            target = iid
            break
    check("строка trig000 найдена", target is not None)
    if target is None:
        return
    v0 = tree.item(target, "values")
    print(f"  >>> кликаем по строке: {v0!r}")
    root._clicked_channel = v0[1]
    tree.selection_set(target)
    bbox = tree.bbox(target, "time")
    if not bbox:
        tree.update_idletasks()
        bbox = tree.bbox(target, "time")
    if not bbox:
        check("строка видима для клика", False)
        return
    x, y = bbox[0] + 3, bbox[1] + 3
    for _ in range(2):   # двойной клик двумя Button-1
        tree.event_generate("<Button-1>", x=x, y=y,
                            rootx=tree.winfo_rootx() + x,
                            rooty=tree.winfo_rooty() + y)
        root.update()
    time.sleep(0.3)
    root.update()


def step_check_jump(root):
    active = None
    for w in walk(root):
        try:
            if isinstance(w, tk.Label) and w.cget("relief") == "sunken":
                active = w.cget("text")
        except tk.TclError:
            pass
    clicked = getattr(root, "_clicked_channel", None)
    print(f"  >>> двойной клик по строке trig000 (канал {clicked!r}); "
          f"активная вкладка после jump: {active!r}")
    check("jump попал в канал кликнутой строки", active == clicked)


script = [step_wait_start, step_fire_200, step_wait, step_open_log,
          step_fire_201st, step_double_click_first, step_check_jump]
m.run_gui()

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
