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


print("== 1. Обновления: только проверка версии, без самоустановки ==")
check("проверка последней версии сохранена", callable(wct.check_latest_release))
for name in ("download_update", "build_update_script", "spawn_update_helper",
             "spawn_migrate_helper", "should_self_migrate",
             "cleanup_stale_install_artifacts"):
    check(f"старая механика удалена: {name}", not hasattr(wct, name))
check("галочка автоустановки удалена из настроек", "auto_update" not in wct.DEFAULTS)

print("== 2. LogWatcher: rescan-дедупликация ==")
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

print("== 3. resume: возобновление умершего watcher'а ==")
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

print("== 4. _hash_existing на бинарном мусоре ==")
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
