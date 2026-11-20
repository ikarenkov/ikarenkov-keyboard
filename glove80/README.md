# MoErgo Glove80 — моя конфигурация

Настройка клавиатуры [Glove80](https://www.moergo.com/) (беспроводная split-контурная, на ZMK).
Большинство раскладки настраивается через веб-редактор, а этот репозиторий хранит **кастомный код**
(Custom Device-Tree и Custom Defined Behaviors), который проще редактировать вручную.

## Мой сетап

- **Раскладка (Layout Editor):** https://my.moergo.com/glove80/#/layout/user/297b5632-5581-4d83-a77c-d7ca4877bdc4
- **База наработок:** [sunaku/glove80-keymaps](https://github.com/sunaku/glove80-keymaps)
  (сайт-зеркало: [sunaku.github.io/moergo-glove80-keyboard.html](https://sunaku.github.io/moergo-glove80-keyboard.html))
  — «Glorious Engrammer» keymap: слои в стиле Miryoku, home-row mods, magic/adjust-слой.
- **Прошивка:** кастомная сборка из [moergo-sc/zmk#36](https://github.com/moergo-sc/zmk/pull/36)
  — **покнопочная (per-key) RGB-подсветка** для индикации активного слоя.
  Выбирается прямо в настройках редактора (firmware из этого PR). Актуальный релиз v25 пока не ставил.
- **Браузер для настройки:** Safari.

## Где что лежит

| Файл | Куда вставляется в Layout Editor | Назначение |
|------|----------------------------------|------------|
| [`config/custom-defined-behaviors.dtsi`](config/custom-defined-behaviors.dtsi) | поле **Custom Defined Behaviors** | Кастомные ZMK-поведения (mod-morph, tap-dance, макросы). Инжектится внутрь root-нод. |
| [`config/custom-device-tree.dtsi`](config/custom-device-tree.dtsi) | поле **Custom Device-Tree** | Переопределение параметров существующих нод (`&mt`, `&caps_word` и т.п.). Инжектится на top-level. |

## Воркфлоу: JSON-импорт вместо копипаста

Layout Editor умеет экспортировать/импортировать весь layout как JSON — там же лежат
`custom_devicetree` и `custom_defined_behaviors` строками, plus реальная раскладка клавиш
(`layers`) и остальные метаданные.

`layout.json` в корне репозитория — **источник правды для раскладки** и единственный файл
раскладки. Правки идут прямо в него, а роль «черновик против подтверждённого» играет git:
рабочее дерево — ещё не проверенная правка, `HEAD` — состояние, подтверждённое в браузере.
Откат — `git checkout layout.json`. Подробные правила — в [CLAUDE.md](CLAUDE.md) и скилле
`.claude/skills/update-layout/`; при запросе на изменение bind'а клавиши эта автоматика
используется сама.

[`scripts/build_import_json.py`](scripts/build_import_json.py) подставляет в раскладку
актуальное содержимое обоих `.dtsi`-файлов — руками копипастить два текстовых поля в
редакторе не нужно. Он читает вход целиком до открытия выхода, поэтому писать можно прямо
поверх исходника:

```sh
python3 scripts/build_import_json.py layout.json layout.json
python3 scripts/diff_layout.py    # что изменилось против последнего коммита
```

**Важно:** скрипт трогает только `custom_devicetree`/`custom_defined_behaviors`, а `layers`
переносит из входного файла как есть. Менять бинды — задача
[`edit_layer_binding.py`](scripts/edit_layer_binding.py).

## Шпаргалка по кастомному коду

### Custom Defined Behaviors
Определения внутри блока `behaviors { }`. Пример mod-morph:

```dts
behaviors {
    gresc: grave_escape {
        compatible = "zmk,behavior-mod-morph";
        #binding-cells = <0>;
        bindings = <&kp ESC>, <&kp GRAVE>;
        mods = <(MOD_LGUI|MOD_LSFT|MOD_RGUI|MOD_RSFT)>;
    };
};
```

Привязка к клавише: в редакторе клавиши выбрать **«Custom pseudo-behavior»** и указать `&gresc`.

**Автогенерируемые символы** (использовать вместо хардкода — переживут переименование слоёв/позиций):
- Слои: `LAYER_<ИмяСлоя>` (напр. `LAYER_Lower`)
- Позиции клавиш: `POS_LH_<..>` / `POS_RH_<..>` (напр. `POS_LH_T1`)

### Custom Device-Tree
Инжектится на верхнем уровне — основное назначение переопределять параметры существующих нод через `&label`:

```dts
&mt {
    tapping-term-ms = <400>;
};

&caps_word {
    continue-list = <UNDERSCORE MINUS>;
};
```

> Определять новые behaviors здесь **не рекомендуется** — для этого есть Custom Defined Behaviors.

### RGB-подсветка (из PR #36)
Новые bindings, доступные с кастомной прошивкой:

| Binding | Назначение |
|---------|-----------|
| `&ug COLOR` | задать цвет underglow напрямую |
| `&ug_nl COLOR_OFF COLOR_ON` | индикатор NumLock |
| `&ug_cl COLOR_OFF COLOR_ON` | индикатор CapsLock |
| `&ug_sl COLOR_OFF COLOR_ON` | индикатор ScrollLock |
| `&trans` | берёт цвет следующего видимого RGB-слоя в стеке |

Для индикаторов на split-клавиатуре нужен `CONFIG_ZMK_SPLIT_PERIPHERAL_HID_INDICATORS`.
Для батареи полезен `ZMK_RGB_UNDERGLOW_AUTO_OFF_IDLE` (гасит подсветку по таймауту простоя).

## Полезные ссылки

- [MoErgo Docs — Custom Defined Behaviors](https://docs.moergo.com/layout-editor-guide/advanced-usage-custom-defined-behaviors/)
- [MoErgo Docs — Custom Device-Tree](https://docs.moergo.com/layout-editor-guide/advanced-usage-custom-device-tree/)
- [Официальный glove80-zmk-config](https://github.com/moergo-sc/glove80-zmk-config)
- [Документация ZMK](https://zmk.dev/docs)

## Картинки раскладки

`python3 scripts/draw_layout.py` (из `glove80/`) рисует слои из `layout.json` в `drawings/<слой>.svg` через [keymap-drawer](https://github.com/caksoylar/keymap-drawer) (`uv tool install keymap-drawer`). Слои сгруппированы в виды (`VIEWS` в скрипте, копия в `drawings/views.json`): `typing` — Base, Cursor, Symbol, Number, Lower, Function; `gaming` — Gaming, где прозрачные клавиши показаны клавишами Base; `system` — Magic. Клавиши раскрашены в те же цвета, что горят на клавиатуре: `scripts/rgb_colors.py` читает per-key RGB из `config/custom-device-tree.dtsi`. `--combined` рисует сводную картинку `drawings/combined-typing.svg`, у каждого слоя на клавише свой ряд и свой цвет подписи: сверху Cursor, посередине Base (у home row mods — сам модификатор, буквы бледные), снизу слева Symbol, снизу справа Number. Длинное слово снизу встаёт посередине нижнего ряда. Подписи клавиш — в словарях скрипта; новый алиас из `.dtsi` без подписи нарисуется как есть.
