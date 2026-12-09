# -*- coding: utf-8 -*-
"""REGRESSION-стенды на исправления QA-ревью (08.12.2026).

Покрывает:
- S1: поколения потоков — start() создаёт СВЕЖИЙ stop_event (не clear())
- S2: 429 от Google засчитывается и на curl-бэкенде (HTML-заглушка)
- S3: системные «WARNING: …» не получают фиктивное имя
- S4: _hash_existing держит только хвост (100 тыс. строк) и не падает
- S5: валюта конвертируется только в торговом контексте
- S6: preview_translation для уже-русского текста оформляет валюту как чат
- S10: «прошлое» читает ровно boundary БАЙТ (кириллические логи)
- self-test не пишет в живой словарь пользователя
"""
import os
import sys
import queue
import threading
import time
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name
          + (f" — {detail}" if detail and not cond else ""))


SRC = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "wurm_chat_gui.py"), encoding="utf-8").read()

# ---------- S1: свежий stop_event в start() ----------
start_body = SRC[SRC.index("    def start():"):SRC.index("    def stop():")]
check("S1: start() создаёт свежий threading.Event (не clear() старого)",
      "stop_event = threading.Event()" in start_body
      and "stop_event.clear()" not in start_body)

# поведенческая часть S1: старое поколение умирает на своём флаге,
# новое — живёт на новом
ev_old = threading.Event()
q1 = queue.Queue()
w_old = m.LogWatcher(tempfile.mkdtemp(prefix="wct_s1_"), q1, ev_old)
w_old.start()
ev_old.set()                       # stop()
ev_new = threading.Event()         # start() нового поколения
time.sleep(1.2)                    # старый поток должен был увидеть флаг
check("S1: старый watcher умер после stop() (свежее событие нового поколения)",
      not w_old.is_alive())

# ---------- S2: 429 на curl-бэкенде ----------
def _boom_stub(url, timeout=10):
    raise RuntimeError("curl: получена HTML-заглушка (блокировка)")

orig_http_get = m._http_get
orig_banned = m.GTX_BANNED_UNTIL
m._http_get = _boom_stub
try:
    m.GTX_LAST_ERROR = None
    m.google_gtx_translate_ex("hello world", dst="ru")
    check("S2: HTML-заглушка curl трактуется как 429",
          m.GTX_LAST_ERROR == "429", f"GTX_LAST_ERROR={m.GTX_LAST_ERROR!r}")
    # три подряд -> бан выключателя
    m.GTX_FAILS = 0
    m.GTX_BANNED_UNTIL = 0.0
    for _ in range(m.GTX_BAN_THRESHOLD):
        m.translate_auto("hello world", dst="ru")
    check("S2: выключатель сработал после серии 429 (curl-путь)",
          m.GTX_BANNED_UNTIL > time.monotonic(),
          f"BANNED_UNTIL={m.GTX_BANNED_UNTIL!r}")
finally:
    m._http_get = orig_http_get
    m.GTX_BANNED_UNTIL = orig_banned
    m.GTX_FAILS = 0

# ---------- S3: двоеточные системные строки ----------
# двоеточный формат разбирается как «имя» ТОЛЬКО в ЛС/CA Help
r = m.parse_chat_line("[12:00:00] WARNING: server restart in 5 minutes")
check("S3: «WARNING: …» вне ЛС — системное (имя None)",
      r is not None and r[1] is None, f"got={r!r}")
r = m.parse_chat_line("[12:00:00] Note: you are hungry")
check("S3: «Note: …» — системное (имя None)",
      r is not None and r[1] is None, f"got={r!r}")
r = m.parse_chat_line("[12:00:00] Shop: sold for 5s")
check("S3: «Shop: …» — системное (имя None)",
      r is not None and r[1] is None, f"got={r!r}")
r = m.parse_chat_line("[12:00:00] Vasya: привет всем", channel="PM")
check("S3: «Vasya: …» в ЛС — реплика игрока с именем",
      r is not None and r[1] == "Vasya", f"got={r!r}")
r = m.parse_chat_line("[12:00:00] Вася: привет всем", channel="PM")
check("S3: кириллическое «Вася: …» в ЛС — имя сохраняется",
      r is not None and r[1] == "Вася", f"got={r!r}")

# ---------- S4: _hash_existing держит хвост ----------
tmp = tempfile.mkdtemp(prefix="wct_s4_")
month = f"{time.localtime().tm_year}-{time.localtime().tm_mon:02d}"
logp = os.path.join(tmp, f"_Local.{month}.txt")
with open(logp, "w", encoding="utf-8") as f:
    for i in range(150000):
        f.write(f"[10:00:00] старый{i}\n")
    f.write("[10:00:00] хвостовой-маркер\n")
