# -*- coding: utf-8 -*-
"""Проверка i18n: плейсхолдеры {…} в переводах каждого языка должны
совпадать с русским эталоном. tr(key, **kw) делает s.format(**kw):
плейсхолдер в переводе, которого нет в kw вызова, даст KeyError в рантайме;
эталон берём из реальных вызовов tr() в исходнике."""
import os
import re
import sys
import itertools

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wurm_chat_gui as m

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "wurm_chat_gui.py")
text = open(SRC, encoding="utf-8").read()

# эталонные плейсхолдеры: по всем вызовам tr("key", kw=...) собираем kw-имена.
# Сканер с балансировкой скобок: kw-аргументы содержат вложенные вызовы
# (tr("status_running", n=..., backend=translator_status_text(...))).
used = {}
pos = 0
while True:
    mt = re.search(r'\btr\(\s*[\'"]([a-z0-9_]+)[\'"]', text[pos:])
    if not mt:
        break
    key = mt.group(1)
    i = pos + mt.end()
    depth, j = 1, i
    while j < len(text) and depth:
        if text[j] == "(":
            depth += 1
        elif text[j] == ")":
            depth -= 1
        j += 1
    arg = text[i:j - 1]
    names = set(re.findall(r'(?:^|,)\s*([a-z_][a-z0-9_]*)\s*=', arg, re.M))
    used.setdefault(key, set()).update(names)
    pos = j

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("  [OK ] " if cond else "  [FAIL] ") + name)


problems = []
for lang, strings in m.I18N.items():
    for key, tmpl in strings.items():
        if not isinstance(tmpl, str):
            problems.append(f"{lang}/{key}: не строка ({type(tmpl).__name__})")
            continue
        ph = set(re.findall(r'\{([a-z_][a-z0-9_]*)\}', tmpl))
        ref = used.get(key, set())
        missing = ph - ref          # плейсхолдер, который не передаётся -> KeyError
        if missing:
            problems.append(f"{lang}/{key}: лишние плейсхолдеры {sorted(missing)}")
        if key in used and not ph and ref:
            # перевод без плейсхолдеров при эталоне с ними — format проигнорирует
            # лишние kw, это безопасно, но подозрительно
            problems.append(f"{lang}/{key}: нет плейсхолдеров, эталон {sorted(ref)}")

for p in problems:
    print("  [warn] " + p)
check("плейсхолдеры i18n везде согласованы", not problems)

# ключи, используемые с kw, вообще есть в I18N (иначе tr вернёт key с {} —
# и format сломается на непереданном плейсхолдере эталона)
absent = [k for k in used if k not in m.I18N["ru"]]
for k in absent:
    print(f"  [warn] ключ {k!r} используется с kw, но нет в I18N")
check("все kw-ключи есть в I18N", not absent)

failed = [n for n, ok in results if not ok]
print(f"Выполнено проверок: {len(results)}")
print("Итог:", "все проверки пройдены" if not failed else f"ОШИБКИ: {failed}")
sys.exit(1 if failed else 0)
