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

`layout.json` в корне репозитория — трекаемый в git снэпшот текущей раскладки (обновляется
после каждого подтверждённого импорта). Подробные правила работы с этим — в
[CLAUDE.md](CLAUDE.md) и скилле `.claude/skills/update-layout/`; при запросе на изменение
bind'а клавиши эта автоматика используется сама.

[`scripts/build_import_json.py`](scripts/build_import_json.py) берёт **свежий** экспорт из
редактора и подставляет в него актуальное содержимое обоих `.dtsi`-файлов — результат готов
для обратного импорта, руками копипастить два текстовых поля не нужно.

```sh
python3 scripts/build_import_json.py "мой-свежий-экспорт.json"
# -> "мой-свежий-экспорт - import ready.json"
```

**Важно:** скрипт трогает только `custom_devicetree`/`custom_defined_behaviors`. `layers`
(реальные бинды клавиш) он берёт из входного файла как есть и никогда не редактирует —
источник истины для раскладки клавиш остаётся сам UI-редактор, а не JSON-снэпшот. Поэтому
экспорт должен быть **свежим** (сделан прямо перед запуском скрипта), иначе можно случайно
откатить импортом изменения раскладки, сделанные в браузере после старого экспорта.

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
