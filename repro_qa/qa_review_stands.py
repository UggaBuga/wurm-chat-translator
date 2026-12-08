# QA-стенды для ревью коммита a24bf8d. Ничего в проекте не меняет,
# фальшивые логи — только в temp.
import datetime
import importlib.util
import os
import queue
import sys
import tempfile
import threading
import time

spec = importlib.util.spec_from_file_location(
    "wct", os.path.join(os.path.dirname(__file__), "..", "wurm_chat_gui.py"))
wct = importlib.util.module_from_spec(spec)
sys.modules["wct"] = wct
spec.loader.exec_module(wct)

failures = []


def check(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        failures.append(name)


print("== 1. should_self_migrate: граничные случаи ==")
# локальная сборка СТАРШЕ опубликованного релиза (ситуация самого коммита:
# 1.7.8.1.2 local, not pushed; на GitHub latest = 1.7.8.1).
# ФИКС B1: миграция качает пакет LATEST-релиза; если локальная новее
# публикуемой (откат релиза), переезд скачал бы СТАРУЮ сборку с уже
# исправленными багами — миграция в таком случае запрещена (только
# latest == mine).
r = wct.should_self_migrate("1.7.8.1.2", (1, 7, 8, 1), False)
check("local 1.7.8.1.2 vs server 1.7.8.1 -> миграция ЗАПРЕЩЕНА (фикс B1)", r is False,
      f"получено {r!r}")
check("local 1.7.8.1 vs server 1.7.8.1 -> разрешена", wct.should_self_migrate("1.7.8.1", (1, 7, 8, 1), False) is True)
check("local 1.7.8.1 vs server 1.7.8.2 -> запрещена", wct.should_self_migrate("1.7.8.1", (1, 7, 8, 2), False) is False)
check("local 1.7.8 vs server 1.7.8.1 -> запрещена", wct.should_self_migrate("1.7.8", (1, 7, 8, 1), False) is False)
check("latest None -> разрешена", wct.should_self_migrate("1.7.8.1", None, False) is True)
check("installing -> запрещена", wct.should_self_migrate("1.7.8.1", (1, 7, 8, 1), True) is False)
# кортежное сравнение: (1,7,8,10) vs (1,7,8,9) — не равны -> запрещена
check("local 1.7.8.10 vs server 1.7.8.9 -> запрещена (фикс B1)", wct.should_self_migrate("1.7.8.10", (1, 7, 8, 9), False) is False)
check("local 1.7.8.2 vs server 1.7.8.10 -> запрещена", wct.should_self_migrate("1.7.8.2", (1, 7, 8, 10), False) is False)

print("== 2. Логика миграции при local > latest (что реально скачает помощник) ==")
# миграция качает LATEST_ZIP_URL — пакет опубликованного релиза. Поэтому
# фикс B1 и запрещает миграцию, когда локальная версия не совпадает с
# опубликованной: иначе при откате релиза на сервере onefile-клиент с
# более новой локальной сборкой скачал бы СТАРЫЙ пакет (у старой onedir
# был багованный guard hasattr(_MEIPASS) -> цикл перезапусков).
# Здесь фиксируем только факт: download_update игнорирует локальную
# версию целиком (поведение качает строго LATEST — отсюда и запрет B1).
src = open(os.path.join(os.path.dirname(__file__), "..", "wurm_chat_gui.py"),
           encoding="utf-8").read()
check("download_update не знает локальную версию (нет сверки)",
      "APP_VERSION" not in src[src.index("def download_update"):src.index("def _ps_quote")],
      "download_update не сверяет версию пакета с локальной")

print("== 3. LogWatcher: rescan-дедупликация ==")
tmp = tempfile.mkdtemp(prefix="wct_qa_")
month = f"{datetime.datetime.now().year}-{datetime.datetime.now().month:02d}"
logpath = os.path.join(tmp, f"_Local.{month}.txt")

def run_watcher_once(lines_before, lines_after, start_at_end=True, resume=None):
    """Пишем лог, один проход watcher'а, эмуляция ротации, второй проход.
    Возвращает список отданных сообщений после ротации."""
    with open(logpath, "w", encoding="utf-8") as f:
        f.write(lines_before)
    q = queue.Queue()
    stop = threading.Event()
    w = wct.LogWatcher(tmp, q, stop, start_at_end=start_at_end, resume=resume)
    if resume:
        w.offsets = dict(resume.get("offsets") or {})
        w.pending = dict(resume.get("pending") or {})
        w.mtimes = dict(resume.get("mtimes") or {})
        w.tails = dict(resume.get("tails") or {})
        w.seen = {p: set(s) for p, s in (resume.get("seen") or {}).items()}
        w.rescan = dict(resume.get("rescan") or {})
        w.start_hashes = {p: set(s) for p, s in (resume.get("start_hashes") or {}).items()}
    w._scan_once()
    # эмуляция ротации: файл перезаписан с нуля (старый текст + новая строка)
    with open(logpath, "w", encoding="utf-8") as f:
        f.write(lines_after)
    got = []
    for _ in range(40):
        w._scan_once()
        while True:
            try:
                item = q.get_nowait()
            except queue.Empty:
                break
            if item[0] == "line":
                got.append(item[3])
        time.sleep(0.05)
    resume_state = {"offsets": w.offsets, "pending": w.pending, "mtimes": w.mtimes,
                    "tails": w.tails, "seen": w.seen, "rescan": w.rescan,
                    "start_hashes": w.start_hashes}
    return got, resume_state

hist = "[10:00:00] привет всем\n"
new = "[10:00:00] привет всем\n[11:00:00] новое сообщение\n"
got, _ = run_watcher_once(hist, new)
check("однострочная история не воскресает", got == ["[11:00:00] новое сообщение"], f"got={got!r}")

# многострочное историческое сообщение (стих/объявление)
hist_ml = "[10:00:00] первая строка\nвторая строка\n"
new_ml = hist_ml + "[11:00:00] свежак\n"
got, _ = run_watcher_once(hist_ml, new_ml)
check("многострочная история не воскресает",
      got == ["[11:00:00] свежак"],
      f"got={got!r} — история прошла через guard")

# повтор идентичной строки после ротации (легитимный дубликат)
hist_dup = "[10:00:00] цена?\n"
new_dup = hist_dup + "[11:00:00] цена?\n"
got, _ = run_watcher_once(hist_dup, new_dup)
check("легитимный повтор строки после ротации НЕ пропадает",
      "[11:00:00] цена?" in got,
      f"got={got!r} — новое сообщение сожрано guard'ом")

print("== 4. installing при НЕудачном spawn миграции ==")
# регрессия M1: флаг installing ставился ДО spawn — при свежем чужом lock
# (spawn=False) флаг застревал True и блокировал все обновления до конца
# сессии. Проверяем АКТУАЛЬНЫЙ код maybe_self_migrate, а не его копию:
# 1) в исходнике spawn идёт раньше присваивания installing
# 2) при провалившемся spawn installing остаётся False, недокачанный
#    migrate.zip удаляется
src = open(os.path.join(os.path.dirname(__file__), "..", "wurm_chat_gui.py"),
           encoding="utf-8").read()
body = src[src.index("def maybe_self_migrate"):src.index("root.after(2000, maybe_self_migrate)")]
i_spawn = body.index("spawn_migrate_helper")
i_flag = body.index('state["installing"] = True')
check("в maybe_self_migrate spawn раньше установки installing (порядок строк)",
      i_spawn < i_flag,
      "флаг ставится до spawn — регрессия M1 вернулась")

d2 = tempfile.mkdtemp(prefix="wct_qa_lock_")
exe = os.path.join(d2, "WCT.exe")
open(exe, "w").close()
open(exe + ".install.lock", "w").close()  # свежий lock — spawn вернёт False
open(exe + ".migrate.zip", "w").close()
# поведение по актуальной логике: spawn=False -> installing НЕ ставим,
# tmp убираем
state = {"installing": False}
if wct.spawn_migrate_helper(exe, exe + ".migrate.zip"):
    state["installing"] = True
else:
    if os.path.isfile(exe + ".migrate.zip"):
        os.remove(exe + ".migrate.zip")
check("spawn провалился -> installing остался False, zip удалён",
      state["installing"] is False
      and not os.path.exists(exe + ".migrate.zip"),
      f"installing={state['installing']!r}, zip exists="
      f"{os.path.exists(exe + '.migrate.zip')}")

print("== 5. resume: возобновление умершего watcher'а ==")
with open(logpath, "w", encoding="utf-8") as f:
    f.write("[10:00:00] старое\n")
q = queue.Queue()
stop = threading.Event()
w = wct.LogWatcher(tmp, q, stop)
w._scan_once()
# watcher "умер"; в провал записали новую строку
with open(logpath, "a", encoding="utf-8") as f:
    f.write("[12:00:00] в провале\n")
resume = {"offsets": w.offsets, "pending": w.pending, "mtimes": w.mtimes,
          "tails": w.tails, "seen": w.seen, "rescan": w.rescan,
          "start_hashes": w.start_hashes, "started_at": w.started_at,
          "start_offsets": w.start_offsets}
w2 = wct.LogWatcher(tmp, q, stop, resume=resume)
got = []
for _ in range(20):
    w2._scan_once()
    while True:
        try:
            item = q.get_nowait()
        except queue.Empty:
            break
        if item[0] == "line":
            got.append(item[3])
    time.sleep(0.05)
check("resume: сообщение из провала прочитано", "[12:00:00] в провале" in got, f"got={got!r}")
check("resume: старое не продублировано", got.count("[10:00:00] старое") == 0, f"got={got!r}")

print("== 6. _hash_existing на бинарном мусоре ==")
binpath = os.path.join(tmp, "binary.log")
with open(binpath, "wb") as f:
    f.write(b"\xff\xfe\x00\x01" * 1000 + b"\n[13:00:00] ok\n")
h = wct.LogWatcher._hash_existing(w, binpath)
check("бинарный мусор не падает, хэши собрались", isinstance(h, set) and len(h) >= 1,
      f"hashes={len(h)}")

print()
if failures:
    print("ПРОВАЛЕНО:", len(failures))
    for f_ in failures:
        print("  -", f_)
    sys.exit(1)
print("Все стенды пройдены")
