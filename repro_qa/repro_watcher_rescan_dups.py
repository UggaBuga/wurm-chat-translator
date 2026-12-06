# -*- coding: utf-8 -*-
"""REPRO: same-size rewrite -> LogWatcher сбрасывает offsets в 0 -> история
перечитывается целиком и вылезает в чат как «новая».

LogWatcher._scan_once (wurm_chat_gui.py:1336-1372): размер тот же + mtime
изменился + хвост не совпал (tails) => offsets=0. Следующее чтение отдаёт
ВЕСЬ файл заново — включая строки, которые:
  - существовали до старта наблюдателя (start_at_end их пропустил) — они
    внезапно появляются в чате как свежие сообщения;
  - уже были показаны за сессию — честные дубли;
  - заново матчат сигнальные правила (match_alert_rules) — повторный звук/
    тост/красная вкладка по старым строкам.

Сценарий стенда (файл пишем в bytes, без \r\n-перевода):
  1) файл H1..H3 (история до старта) -> наблюдатель стартует в конец;
  2) дописываем N1 -> скан -> N1 в очереди (показано);
  3) same-size rewrite: H1..H3 + N1' (N1' того же размера, другой текст)
     -> хвост не совпал -> offsets=0;
  4) скан -> в очереди H1..H3 и N1' — история «воскресла».

Семантика стенда: FAIL = баг есть (история перечитана)."""
import os
import sys
import time
import datetime
import tempfile
import queue

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

tmp = tempfile.mkdtemp(prefix="wurm_repro_rescan_")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
event_path = os.path.join(tmp, f"_Event.{month}.txt")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


def write_lines(path, lines):
    with open(path, "wb") as f:
        f.write("".join(lines).encode("utf-8"))


def drain(q):
    out = []
    while not q.empty():
        out.append(q.get())
    return [e for e in out if e[0] == "line"]


hist = ["[10:00:01] <A> history one\n",
        "[10:00:02] <B> history two\n",
        "[10:00:03] <C> history three\n"]
write_lines(event_path, hist)

q = queue.Queue()
stop = m.threading.Event()
w = m.LogWatcher(tmp, q, stop, client_idx=0, start_at_end=True)

time.sleep(0.05)
w._scan_once()
check("на старте история пропущена (очередь пуста)", drain(q) == [])

write_lines(event_path, hist + ["[10:00:04] <D> live message\n"])
time.sleep(0.05)
w._scan_once()
live = drain(q)
print(f"  >>> после live-строки: {[e[3] for e in live]}")
check("live-строка доставлена ровно один раз", len(live) == 1)

# same-size rewrite: история + НОВАЯ live-строка того же байтового размера
target = os.path.getsize(event_path)
rewritten = list(hist) + ["[10:00:04] <D> live changed\n"]
assert sum(len(s.encode("utf-8")) for s in rewritten) == target
write_lines(event_path, rewritten)
time.sleep(0.05)
w._scan_once()
rescan = drain(q)
print(f"  >>> после same-size rewrite: {[e[3] for e in rescan]}")
hist_ghosts = [e for e in rescan if "history" in e[3]]
check("история до старта НЕ воскресает в чате", len(hist_ghosts) == 0)

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
