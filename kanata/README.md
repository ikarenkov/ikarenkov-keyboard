# kanata — раскладка Glove80 на встроенной клавиатуре MacBook

[kanata](https://github.com/jtroo/kanata) повторяет на встроенной клавиатуре («Apple Internal Keyboard / Trackpad») home row mods и слой Cursor с Glove80 (`../glove80`). Glove80 kanata не трогает.

- `kanata.kbd` — конфиг, на него смотрит симлинк `~/.config/kanata/kanata.kbd`.
- `launchd/` — автозапуск: демон драйвера и сама kanata. Путь к конфигу в `local.kanata.plist` прописан через `/Users/ikarenkov`: на маке с другим пользователем поправить.
- `scripts/` — установка по шагам.

# Раскладка

## Home row mods

A S D F / J K L ; — Ctrl Opt Cmd Shift / Shift Cmd Opt Ctrl, тайминги и защита от ложных срабатываний как на Glove80. Подробности в шапке `kanata.kbd`.

## Shift

- Оба Shift: тап — sticky Shift на 1 секунду до следующей клавиши, удержание — обычный Shift.
- Правый Cmd — Backspace, под большим пальцем, как на Glove80. Cmd справа — K (HRM).

## Cursor layer

Пока держишь левый Cmd. Левый Cmd + пробел остаётся Cmd+Space, левый Cmd + Tab — переключатель приложений: Cmd держится, пока не отпустишь левый Cmd.

| Ряд | Клавиши |
|---|---|
| Цифры | 1 Home, 2 PgDn, 3 PgUp, 4 End, 5 и 6 вставить без форматирования |
| Верхний | Tab Cmd+Tab, Q W E R ← ↓ ↑ →, T и Y вырезать, U Home, I PgUp, O PgDn, P End |
| Средний | A S D F Ctrl Opt Cmd Shift, G и H копировать, J K L ; ← ↑ ↓ →, `'` sticky Shift |
| Нижний | Z выделить всё, X строка, C слово (с Shift — влево), V и M назад, B и N вставить, `,` undo, `.` redo, `/` вперёд |

# Установка на новый мак

1. `zsh kanata/scripts/0-install-kanata.sh` — kanata из Homebrew и симлинк конфига.
2. `sudo zsh kanata/scripts/1-install-driver.sh` — драйвер Karabiner-DriverKit-VirtualHIDDevice 6.2.0 (этой версии требует kanata 1.12) и его демон. Разрешить драйвер: System Settings → General → Login Items & Extensions → Driver Extensions.
3. Пробный запуск: `sudo kanata -c ~/.config/kanata/kanata.kbd`. Терминалу нужны два доступа в Privacy & Security: **Input Monitoring** и **Device Control and Data Access** (в старых macOS — Accessibility). Выход — Ctrl+C или физические `lctl+spc+esc`. Окно Keyboard Setup Assistant про pqrs-устройство закрыть кнопкой Quit.
4. `sudo zsh kanata/scripts/3-enable-autostart.sh` — kanata в launchd. Те же два доступа выдать `/opt/homebrew/bin/kanata`. После `brew upgrade` macOS может держать старый путь: тогда удалить запись и добавить заново.

# Работа

- Проверить конфиг: `kanata --check -c kanata/kanata.kbd`.
- Перезапустить после правки: `sudo launchctl kickstart -k system/local.kanata`.
- Выключить: `sudo launchctl bootout system/local.kanata`.
- Лог: `/Library/Logs/Kanata/kanata.log`.
- Пауза (все клавиши обычные, слой `off`): `ikmac kbd pause`, снять — `ikmac kbd resume`, переключить — `ikmac kbd toggle`; там же `ikmac kbd status` (проверки) и `ikmac kbd reload` (перечитать конфиг). Без sudo: ikmac говорит с kanata по TCP, поэтому kanata должна быть запущена с `--port 127.0.0.1:5829` — в `launchd/local.kanata.plist` он уже есть, при ручном запуске добавить. Из Raycast — «Mac Modes» → «Keyboard (kanata)» и «Toggle Keyboard Remap».

# Karabiner-Elements

Не запускать одновременно с kanata: он захватывает клавиатуру и может вернуть свой драйвер 5.0.0 вместо 6.2.0. Деинсталлятор Karabiner удаляет и общий драйвер, после него снова пройти шаг 2.

# Картинки раскладки

`python3 kanata/scripts/draw_layout.py` рисует слои из `kanata.kbd` в `kanata/drawings/<слой>.svg` через [keymap-drawer](https://github.com/caksoylar/keymap-drawer) (`uv tool install keymap-drawer`). Цвета берутся с Glove80: клавиша MacBook красится так же, как клавиша с той же подписью горит на Glove80 (слои Cursor и Base). Рядом с каждым SVG кладётся PNG (его показывает Raycast-команда ikmac «Keyboard Layouts»). После правки `kanata.kbd` или цветов Glove80 перерисовать.
