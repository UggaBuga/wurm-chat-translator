# -*- coding: utf-8 -*-
"""REPRO: русскоязычное сообщение с игровой валютой («20s») не конвертируется.
Комментарий в коде (wurm_chat_gui.py:2157-2158) обещает: «сообщение «уже
на русском»: валюта всё равно оформляется словами». Фактически ветка
недостижима: для русского сообщения currency_protect() не вызывается
(ранний выход на строке 2120-2123), cur_amounts пуст, второй currency_restore
не срабатывает. Сеть не нужна — русская ветка переводчик не дёргает."""
import os
import sys
import queue
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


raw, done = queue.Queue(), queue.Queue()
stop = threading.Event()
w = m.TranslateWorker(raw, done, stop, enabled=True, target_lang="ru",
                      options={"translate_currency": True})

# 1. русское сообщение с валютой
raw.put(("line", 0, "Freedom", "[12:00:01] <Торговец> продам редкий меч 20s"))
# 2. контроль: английское сообщение с валютой (через подмену перевода,
#    чтобы без сети; currency_protect/restore — настоящие)
m.translate_preserving_names = lambda text, dst="ru": (f"перевёл:{text}", "en")
m.translate_trade_body = m.translate_preserving_names
raw.put(("line", 0, "Freedom", "[12:00:02] <Trader> WTS rare sword 20s"))

w._process_one()
w._process_one()

got = [done.get_nowait(), done.get_nowait()]
ru = next(g for g in got if g[5].startswith("продам"))
en = next(g for g in got if g[5].startswith("WTS"))

print(f"  >>> русское:  body={ru[5]!r} translated={ru[6]!r}")
print(f"  >>> английское: body={en[5]!r} translated={en[6]!r}")

check("русское «20s» -> «20 серебра» (обещание комментария)",
      ru[6] is not None and "20 серебра" in ru[6])
check("английское «20s» -> «20 серебра» (контроль, проходит и сейчас)",
      en[6] is not None and "20 серебра" in en[6])

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
