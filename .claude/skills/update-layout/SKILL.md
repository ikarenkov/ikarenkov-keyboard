---
name: update-layout
description: Update the Glove80 keyboard layout (layer bindings, RGB, custom behaviors/device-tree) via the JSON workflow, verify in the browser, and commit the result. Use when the user asks to change/add a key binding, update the layout, or sync the layout after edits to config/*.dtsi.
---

# Update Glove80 layout

Full procedure for changing the Glove80 layout (this repo) safely, using the JSON
round-trip tooling in `scripts/`. Read `CLAUDE.md` first for the underlying rules
(`Custom` binding format, browser-verification quirks) — this skill is the
step-by-step application of those rules.

**All paths and commands below are relative to `glove80/` — `cd glove80` first.**
The repo root also holds `kanata/` (MacBook built-in keyboard); this skill does not touch it.

## 0. One layout file, and git is the safety net

`layout.json` (repo root, tracked) is the **only** layout file. There is no separate
working copy: edits land in `layout.json` directly, and git supplies every
distinction the old two-file scheme tried to encode by hand.

| Question | Answer |
|---|---|
| Last confirmed state? | `HEAD:layout.json` |
| Current unconfirmed draft? | the working tree — i.e. uncommitted changes |
| What is about to be imported? | `python3 scripts/diff_layout.py` |
| Throw the draft away? | `git checkout layout.json` |

Consequences worth internalising:

- **Several edits in a row just chain.** Each reads the file the previous one wrote.
  The old trap — "base the next edit on `updated.json`, not `layout.json`", which
  once silently wiped an unconfirmed change — is gone by construction.
- **Never write intermediate `*.json` into the repo root.** Route them through the
  session scratchpad and land only the final result on `layout.json`. `.gitignore`
  ignores `*.json` except `layout.json`, so a stray intermediate is invisible to git
  and easy to hand the user by mistake — which is exactly how the old confusion
  started.
- **Never ask the user for a "fresh export just in case."** Read and write
  `layout.json` directly. The UI is where we send it to import and verify, not a
  competing source of truth to reconcile against.

(Exception: if the user says they changed something in the UI *outside* this
workflow and wants it picked up, that is an explicit sync — they supply a fresh
export, it replaces `layout.json` wholesale, and it gets committed as its own step
before any new edits are layered on top.)

## 1. Make the edit

`$SCRATCH` below is the session scratchpad directory, never a path inside the repo.

- **Key binding change** — `edit_layer_binding.py` takes an optional output path.
  Point it at a scratch file, and chain calls for several positions:

  ```sh
  python3 scripts/edit_layer_binding.py layout.json "<Layer>" "<POSITION>" '<binding-json>' "$SCRATCH/step1.json"
  python3 scripts/edit_layer_binding.py "$SCRATCH/step1.json" "<Layer>" "<POSITION>" '<binding-json>' "$SCRATCH/step2.json"
  ```

  Remember the two binding formats from `CLAUDE.md` — anything referencing our
  aliases or custom behaviors needs the `Custom` wrapper.

- **`.dtsi`-only change** (RGB colors, behavior definitions, timings) — edit
  `config/*.dtsi` directly. There is no step 1 output; go straight to step 2 with
  `layout.json` itself as the input.

- **Structural change** (inserting or reordering a layer, bulk rebinding) — the
  per-position scripts don't cover it. Write a one-off script in `$SCRATCH`, not in
  `scripts/`; `scripts/` holds the reusable tools only. Inserting a layer shifts
  every higher index, so check for numeric layer references (`&tog 2`, `&mo 3`) in
  bindings and convert them to the editor's auto-generated `LAYER_<Name>` symbols.

## 2. Sync the custom code back into layout.json

`build_import_json.py` reads its input fully before opening the output, so writing
straight onto `layout.json` is safe:

```sh
python3 scripts/build_import_json.py "$SCRATCH/step2.json" layout.json   # after binding edits
python3 scripts/build_import_json.py layout.json layout.json             # .dtsi-only change
```

This step is **not** optional even when only bindings changed — it is what copies
the two `.dtsi` files into the JSON's `custom_devicetree` /
`custom_defined_behaviors` fields.

## 3. Check references, then show the diff

```sh
python3 scripts/check_references.py
python3 scripts/diff_layout.py
```

`check_references.py` catches three things the editor stays quiet about: dangling
`&behavior` references, modifier functions smuggled into a plain `&kp`, and icon
names the editor does not ship (it bundles ~100 curated SVGs, not FontAwesome —
an unknown name renders as a question mark and only your eyes will catch it).
**Run it whenever a behavior was deleted or renamed, or an icon was added** — the
Layout Editor happily keeps a binding pointing at a behavior that no longer
exists, and the failure only surfaces much later as

```
devicetree error: /keymap/layer_Lower: undefined node label 'extend_word_left'
```

Grepping the raw `layout.json` is not a substitute: the file embeds the whole
`.dtsi` text in `custom_defined_behaviors`, so a name always appears to be
"present" even when nothing but a stale comment mentions it. This exact
mis-check has already shipped one broken build. Check the *bindings*, which is
what the script does.

With no arguments it compares `HEAD:layout.json` against the working file — the
pending change, which is exactly what is about to be imported. It also accepts
explicit files or revisions (`diff_layout.py HEAD~3 layout.json`).

Summarize it in plain language (which layer and position changed, and/or that the
custom code was resynced) — don't dump the raw output at the user.

## 4. Ask the user to import

Tell them to drag `layout.json` into `https://my.moergo.com/glove80/#/workspace`
("Drag and drop JSON backup"). You cannot upload it yourself — the sandbox blocks
`file_upload` for paths outside explicitly shared folders.

**Routine step, easy to forget: after importing, set Settings → Advanced Settings →
Firmware Version to the custom build from
[moergo-sc/zmk#36](https://github.com/moergo-sc/zmk/pull/36) (per-key RGB).** The
firmware choice is not stored in the backup JSON, so an import cannot carry it.
Forgetting it fails the build with `undefined symbol EXPERIMENTAL_RGB_LAYER` — fix
the firmware selection, don't delete the parameter.

Reading a compile log: a devicetree problem in our `.dtsi` fails *before*
`Generated zephyr.dts`. Anything after that line is Kconfig or C, not our keymap.
Note that unknown devicetree properties are silently ignored rather than erroring,
so a clean DTS stage does not prove a property is supported.

## 5. Verify via browser (Chrome MCP)

Once they confirm, check the imported state directly rather than taking their word
for it, if the change is non-trivial:

1. `list_connected_browsers` (should already show a connected, logged-in Chrome).
2. Navigate to `https://my.moergo.com/glove80/#/workspace`.
3. Click the specific key position on the canvas (use screenshots to find
   coordinates; the bottom-left status bar shows the position name like `LH T5`
   to confirm you clicked the right one).
4. Read the right-side panel's **BEHAVIOR** field, compare against what was intended.

Remember: reloading the page does NOT reset the Workspace draft — it persists. To
see a new import take effect you need an actual new drag & drop, not a reload.

## 6. Commit — that is what "confirmed" now means

```sh
git add layout.json config/*.dtsi
git commit
```

The commit is what promotes a draft to confirmed state, so it is no longer optional
bookkeeping. Still ask before committing, per standing project rules — but do ask,
rather than leaving a verified change sitting uncommitted.

Redraw the pictures in the same commit — skill `draw-layout` (`.claude/skills/draw-layout/`).

If it did **not** work, revert instead:

```sh
git checkout layout.json config/*.dtsi
```

and tell the user the tree is back to the last confirmed state.