w = m.LogWatcher(tmp, queue.Queue(), threading.Event(), start_at_end=False)
hashes = w._hash_existing(logp)
tail_msg = "[10:00:00] хвостовой-маркер"
head_msg = "[10:00:00] старый0"
check("S4: хвост файла в хэшах (deque maxlen)",
      hash(tail_msg) in hashes)
check("S4: начало файла (>100 тыс. строк назад) вытеснено",
      hash(head_msg) not in hashes)

# ---------- S5/S6: валюта в торговом контексте + preview как чат ----------
raw, done = queue.Queue(), queue.Queue()
stop = threading.Event()
w = m.TranslateWorker(raw, done, stop, enabled=True, target_lang="ru",
                      options={"translate_currency": True})
m.translate_preserving_names = lambda text, dst="ru": (f"перевёл:{text}", "en")
raw.put(("line", 0, "Freedom", "[12:00:01] <Bob> brb 5s"))
raw.put(("line", 0, "Freedom", "[12:00:02] <Bob> @Vas price 20s"))
raw.put(("line", 0, "Local", "[12:00:03] <Ann> продам меч 2g"))
raw.put(("line", 0, "Freedom", "[12:00:04] <Bob> my pc broke 5s ago"))
raw.put(("line", 0, "Freedom",
         "[12:00:05] <Bob> mail user@example.com 5s"))
w._process_one(); w._process_one(); w._process_one(); w._process_one()
w._process_one()
g = [done.get_nowait() for _ in range(5)]
brb = next(x for x in g if "brb" in x[5])
price = next(x for x in g if "price" in x[5])
prod = next(x for x in g if "продам" in x[5])
pc = next(x for x in g if "my pc" in x[5])
mail = next(x for x in g if "mail user" in x[5])
check("S5: «brb 5s» вне торговли НЕ конвертируется",
      brb[6] is not None and "серебра" not in brb[6], f"translated={brb[6]!r}")
check("S5: «@Vas price 20s» конвертируется (маркер price)",
      price[6] is not None and "20 серебра" in price[6],
      f"translated={price[6]!r}")
check("S5: русское «продам … 2g» конвертируется (маркер продам)",
      prod[6] is not None and "2 золота" in prod[6],
      f"translated={prod[6]!r}")
check("S5: «my pc broke 5s ago» НЕ конвертируется (pc — не маркер)",
      pc[6] is not None and "серебра" not in pc[6], f"translated={pc[6]!r}")
check("S5: email в тексте НЕ считается торговым маркером",
      mail[6] is not None and "серебра" not in mail[6],
      f"translated={mail[6]!r}")

pv, _ = m.preview_translation("продам редкий меч 20s", "ru")
check("S6: preview для уже-русского оформляет валюту как чат",
      pv is not None and "20 серебра" in pv, f"preview={pv!r}")

# ---------- S10: boundary в байтах ----------
tmp10 = tempfile.mkdtemp(prefix="wct_s10_")
p10 = os.path.join(tmp10, "log.txt")
with open(p10, "w", encoding="utf-8") as f:
    for i in range(50):
        f.write(f"[10:00:00] кириллическая строка номер {i}\n")
boundary = os.path.getsize(p10)          # «момент запуска» — в байтах
with open(p10, "a", encoding="utf-8") as f:
    for i in range(10):
        f.write(f"[11:00:00] ПОСЛЕ-СТАРТА {i}\n")
head = m._read_head_bytes(p10, boundary)
check("S10: бинарное чтение по байтовой границе не тянет пост-старт строки",
      "ПОСЛЕ-СТАРТА" not in head and "номер 49" in head)
past_body = SRC[SRC.index("def collect_past_lines"):] \
    if "def collect_past_lines" in SRC else ""
# collect_past_lines вложен в run_gui — проверяем через весь исходник
check("S10: collect_past_lines читает через _read_head_bytes",
      "_read_head_bytes" in SRC
      and not any("= f.read(boundary)" in ln and not ln.strip().startswith("#")
                  for ln in SRC.splitlines()))

# ---------- self-test не трогает живой словарь ----------
st = SRC[SRC.index("def run_self_test"):] if "def run_self_test" in SRC \
    else SRC[SRC.index("--test"):]
check("self-test: словарный блок на временной копии (GLOSSARY_FILE переназначается)",
      'globals()["GLOSSARY_FILE"]' in SRC and "wct_selftest_g_" in SRC)

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
