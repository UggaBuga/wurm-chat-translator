# -*- coding: utf-8 -*-
"""Дросселинг тостов: show_notification НЕ антиспамится и каждый вызов
порождает отдельный процесс PowerShell (wurm_chat_gui.py:922-961). Канал
с 🔔 в активном чате => тост на КАЖДОЕ сообщение; всплеск чата = всплеск
процессов. Здесь Popen подменён счётчиком — реальные процессы не создаём."""
import os
import sys
import subprocess

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


calls = {"n": 0, "ps": 0}
real_popen = subprocess.Popen


def fake_popen(*a, **kw):
    calls["n"] += 1
    cmd = a[0] if a else kw.get("args", [])
    if isinstance(cmd, (list, tuple)) and "powershell" in str(cmd[0]).lower():
        calls["ps"] += 1
    class Dummy:
        def __init__(self):
            self.returncode = 0
        def communicate(self, *_a, **_k):
            return b"", b""
        def wait(self, *_a, **_k):
            return 0
    return Dummy()


m.show_notification.__globals__["subprocess"].Popen = fake_popen
try:
    for i in range(25):
        m.show_notification(f"Wurm — Trade", f"flood message {i}")
finally:
    m.show_notification.__globals__["subprocess"].Popen = real_popen

print(f"  >>> 25 вызовов show_notification -> процессов создано: {calls['ps']}")
check("есть дросселинг/батчинг тостов (дефект, если 25 процессов)",
      calls["ps"] < 25)

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
