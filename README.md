# Wurm Chat Translator

Переводчик чатов для игры **Wurm Online**. Отслеживает текстовые логи игры и показывает сообщения по каналам во вкладках, с переводом на язык игрока.

**English:** a chat translator for **Wurm Online** — it watches the game's text logs and shows channel messages in tabs, translated into the player's language. Works out of the box on Windows, no API keys.

**Português:** tradutor de chats para **Wurm Online** — acompanha os logs de texto do jogo e mostra as mensagens por canal em abas, traduzidas para o seu idioma. Funciona direto no Windows, sem chaves de API. [Versão completa em português ↓](#pt)

[![Скачать WurmChatTranslator.exe](https://img.shields.io/badge/Скачать-WurmChatTranslator.exe-0066ff)](https://github.com/UggaBuga/wurm-chat-translator/releases/latest/download/WurmChatTranslator.exe)
[![Baixar WurmChatTranslator.exe](https://img.shields.io/badge/Baixar-WurmChatTranslator.exe-008800)](https://github.com/UggaBuga/wurm-chat-translator/releases/latest/download/WurmChatTranslator.exe)
[![Скачивания](https://img.shields.io/github/downloads/UggaBuga/wurm-chat-translator/total?label=Загрузки)](https://github.com/UggaBuga/wurm-chat-translator/releases)

![Скриншот](screenshot.png)

<details>
<summary><b>English</b></summary>

![Screenshot (English)](screenshot_en.png)

</details>

<details>
<summary><b>Português</b></summary>

![Captura de tela (Português)](screenshot_pt.png)

</details>

## Возможности

- **Вкладки по каналам** — Local, Village, Alliance, Trade, Freedom, GL-Freedom, Russian GL, CA Help, PM; вкладка с новыми сообщениями подсвечивается ярко-синим, при открытии признак пропадает
- **Несколько клиентов** — для мультиоконной игры: кнопка «Клиенты…», по клиенту (со своей вкладкой верхнего уровня) на каждую копию игры — Steam и автономный клиент с сайта, сколько угодно; кнопка «Найти всех» обнаруживает папки логов всех клиентов по явному запросу; список клиентов сохраняется между запусками
- **Перевод чата на язык игрока** — через Google Translate (с паузами и повтором при ограничении), при недоступности — запасной сервис MyMemory; сообщения уже на целевом языке не переводятся; работает «из коробки», без настроек и ключей API
- **Язык интерфейса и перевода: Auto / Русский / English / Português / Deutsch / Español / Français / 中文** — по умолчанию определяется по языку клиента Steam; названия в списке выбора — на родных языках, так что случайно выбранный китайский легко переключить обратно; вся обводка приложения (включая диалоги и уведомления) переводится на выбранный язык
- **Папка логов сохраняется навсегда** — путь, указанный пользователем, не подменяется автоматически ни при каких запусках; кнопка «Найти» ищет папку логов по явному запросу (Steam-версия и автономный клиент с сайта), при несовпадении ника — по самому свежему персонажу
- **Галочки**: «Перевод на …» (вкл. по умолчанию), «Оригинал» (показывает исходный текст, работает и для старых сообщений), «Звук», «Уведомления», «Поверх окон»
- **Торговые префиксы** — в чате Trade WTS → «Продам», WTB → «Куплю», WTT → «Обменяю», PC → «Прайсчек»; распознаётся серверный тег «(Cad)» и любой регистр
- **Игровая валюта** — суммы вида «20s» или «2g 50s 30c 40i» переводятся словами на целевом языке: «20 серебра», «2 золота, 50 серебра, 30 меди, 40 железа» (1g = 100s = 10000c = 1000000i); соседние суммы разделяются запятой, для русского числительные склоняются (1 золото / 20 серебра); отключается в «Настройки…»
- **Языковые чаты** — каналы вида «Russian GL» ведутся на родном языке: по умолчанию не переводятся вообще (отображаются как есть, валюта тоже); перевод включается опцией в «Настройки…»
- **Настройки** — кнопка «Настройки…» открывает окно с переключателями опций перевода; изменения применяются сразу, без перезапуска
- **Панель ответа** — поле ввода внизу окна: текст переводится по направлению из двух списков (компактные коды ru/en/pt/de/es/fr/zh; по умолчанию «основной язык → en»), результат копируется в буфер автоматически; **ПКМ по переведённому сообщению в чате → «Ответить»** — панель сама переключается на язык собеседника и фокус попадает в поле ввода
- **Ctrl-C в чате** — выделенный текст копируется в буфер обмена (Ctrl-C и Ctrl-Insert)
- **Игровой словарь** — термины Wurm в игровой лексике («deed» → «поселение», «wemp» → «вемп», «glimmersteel» → «глимерсталь», «90ql» → не «90кл», «spirit templar» → «храмовник»); известные термины защищаются до перевода и подставляются в точном виде (Google не переводит «nails» как «ногти»), плюс пост-обработка кривых переводов; файл `wurm_glossary.json` рядом с exe создаётся автоматически и его можно править — изменения подхватываются без перезапуска; работает для русского направления: прямая замена в переводе чата и обратная в панели ответа ru→en; ссылка «Словарь» в углу окна показывается только при русском направлении перевода
- **Ручной путь к логам** — добавляется через «Клиенты… → Добавить…», имеет приоритет и сохраняется
- Встроенная защита от зависания потоков (автоперезапуск наблюдателя), журнал отладки

## Что нового

**v1.7.9.1** — сообщения во всех чатах теперь идут плотно, без пустой строки-разделителя, включая сообщения из «Прошлого». За ненадобностью убрана настройка «Пустая строка-разделитель между сообщениями». В релизе остаётся только одиночный exe — он полностью portable и не требует установки; отдельный ZIP больше не предлагается.

**v1.7.9.0** — автоматическая установка обновлений полностью убрана. Программа по-прежнему сообщает о новой версии при запуске и по кнопке «Проверить обновления», но лишь предлагает открыть страницу релиза в браузере. Она ничего не скачивает сама, не заменяет свои файлы, не закрывается и не перезапускается. Галочка автоматической установки удалена; «Не напоминать об этом обновлении» сохраняется между запусками. Для обновления скачайте новый пакет и замените файлы программы: настройки и словарь в пакет не входят и останутся на месте. Также включены последние исправления чтения логов, перевода и стабильности из независимого ревью.

**v1.7.8.2** — исправлено «самоперезапускание» программы: после обновления до папочной раскладки приложение могло циклически скачивать установщик и перезапускать само себя; теперь переезд происходит один раз и только когда действительно нужен (и при совпадении версий — без неожиданного отката на старую сборку). Обновление стало надёжнее: при скачивании повторяет попытку (помогает, когда файл релиза на GitHub ещё догружается), не даёт запуститься двум установщикам одновременно, а после аварии подчищает недоустановленные файлы и не блокирует дальнейшие обновления. Старые сообщения больше не «воскресают» в чате при перезаписи логов игрой (включая многострочные), а если наблюдатель логов перезапустится, сообщения, появившиеся в этот провал, не потеряются.

**v1.7.8.1.2** — то же самое, но не публиковалась (внутренняя сборка).

**v1.7.8.1.1** — уведомления показываются всегда: ограничение «не чаще одного уведомления в несколько секунд» убрано, каждое уведомление (в том числе сигнальное) доходит до вас независимо от активности чата.

**[v1.7.8.1](../../releases/tag/v1.7.8.1)** — исправлено срабатывание сигналов: при открытом окне «Сигналы» прыжок к срабатыванию больше не уводит на несуществующую строку; устранена редкая гонка, из-за которой «Ответить» мог определить язык не того сообщения; всплывающие уведомления Windows больше не вываливаются пачкой при потоке событий — идут не чаще, чем раз в несколько секунд. Наблюдатель логов стал надёжнее замечать перезапись файла (включая перезапись тем же размером) и не дублирует строки при этом.

**[v1.7.8.0](../../releases/tag/v1.7.8.0)** — вы по-прежнему скачиваете один exe, но теперь это по-настоящему просто. При первом запуске программа сама, в фоне и не заметно для вас, переезжает в папочную раскладку (папка `WurmChatTranslator` с exe и служебными файлами) и дальше работает уже из неё. Что это даёт: при каждом запуске больше нет распаковки во временную папку — антивирус перестаёт «съедать» программу при старте после обновления (исчезает ошибка «Failed to load Python DLL»), а сам запуск стал заметно быстрее. Обновления по-прежнему проходят сами: новая версия качается, заменяется и перезапускается, конфиги и словарь не трогаются; если что-то пошло не так — возврат прежней версии и спокойная плашка с объяснением. Переезжать сами никуда не нужно: достаточно обновиться до этой версии, как обычно. ПКМ «Ответить» по сообщению теперь есть во всех каналах — и в тех, где перевод выключен: язык ответа определяется языком самого сообщения (штатным детектом переводчика, в фоне — окно не замирает), текст ответа вы вводите на языке клиента, как и раньше. Заодно исправлено: «Ответить» корректно работает по раскопанным строкам «прошлого»; «Очистить всё» убирает и «прошлое»; «20s» в русских сообщениях снова превращается в «20 серебра»; повреждённый файл настроек больше не мешает запуску.

**[v1.7.7.14](../../releases/tag/v1.7.7.14)** — исправлено зависание канала: когда в окне накапливалось 1000 сообщений, новые переставали появляться (Event набирает их быстро). Теперь самые старые строки удаляются, и чат продолжает работать. Если обновление не устанавливается, программа больше не «молча» остаётся старой: прежняя версия возвращается и перезапускается, а внизу окна появляется спокойная плашка с объяснением и ссылкой «Скачать вручную». Новая опция в настройках: «Пустая строка-разделитель между сообщениями». Окна «Клиенты» и «Выбор папки логов» теперь растягиваются за уголок. Мелочи: подсказка в пустом канале, понятный статус переводчика внизу окна, клик по имени клиента вверху открывает «Клиенты».

**[v1.7.7.9](../../releases/tag/v1.7.7.9)** — автообновление теперь переживает капризы антивируса: если первый запуск новой версии упал или показал ошибку загрузки DLL, помощник сам перезапускает её (до трёх попыток) — старая версия возвращается, только если ничего не помогло.

**[v1.7.7.8](../../releases/tag/v1.7.7.8)** — автообновление стало надёжнее: скачанный файл сверяется по точному размеру с GitHub и заголовку exe, битый файл не подменит рабочий. Если после обновления новая версия не запускается (падение или ошибка загрузки) — старая возвращается автоматически.

**[v1.7.7.7](../../releases/tag/v1.7.7.7)** — национальные чаты («Russian GL» и аналоги на других языках) по умолчанию больше не переводятся: они сразу попадают в список каналов без перевода, отдельная опция «переводить языковые чаты» убрана. В каналах без перевода между сообщениями больше нет пустой строки.

**[v1.7.7.6](../../releases/tag/v1.7.7.6)** — у каждого канала появилась своя галочка перевода 🌐: включается и выключается в новой секции «Каналы: перевод, звук, уведомления» в настройках или правой кнопкой мыши по вкладке. Удобно, например, не переводить Event. Состояние запоминается между запусками.

**[v1.7.7.5](../../releases/tag/v1.7.7.5)** — свой выборщик папок логов в «Клиентах»: показывает, сколько файлов логов лежит в папке, и подсвечивает папки, где логи есть. Кнопка «Добавить» тоже работает через него.

**[v1.7.7.4](../../releases/tag/v1.7.7.4)** — в окне «Клиенты» путь к логам теперь можно редактировать: поля имени и пути, кнопки «Применить» и «Обзор…».

**[v1.7.7.3](../../releases/tag/v1.7.7.3)** — обновление стало полностью автоматическим: кнопка «Проверить обновления» теперь всегда ведёт полный флоу скачивания и перезапуска (раньше при выключенной галочке автообновления отправляла на страницу релизов на GitHub); фоновая проверка при выключенной галочке молчит. Если скачивание не удалось — сообщение с предложением повторить, а не молчаливый переход на сайт.

**[v1.7.7.2](../../releases/tag/v1.7.7.2)** — значки ♪/✉ на вкладках каналов стали пассивными индикаторами: случайный клик мимо вкладки больше не выключает звук или уведомления незаметно. Переключать — правой кнопкой мыши по вкладке или в новой секции «Звук и уведомления по каналам» в настройках. В «Прошлом» добавлена сноска, что перевод старых сообщений не мгновенный (около секунды на сообщение).

**[v1.7.7.0](../../releases/tag/v1.7.7.0)** — автообновление: переводчик сам узнаёт о новых версиях (при запуске и кнопкой «Проверить обновления» в настройках), перед скачиванием спрашивает «Скачать и установить?» с кнопками Да/Нет и галочкой «Не напоминать об этом обновлении»; «Да» — скачать, заменить exe и перезапуститься (вкл. по умолчанию). Кнопка «🕑 Прошлое»: вытаскивает из логов сообщения до запуска переводчика (последние N сообщений или за N минут до запуска, в начало или конец чата), старые строки переводятся тем же конвейером и выделяются раскраской — курсив на сепиевом фоне со строкой «⏳ Прошлое».

**[v1.7.6.3](../../releases/tag/v1.7.6.3)** — окно последнего оповещения: при каждом срабатывании сигнала в правом нижнем углу всплывает окно с временем, каналом и текстом (кнопка «К сообщению» — переход на вкладку); сигналы теперь пробиваются всегда — их звук и уведомление не зависят от значков каналов, те управляют только обычными сообщениями.

**[v1.7.6.1](../../releases/tag/v1.7.6.1)** — у каждого сигнала можно выбрать свой звук: щелчок по ячейке «Звук» в «Сигналах» открывает список «Выкл. / Как у канала / шесть встроенных звуков»; свой звук правила важнее канального, выбор сохраняется сразу.

**[v1.7.6.0](../../releases/tag/v1.7.6.0)** — журнал срабатываний сигналов (двойной щелчок по записи — переход к сообщению); подсветка сообщений с именем игрока; встроенная коллекция из 6 звуков с выбором на канал.

**[v1.7.5.4](../../releases/tag/v1.7.5.4)** — переключатели звука и уведомлений переехали на вкладки каналов: 🔊 и 🔔 на каждой вкладке включают звук/уведомления именно для этого канала (залитый = включено), общие галочки убраны. Состояние сохраняется между запусками, по умолчанию всё выключено.

**[v1.7.5.3](../../releases/tag/v1.7.5.3)** — состояние всех галочек запоминается сразу при переключении и восстанавливается при запуске.

**[v1.7.5.2](../../releases/tag/v1.7.5.2)** — у сигнала появилось поле «Текст уведомления»: если оно заполнено, всплывает оно, а не текст сообщения.

**[v1.7.5.1](../../releases/tag/v1.7.5.1)** — исправлены звук и всплывающие уведомления сигналов (собственный сигнал вместо системного бипа, тосты отображаются поверх игры).

**[v1.7.5](../../releases/tag/v1.7.5)** — оптимизация: обрезка истории чата стала инкрементальной (в оживлённых каналах после 1000 сообщений больше нет полной перерисовки вкладки на каждое сообщение), наблюдатель логов пропускает неизменённые файлы по mtime.

**[v1.7.4](../../releases/tag/v1.7.4)** — сигналы на сообщения: правило может следить сразу за несколькими каналами (пустой список = любой); выбор каналов — выпадающий чек-лист прямо в ячейке, без всплывающих окон.

**[v1.7.1](../../releases/tag/v1.7.1)** — словарь защищает термины до перевода: Google больше не переводит известные термины наугад («nails» → «ногти») — они прячутся в токены до перевода и подставляются в точном виде из словаря, а склейки слов вокруг них не появляются. Более 60 новых записей игрового сленга и сокращений (ty, cod, neg, wta, bsb, enchants CoC/WoA/BotD/LT/…, боги и др.). Новая вкладка «Event». В чатах без перевода (Russian GL) сообщения идут без пустых строк между ними. Копирование выделенного из чатов по Ctrl-C и вставка/вырезание в полях ввода по Ctrl-V/Ctrl-X (реальные Ctrl+C/V на Windows Tk приходят с пустым keysym и нативные привязки их не ловят). Префиксы Trade (WTS/WTB/PC/WTT) переводятся на текущем целевом языке, а не всегда на русском.

**[v1.7.0](../../releases/tag/v1.7.0)** — игровая валюта: суммы вида «20s», «2g 50s 30c 40i» переводятся словами на языке перевода («20 серебра», «2 золота, 50 серебра, 30 меди, 40 железа»; для остальных языков — соответственно). Суммы прячутся в защищённые токены до перевода, поэтому Google их не коверкает; соседние суммы разделяются запятой, русские числительные склоняются (1 золото, 20 серебра). Языковые чаты («Russian GL») по умолчанию не переводятся совсем — показываются как есть; обе опции переключаются в новом окне «Настройки…», изменения применяются без перезапуска.

**[v1.6.0](../../releases/tag/v1.6.0)** — язык интерфейса и перевода: Auto (определяется по языку клиента Steam) или выбор из Русский / English / Português / Deutsch / Español / Français / 中文; названия языков в списке — на родных, так что переключиться обратно всегда просто; весь интерфейс, диалоги и уведомления переводятся на выбранный язык; чат переводится на целевой язык. Панель ответа: выбор направления перевода из двух списков (компактные коды ru/en/…), по умолчанию «основной язык → en», выбор сохраняется; ПКМ по переведённому сообщению — «Ответить»: панель ответа сама переключается на язык собеседника и фокус ввода; копирование выделенного из чата по Ctrl-C; ссылка «Словарь» показывается только при русском направлении перевода.

**[v1.5.0](../../releases/tag/v1.5.0)** — поддержка нескольких клиентов для мультиоконной игры: список клиентов (кнопка «Клиенты…»), у каждого клиента — своя вкладка верхнего уровня с полным набором каналов внутри; «Найти всех» находит папки логов всех установленных копий игры (Steam + сайт-клиент) по явному запросу; список клиентов сохраняется между запусками, старый путь из версий < 1.5.0 мигрируется автоматически.

**[v1.4.0](../../releases/tag/v1.4.0)** — игровой словарь терминов Wurm (deed → поселение, wemp → вемп, glimmersteel → глимерсталь и т.д.) с пост-обработкой перевода; редактор словаря (ссылка «Словарь» в углу окна): правка прямо в ячейке по двойному щелчку, автосохранение, применение без перезапуска; обратная замена терминов в панели ответа RU→EN.

**[v1.2.0](../../releases/tag/v1.2.0)** — панель ответа RU→EN с автопереводом и копированием в буфер, автоматическая проверка обновлений, номер версии в окне.

**[v1.1.1](../../releases/tag/v1.1.1)** — один экземпляр приложения: при повторном запуске диалог «Активировать / Заменить / Отмена».

**[v1.1.0](../../releases/tag/v1.1.0)** — поиск по истории чатов, иконка в системном трее, индикатор состояния переводчика, вложенный curl для стабильного доступа к Google, автоматическое переключение на запасной сервис при блокировке, торговые префиксы (WTS/WTB/WTT/PC).

**[v1.0.0](../../releases/tag/v1.0.0)** — первый релиз: вкладки по каналам, перевод на русский (Google + MyMemory), автоопределение папки логов Steam, звук/уведомления.

Полный список изменений — на [странице релизов](../../releases).

## Запуск

Готовый `WurmChatTranslator.exe` — скачать со [страницы релизов](../../releases) (или собрать самому, см. ниже). Приложение сразу начинает следить за логами; папка логов подставляется автоматически.

Только новые сообщения — история до запуска не подгружается.

## Если после обновления ошибка «Failed to load Python DLL»

Значит, антивирус (чаще всего Защитник Windows) удалил файл во время распаковки программы. Добавьте в его исключения:

1. Папку, где лежит `WurmChatTranslator.exe` (например, `C:\Games\WurmChatTranslator`).
2. Папку распаковки: нажмите Win+R, введите `%TEMP%` — добавьте в исключения маску `_MEI*` (папки вида `_MEI12345`).

Как добавить: **Безопасность Windows → Защита от вирусов и угроз → Управление настройками → Исключения → Добавить или удалить исключения → Добавить исключение → Папка** (и отдельно маска `_MEI*` через «Добавить исключение»).

После этого скачайте exe с [страницы релизов](../../releases) ещё раз и положите поверх старого.

## Сборка exe

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name WurmChatTranslator wurm_chat_gui.py
```

Результат — `dist\WurmChatTranslator.exe`. Конфиг `wurm_chat_gui_config.json` и журнал `wurm_chat_gui_debug.log` создаются рядом с exe при запуске.

## Запуск из исходников

```bash
pythonw wurm_chat_gui.py
```

## Структура

| Файл | Назначение |
|---|---|
| `wurm_chat_gui.py` | Основное приложение: GUI, наблюдатель логов, перевод |
| `translator.py` | Модуль перевода (Google / MyMemory) |
| `wurm_log_watcher_ru.py` | Консольный прототип-наблюдатель (без GUI) |
| `wurm_chat_gui_config.json` | Настройки по умолчанию |

## Требования

- Windows, Wurm Online (Steam-версия)
- Python 3.10+ (только для запуска из исходников / сборки)

## Лицензия

MIT

---

<a id="pt"></a>

# Wurm Chat Translator — Português

Tradutor de chats para o jogo **Wurm Online**. Acompanha os logs de texto do jogo e mostra as mensagens por canal em abas, com tradução para o idioma do jogador.

![Captura de tela (Português)](screenshot_pt.png)

[![Baixar WurmChatTranslator.exe](https://img.shields.io/badge/Baixar-WurmChatTranslator.exe-0066ff)](https://github.com/UggaBuga/wurm-chat-translator/releases/latest/download/WurmChatTranslator.exe)
[![Downloads](https://img.shields.io/github/downloads/UggaBuga/wurm-chat-translator/total?label=Downloads)](https://github.com/UggaBuga/wurm-chat-translator/releases)

## Recursos

- **Abas por canal** — Local, Village, Alliance, Trade, Freedom, GL-Freedom, Russian GL, CA Help, PM; a aba com mensagens novas é destacada em azul-brilhante e o marcador some ao ser aberta
- **Vários clientes** — para jogar em várias janelas: botão «Clientes…», um cliente (com sua própria aba de nível superior) por cada cópia do jogo — Steam e cliente standalone do site, quantos quiser; o botão «Encontrar todos» descobre as pastas de logs de todos os clientes a pedido; a lista de clientes persiste entre execuções
- **Tradução do chat para o idioma do jogador** — via Google Translate (com pausas e repetição quando limitado), quando indisponível — serviço reserva MyMemory; mensagens já no idioma de destino não são traduzidas; funciona «de fábrica», sem chaves de API
- **Idioma da interface e da tradução: Auto / Русский / English / Português / Deutsch / Español / Français / 中文** — por padrão detectado pelo idioma do cliente Steam; os nomes na lista de escolha aparecem nos idiomas nativos, então um chinês escolhido por acidente é fácil de trocar de volta; toda a interface do aplicativo (incluindo diálogos e notificações) é traduzida para o idioma escolhido
- **Pasta de logs salva para sempre** — o caminho indicado pelo usuário nunca é substituído automaticamente em nenhum lançamento; o botão «Encontrar» localiza a pasta de logs a pedido (versão Steam e cliente standalone do site), e se o nick não coincidir — pelo personagem mais recente
- **Caixas de seleção**: «Traduzir para …» (ligada por padrão), «Original» (mostra o texto original, vale também para mensagens antigas), «Som», «Notificações», «Sempre por cima»
- **Prefixos de trade** — no canal Trade WTS → «Продам» ("vendo"), WTB → «Куплю» ("compro"), WTT → «Обменяю» ("troco"), PC → «Прайсчек» ("consulta de preço"); reconhece a tag de servidor «(Cad)» e qualquer caixa
- **Moeda do jogo** — valores como «20s» ou «2g 50s 30c 40i» são traduzidos por extenso no idioma de destino: «20 серебра», «2 золота, 50 серебра, 30 меди, 40 железа» (1g = 100s = 10000c = 1000000i); valores adjacentes são separados por vírgula e os numerais russos são declinados (1 золото / 20 серебра); pode ser desligado em «Configurações…»
- **Canais de idioma** — canais como «Russian GL» são conduzidos no idioma nativo: por padrão não são traduzidos (exibidos como estão, moeda incluída); a tradução pode ser ligada nas «Configurações…»
- **Configurações** — o botão «Configurações…» abre uma janela com alternadores de opções; as alterações se aplicam imediatamente, sem reiniciar
- **Painel de resposta** — campo de entrada na parte inferior: o texto é traduzido na direção escolhida em duas listas (códigos compactos ru/en/pt/de/es/fr/zh; por padrão «idioma principal → en»), o resultado é copiado automaticamente para a área de transferência; **clique direito numa mensagem traduzida no chat → «Responder»** — o painel muda sozinho para o idioma do interlocutor e o foco vai para o campo de entrada
- **Ctrl-C no chat** — o texto selecionado é copiado para a área de transferência (Ctrl-C e Ctrl-Insert)
- **Glossário do jogo** — termos de Wurm na léxica do jogo («deed» → «поселение», «wemp» → «вемп», «glimmersteel» → «глимерсталь», «90ql» não vira «90кл», «spirit templar» → «храмовник»); termos conhecidos são protegidos antes da tradução e inseridos em forma exata (o Google não traduz «nails» como «ногти»); o arquivo `wurm_glossary.json` ao lado do exe é criado automaticamente e pode ser editado — as alterações valem sem reiniciar; vale para a direção em russo: substituição direta na tradução do chat e reversa no painel de resposta ru→en; o link «Словарь» no canto da janela aparece apenas na direção de tradução em russo
- **Caminho manual para os logs** — adicionado em «Клиенты… → Добавить…», tem prioridade e é salvo
- Proteção integrada contra travamento das threads (auto-reinício do observador), log de depuração

## Novidades

**v1.7.9.1** — as mensagens em todos os chats agora aparecem juntas, sem linha em branco entre elas, incluindo as mensagens do «Passado». A opção «Linha em branco separando as mensagens» foi removida por não ser mais necessária. O release passa a conter apenas um exe portable, que não precisa de instalação; o ZIP separado não é mais oferecido.

**v1.7.9.0** — a instalação automática de atualizações foi totalmente removida. O programa ainda avisa sobre uma nova versão ao iniciar e pelo botão «Verificar atualizações», mas apenas oferece abrir a página do release no navegador. Ele não baixa nada sozinho, não substitui arquivos, não fecha e não reinicia. A opção de instalação automática foi removida; «Não lembrar sobre esta atualização» é salvo entre execuções. Para atualizar, baixe o novo pacote e substitua os arquivos do programa: configurações e glossário não fazem parte do pacote e permanecem no lugar. Também estão incluídas as últimas correções de leitura dos logs, tradução e estabilidade da revisão independente.

**v1.7.8.2** — corrigido o «reinício sozinho» do programa: após a atualização para o formato de pasta, o aplicativo podia baixar o instalador e reiniciar a si mesmo em ciclo; agora a migração acontece uma única vez e só quando é realmente necessária (e com versões iguais — sem rebaixamento inesperado para uma compilação antiga). A atualização ficou mais confiável: repete a tentativa de download (ajuda quando o arquivo do release no GitHub ainda está sendo enviado), impede que dois instaladores rodem ao mesmo tempo e, após uma falha, limpa os arquivos incompletos sem bloquear as próximas atualizações. Mensagens antigas não «ressuscitam» mais no chat quando o jogo reescreve os logs (incluindo mensagens de várias linhas), e se o observador de logs for reiniciado, as mensagens que apareceram nesse intervalo não se perdem.

**v1.7.8.1.1** — as notificações são sempre exibidas: o limite de «no máximo uma notificação a cada poucos segundos» foi removido; cada notificação (incluindo as de sinal) chega até você, não importa a atividade do canal.

**[v1.7.8.1](../../releases/tag/v1.7.8.1)** — corrigido o disparo dos sinais: com a janela «Sinais» aberta, o salto para o disparo não leva mais a uma linha inexistente; eliminada uma rara condição de corrida por causa da qual «Responder» podia detectar o idioma da mensagem errada; as notificações do Windows não caem mais em massa durante um fluxo de eventos — aparecem no máximo uma vez a cada poucos segundos. O observador de logs ficou mais confiável ao notar a reescrita do arquivo (incluindo a reescrita com o mesmo tamanho) e não duplica as linhas nesse caso.

**[v1.7.8.0](../../releases/tag/v1.7.8.0)** — você continua baixando um exe único, mas agora isso é de verdade simples. No primeiro início, o programa migra sozinho, em segundo plano e sem que você perceba, para o formato de pasta (pasta `WurmChatTranslator` com o exe e os arquivos internos) e passa a rodar a partir dela. O ganho: não há mais descompactação na pasta temporária a cada início — o antivírus para de «comer» o programa no início após a atualização (some o erro «Failed to load Python DLL»), e a inicialização ficou visivelmente mais rápida. As atualizações continuam automáticas: a nova versão é baixada, substituída e reiniciada, sem tocar nas configurações e no glossário; se algo der errado — retorna a versão anterior com uma faixa tranquila explicando o acontecido. Não é preciso migrar nada manualmente: basta atualizar para esta versão como de costume. O «Responder» com o botão direito agora existe em todos os canais — inclusive onde a tradução está desligada: o idioma da resposta é definido pelo idioma da própria mensagem (detectado pelo tradutor, em segundo plano — a janela não congela), e o texto da resposta continua sendo digitado no idioma do cliente, como antes. Corrigido também: «Responder» funciona nas linhas «do passado»; «Limpar tudo» remove também o «passado»; «20s» em mensagens russas volta a virar «20 prata»; um arquivo de configuração danificado não impede mais a inicialização.

**[v1.7.7.14](../../releases/tag/v1.7.7.14)** — corrigido o travamento do canal: quando a janela acumulava 1000 mensagens, as novas paravam de aparecer (o Event as acumula rápido). Agora as linhas mais antigas são apagadas e o chat continua funcionando. Se a atualização não for instalada, o programa não fica mais «silenciosamente» na versão antiga: a versão anterior volta e reinicia, e uma faixa tranquila aparece no rodapé com uma explicação e o link «Baixar manualmente». Nova opção nas configurações: «Linha em branco separando as mensagens». As janelas «Клиенты» e «Выбор папки логов» agora podem ser redimensionadas pelo canto. Pequenas coisas: dica no canal vazio, status compreensível do tradutor no rodapé, clique no nome do cliente no topo abre «Клиенты».

**[v1.7.7.9](../../releases/tag/v1.7.7.9)** — a atualização automática agora sobrevive às birras do antivírus: se a primeira execução da nova versão cair ou mostrar erro de carregamento da DLL, o assistente a reinicia sozinho (até 3 tentativas) — a versão anterior só volta se nada resolver.

**[v1.7.7.8](../../releases/tag/v1.7.7.8)** — a atualização automática ficou mais confiável: o arquivo baixado é conferido pelo tamanho exato do GitHub e pelo cabeçalho do exe, um arquivo corrompido não substitui o funcionamento. Se a nova versão não iniciar após a atualização (queda ou erro de carregamento) — a versão anterior volta automaticamente.

**[v1.7.7.7](../../releases/tag/v1.7.7.7)** — os chats nacionais («Russian GL» e equivalentes em outros idiomas) deixam de ser traduzidos por padrão: entram direto na lista de canais sem tradução, e a opção separada «traduzir chats de idiomas» foi removida. Nos canais sem tradução não há mais linha em branco entre as mensagens.

**[v1.7.7.6](../../releases/tag/v1.7.7.6)** — cada canal ganhou sua própria opção de tradução 🌐: liga e desliga na nova seção «Canais: tradução, som, notificações» nas configurações ou com o botão direito na aba. Útil, por exemplo, para não traduzir o Event. O estado fica salvo entre sessões.

**[v1.7.7.5](../../releases/tag/v1.7.7.5)** — seletor próprio de pasta de logs em «Клиенты»: mostra quantos arquivos de log existem na pasta e destaca as pastas onde há logs. O botão «Adicionar» também passa por ele.

**[v1.7.7.4](../../releases/tag/v1.7.7.4)** — na janela «Клиенты» o caminho dos logs agora pode ser editado: campos de nome e caminho, botões «Применить» e «Обзор…».

**[v1.7.7.3](../../releases/tag/v1.7.7.3)** — a atualização ficou totalmente automática: o botão «Verificar atualizações» agora sempre faz o fluxo completo de download e reinício (antes, com a opção de autoatualização desligada, mandava para a página de releases no GitHub); a verificação em segundo plano com a opção desligada fica em silêncio. Se o download falhar — mensagem para tentar de novo, em vez de ir ao site em silêncio.

**[v1.7.7.2](../../releases/tag/v1.7.7.2)** — os ícones ♪/✉ nas abas dos canais viraram indicadores passivos: um clique acidental fora da aba não desliga mais o som ou as notificações sem perceber. Para alternar: botão direito na aba ou a nova seção «Som e notificações por canal» nas configurações. Na janela «Passado», um aviso de que traduzir mensagens antigas não é instantâneo (cerca de um segundo por mensagem).

**[v1.7.7.0](../../releases/tag/v1.7.7.0)** — atualização automática: o tradutor descobre novas versões sozinho (na inicialização e pelo botão «Verificar atualizações» nas configurações), pergunta «Baixar e instalar?» com Sim/Não e a opção «Não lembrar desta atualização»; «Sim» baixa, substitui o exe e reinicia (ativada por padrão). Botão «🕑 Passado»: recupera do log as mensagens anteriores ao início do tradutor (últimas N mensagens ou N minutos, no início ou no fim do chat), as linhas antigas passam pela mesma tradução e vêm destacadas — itálico em fundo sépia com a linha «⏳ Passado».

**[v1.7.6.3](../../releases/tag/v1.7.6.3)** — janela do último alerta: a cada disparo de um sinal abre-se no canto inferior direito uma janela com a hora, o canal e o texto (botão «Ir para a mensagem» leva até a aba); os sinais agora passam sempre — seu som e notificação não dependem dos ícones dos canais, que controlam apenas as mensagens comuns.

**[v1.7.6.1](../../releases/tag/v1.7.6.1)** — cada alerta pode ter som próprio: clique na célula «Som» em «Sinais» abre a lista «Desligado / Como o canal / seis sons embutidos»; o som próprio do alerta tem prioridade sobre o do canal, a escolha é salva imediatamente.

**[v1.7.6.0](../../releases/tag/v1.7.6.0)** — registro de disparos dos alertas (duplo clique — ir para a mensagem); destaque das mensagens com o nome do jogador; coleção embutida de 6 sons com escolha por canal.

**[v1.7.5.4](../../releases/tag/v1.7.5.4)** — os interruptores de som e notificações mudaram para as abas dos canais: 🔊 e 🔔 em cada aba ativam som/notificações apenas para aquele canal (preenchido = ativado), as caixas de seleção gerais foram removidas. O estado é salvo entre execuções, por padrão tudo desligado.

**[v1.7.5.3](../../releases/tag/v1.7.5.3)** — o estado de todas as caixas de seleção é salvo imediatamente ao alternar e restaurado na inicialização.

**[v1.7.5.2](../../releases/tag/v1.7.5.2)** — o alerta ganhou o campo «Texto da notificação»: se preenchido, é ele quem aparece, e não o texto da mensagem.

**[v1.7.5.1](../../releases/tag/v1.7.5.1)** — corrigidos o som e as notificações dos alertas (sinal próprio no lugar do bip do sistema, toasts aparecem por cima do jogo).

**[v1.7.5](../../releases/tag/v1.7.5)** — otimização: o corte do histórico do chat ficou incremental (em canais movimentados após 1000 mensagens não há mais redesenho da aba inteira a cada mensagem), e o observador de logs ignora arquivos sem alteração pelo mtime.

**[v1.7.4](../../releases/tag/v1.7.4)** — alertas de mensagens: uma regra pode monitorar vários canais de uma vez (lista vazia = qualquer canal); a escolha de canais é uma lista suspensa com caixas de seleção direto na célula, sem janelas pop-up.

**[v1.7.1](../../releases/tag/v1.7.1)** — o glossário protege os termos antes da tradução: o Google não traduz mais os termos conhecidos ao acaso («nails» → «ногти») — eles são escondidos em tokens antes da tradução e inseridos em forma exata do glossário, e não aparecem mais colagens de palavras em volta deles. Mais de 60 novos registros de gíria e abreviações do jogo (ty, cod, neg, wta, bsb, encantamentos CoC/WoA/BotD/LT/…, deuses etc.). Nova aba «Event». Nos chats sem tradução (Russian GL) as mensagens vão sem linhas em branco entre elas. Cópia do selecionado dos chats com Ctrl-C e colar/cortar nos campos de entrada com Ctrl-V/Ctrl-X. Prefixos de Trade (WTS/WTB/PC/WTT) traduzidos no idioma de destino atual, e não sempre para o russo.

**[v1.7.0](../../releases/tag/v1.7.0)** — moeda do jogo: valores como «20s», «2g 50s 30c 40i» traduzidos por extenso no idioma da tradução («20 серебра», «2 золота, 50 серебра, 30 меди, 40 железа»; para os demais idiomas — de acordo). Os valores são escondidos em tokens protegidos antes da tradução, então o Google não os deturpa; valores adjacentes são separados por vírgula, numerais russos declinados (1 золото, 20 серебра). Canais de idioma («Russian GL») por padrão não são traduzidos — exibidos como estão; ambas as opções são alternadas na nova janela «Configurações…», as alterações valem sem reiniciar.

**[v1.6.0](../../releases/tag/v1.6.0)** — idioma da interface e da tradução: Auto (detectado pelo idioma do cliente Steam) ou escolha entre Русский / English / Português / Deutsch / Español / Français / 中文; os nomes dos idiomas na lista são nos idiomas nativos, então voltar atrás é sempre fácil; toda a interface, diálogos e notificações são traduzidos para o idioma escolhido; o chat é traduzido para o idioma de destino. Painel de resposta: escolha da direção da tradução em duas listas (códigos compactos ru/en/…), por padrão «idioma principal → en», a escolha é salva; clique direito numa mensagem traduzida — «Responder»: o painel de resposta muda sozinho para o idioma do interlocutor e o foco de entrada; cópia do selecionado do chat com Ctrl-C; o link «Словарь» aparece apenas na direção de tradução em russo.

**[v1.5.0](../../releases/tag/v1.5.0)** — suporte a vários clientes para jogo em várias janelas: lista de clientes (botão «Клиенты…»), cada cliente com sua própria aba de nível superior com o conjunto completo de canais dentro; «Encontrar todos» localiza as pastas de logs de todas as cópias instaladas do jogo (Steam + cliente do site) a pedido; a lista de clientes persiste entre execuções, o caminho antigo das versões < 1.5.0 migra automaticamente.

**[v1.4.0](../../releases/tag/v1.4.0)** — glossário de termos de Wurm (deed → поселение, wemp → вемп, glimmersteel → глимерсталь etc.) com pós-processamento da tradução; editor do glossário (link «Словарь» no canto da janela): edição direto na célula com duplo clique, salvamento automático, aplicação sem reiniciar; substituição reversa dos termos no painel de resposta RU→EN.

**[v1.2.0](../../releases/tag/v1.2.0)** — painel de resposta RU→EN com tradução automática e cópia para a área de transferência, verificação automática de atualizações, número de versão na janela.

**[v1.1.1](../../releases/tag/v1.1.1)** — instância única do aplicativo: no segundo lançamento o diálogo «Ativar / Substituir / Cancelar».

**[v1.1.0](../../releases/tag/v1.1.0)** — busca no histórico dos chats, ícone na bandeja do sistema, indicador do estado do tradutor, curl embutido para acesso estável ao Google, troca automática para o serviço reserva quando bloqueado, prefixos de trade (WTS/WTB/WTT/PC).

**[v1.0.0](../../releases/tag/v1.0.0)** — primeiro release: abas por canal, tradução para o russo (Google + MyMemory), auto-detecção da pasta de logs do Steam, som/notificações.

Lista completa de mudanças — na [página de releases](../../releases).

## Execução

O `WurmChatTranslator.exe` pronto — baixar da [página de releases](../../releases) (ou compilar você mesmo, veja abaixo). O aplicativo já começa a acompanhar os logs; a pasta de logs é preenchida automaticamente.

Apenas mensagens novas — o histórico antes do lançamento não é carregado.

## Se após a atualização aparecer o erro «Failed to load Python DLL»

Significa que o antivírus (mais frequentemente o Windows Defender) removeu um arquivo durante a extração do programa. Adicione às exclusões dele:

1. A pasta onde está o `WurmChatTranslator.exe` (por exemplo, `C:\Games\WurmChatTranslator`).
2. A pasta de extração: pressione Win+R, digite `%TEMP%` — adicione a máscara `_MEI*` (pastas como `_MEI12345`).

Como adicionar: **Segurança do Windows → Proteção contra vírus e ameaças → Gerenciar configurações → Exclusões → Adicionar ou remover exclusões → Adicionar exclusão → Pasta** (e a máscara `_MEI*` separadamente em «Adicionar exclusão»).

Depois baixe o exe da [página de releases](../../releases) novamente e coloque por cima do antigo.

## Compilando o exe

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name WurmChatTranslator wurm_chat_gui.py
```

O resultado é `dist\WurmChatTranslator.exe`. O config `wurm_chat_gui_config.json` e o log `wurm_chat_gui_debug.log` são criados ao lado do exe ao executar.

## Executando do código-fonte

```bash
pythonw wurm_chat_gui.py
```

## Estrutura

| Arquivo | Finalidade |
|---|---|
| `wurm_chat_gui.py` | Aplicativo principal: GUI, observador de logs, tradução |
| `translator.py` | Módulo de tradução (Google / MyMemory) |
| `wurm_log_watcher_ru.py` | Protótipo de observador em console (sem GUI) |
| `wurm_chat_gui_config.json` | Configurações padrão |

## Requisitos

- Windows, Wurm Online (versão Steam)
- Python 3.10+ (apenas para execução do código-fonte / compilação)

## Licença

MIT
