# -*- coding: utf-8 -*-
"""REPRO: supervise() перезапускает умершего наблюдателя с start_at_end=True
(wurm_chat_gui.py:5276-5284) — новый LogWatcher позиционируется В КОНЕЦ
файла. Сообщения, записанные между смертью потока и перезапуском, молча
теряются: ни в чате, ни в уведомлениях, ни в журнале срабатываний.

Стенд воспроизводит контракт перезапуска на чистых LogWatcher (без GUI):
  1) watcher №1 прочитал строку A (offset в конце);
  2) watcher №1 «умер»; строка B дописана в файл;
  3) перезапуск как в supervise(): watcher №2 с start_at_end=True
     -> пропускает файл до конца -> B выпадает навсегда;
  4) строка C после перезапуска читается нормально.

Семантика стенда: FAIL = баг есть (потеря сообщения подтверждена)."""
import os
import sys
import time
import datetime
import tempfile
import queue

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

tmp = tempfile.mkdtemp(prefix="wurm_repro_supervise_")
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
event_path = os.path.join(tmp, f"_Event.{month}.txt")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


def write_lines(path, lines):
    with open(path, "ab") as f:
        f.write("".join(lines).encode("utf-8"))


def drain(q):
    out = []
    while not q.empty():
        out.append(q.get())
    return [e for e in out if e[0] == "line"]


write_lines(event_path, ["[10:00:01] <A> before crash\n"])
stop = m.threading.Event()

# watcher №1 работает, прочитал стартовую строку
q1 = queue.Queue()
w1 = m.LogWatcher(tmp, q1, stop, client_idx=0, start_at_end=True)
w1._scan_once()
write_lines(event_path, ["[10:00:02] <B> while watcher dead\n"])
w1._scan_once()
got_b = drain(q1)
check("строка B прочитана до «смерти» наблюдателя", len(got_b) == 1)

# «смерть» потока: строка C дописана ПОСЛЕ последнего скана мёртвого watcher
write_lines(event_path, ["[10:00:03] <C> lost while down\n"])

# перезапуск ровно как в supervise(): состояние умершего потока передаётся новому
q2 = queue.Queue()
w2 = m.LogWatcher(tmp, q2, stop, client_idx=0,
                  resume={"offsets": w1.offsets, "pending": w1.pending,
                          "mtimes": w1.mtimes, "tails": w1.tails,
                          "seen": w1.seen, "rescan": w1.rescan,
                          "start_hashes": w1.start_hashes,
                          "started_at": getattr(w1, "started_at", None),
                          "start_offsets": getattr(w1, "start_offsets", None)})
w2._scan_once()
resurrected = drain(q2)
print(f"  >>> после перезапуска наблюдатель отдал: {[e[3] for e in resurrected]}")
check("перезапуск не потерял сообщения (C доставлена)",
      any("lost while down" in e[3] for e in resurrected))

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
