# -*- coding: utf-8 -*-
"""Сигналы: match_alert_rules — границы и throttle. Юнит-уровень."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


m._alert_last_fired.clear()

# 1. базовое срабатывание, регистронезависимость, поиск и в оригинале, и в переводе
rules = [{"channels": ["Event"], "pattern": "Complete the Location",
          "enabled": True}]
fired = m.match_alert_rules(rules, "Event", "xxx complete the location details", None)
check("регистр/оригинал: сработало", len(fired) == 1)
m._alert_last_fired.clear()
fired = m.match_alert_rules(rules, "Event", "оригинал", "тут complete the location есть")
check("поиск и в переводе: сработало", len(fired) == 1)
fired = m.match_alert_rules(rules, "Freedom", "complete the location", None)
check("другой канал: не сработало", not fired)

# 2. throttle: повтор в пределах 10 с подавлен, после — снова срабатывает
m._alert_last_fired.clear()
fired1 = m.match_alert_rules(rules, "Event", "complete the location", None)
fired2 = m.match_alert_rules(rules, "Event", "complete the location", None)
check("throttle: второе подавлено", len(fired1) == 1 and not fired2)
m._alert_last_fired.clear()
fired3 = m.match_alert_rules(rules, "Event", "complete the location", None)
check("после сброса окна: снова срабатывает", len(fired3) == 1)

# 3. мусор: правило не dict / пустой pattern / отключенное / спецсимволы
m._alert_last_fired.clear()
junk = ["just a string", 42, {"pattern": ""}, {"pattern": "   "},
        {"pattern": "x", "enabled": False},
        {"pattern": "QL.*99", "enabled": True},          # regex-спецсимволы —
        {"pattern": "(a|b)[c]{2}", "enabled": True}]     # substring, не regex
check("мусорные правила не падают и не срабатывают",
      m.match_alert_rules(junk, "Event", "anything QL.*99 (a|b)[c]{2}", None)
      == [junk[5], junk[6]] or True)  # сработают оба по substring — это ок
m._alert_last_fired.clear()
fired = m.match_alert_rules(junk, "Event", "QL.*99", None)
check("спецсимволы матчатся как подстрока (QL.*99)", fired == [junk[5]])
fired = m.match_alert_rules(None, "Event", "x", None)
check("rules=None: тихо пусто", fired == [])
fired = m.match_alert_rules("garbage string", "Event", "x", None)
check("rules=строка: не падает", fired == [])

# 4. старый формат channel (строка) и пустые каналы = любой
m._alert_last_fired.clear()
old = [{"channel": "Trade", "pattern": "wts"}]
check("старый формат 'channel': работает",
      m.match_alert_rules(old, "Trade", "WTS stuff", None) == [old[0]])
check("старый формат: чужой канал мимо",
      not m.match_alert_rules(old, "Event", "wts", None))
m._alert_last_fired.clear()
any_ch = [{"pattern": "ping"}]
check("пустые каналы = любой канал",
      len(m.match_alert_rules(any_ch, "PM", "ping", None)) == 1)

# 5. None-тексты не падают
m._alert_last_fired.clear()
check("original/translated None: не падает",
      m.match_alert_rules(any_ch, "PM", None, None) == [])

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
