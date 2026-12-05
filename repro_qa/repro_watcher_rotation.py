# -*- coding: utf-8 -*-
"""LogWatcher: ротация/перезапись файла, новый файл во время работы,
частичная запись (строка без \\n в конце), PM-файлы. Всё на фальшивых
логах в temp. Ожидание: потерянных/задублированных строк быть не должно."""
import os
import sys
import time
import queue
import tempfile
import datetime
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

tmp = tempfile.mkdtemp(prefix="wurm_repro_watch_")
logs = os.path.join(tmp, "logs")
os.makedirs(logs)
m.DEBUG_FILE = os.path.join(tmp, "dbg.log")

month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
freedom = os.path.join(logs, f"Freedom.{month}.txt")

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


def lines_of(q):
    out = []
    while True:
        try:
            item = q.get_nowait()
        except queue.Empty:
            break
        if item and item[0] == "line":
            out.append(item)
    return out


# --- 1. старт с существующим файлом: старое пропущено, новое прочитано
with open(freedom, "w", encoding="utf-8") as f:
    f.write("[10:00:00] <Old> старое сообщение до запуска\n")
stop = threading.Event()
q = queue.Queue()
w = m.LogWatcher(logs, q, stop, client_idx=0, start_at_end=True)
w.start()
time.sleep(0.4)
with open(freedom, "a", encoding="utf-8") as f:
    f.write("[10:01:00] <New> первое новое\n")
    f.write("[10:01:01] <New> оборванная строка без перевода")
time.sleep(0.6)
got = [it[3] for it in lines_of(q)]
check("старое пропущено, новое прочитано",
      got == ["[10:01:00] <New> первое новое"])
check("оборванный хвост НЕ выведен до перевода строки", len(got) == 1)

# --- 2. оборванная строка дописана переводом строки -> склеилась в сообщение
with open(freedom, "a", encoding="utf-8") as f:
    f.write(" строки\n")
time.sleep(0.6)
got = [it[3] for it in lines_of(q)]
print(f"  >>> факт: {got!r}")
check("хвост дописан в ту же строку — сообщение целиком",
      got == ["[10:01:01] <New> оборванная строка без перевода строки"])

# --- 3. перезапись файла МЕНЬШИМ размером (ротация/обрезка)
with open(freedom, "w", encoding="utf-8") as f:
    f.write("[09:00:00] <Fresh> после ротации\n")
time.sleep(0.6)
got = [it[3] for it in lines_of(q)]
check("после перезаписи файл перечитан с начала", got == ["[09:00:00] <Fresh> после ротации"])

# --- 4. новый PM-файл появился во время работы — читается с начала
pm = os.path.join(logs, f"PM__Buddy.{month}.txt")
with open(pm, "w", encoding="utf-8") as f:
    f.write("[11:00:00] <Buddy> привет в лс\n")
time.sleep(0.6)
got = [(it[2], it[3]) for it in lines_of(q)]
check("новый PM-файл прочитан с начала",
      got == [("PM", "[11:00:00] <Buddy> привет в лс")])

# --- 5. файл перезаписан ТЕМ ЖЕ размером (st_size == offset, mtime сменился)
with open(freedom, "a", encoding="ascii") as f:
    f.write("[09:01:00] <Alpha> tail marker\n")
time.sleep(0.6)
lines_of(q)                    # watcher дошёл до конца файла
total = os.path.getsize(freedom)
prefix = "[09:02:00] <Bravo> rewritten same size "
new_content = prefix + "y" * (total - len(prefix) - 1) + "\n"
assert len(new_content.encode("ascii")) == total
with open(freedom, "w", encoding="ascii", newline="") as f:
    f.write(new_content)
assert os.path.getsize(freedom) == total, "перезапись должна быть строго same-size на диске"
os.utime(freedom, (time.time() + 5, time.time() + 5))  # гарантированно новый mtime
time.sleep(0.6)
got = [it[3] for it in lines_of(q)]
print(f"  >>> факт после same-size перезаписи: {got!r}")
check("перезапись тем же размером замечена (mtime)",
      got == [new_content.strip()])

stop.set()
w.join(timeout=2)
failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
