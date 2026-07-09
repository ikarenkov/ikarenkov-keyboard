---
name: update-layout
description: Update the Glove80 keyboard layout (layer bindings, RGB, custom behaviors/device-tree) via the JSON workflow, verify in the browser, and keep the tracked layout.json snapshot in sync. Use when the user asks to change/add a key binding, update the layout, or sync the layout after edits to config/*.dtsi.
---

# Update Glove80 layout

Full procedure for changing the Glove80 layout (this repo) safely, using the JSON
round-trip tooling in `scripts/`. Read `CLAUDE.md` first for the underlying rules
(file-naming hygiene, `Custom` binding format, browser-verification quirks) — this
skill is the step-by-step application of those rules.

## 0. `layout.json` is the last *confirmed* state — `updated.json` is the working copy

`layout.json` (repo root, tracked in git) is the last known-good, browser-confirmed
layout. `updated.json` (gitignored) is the **working copy for the current editing
session** — an unconfirmed draft the user hasn't dragged into the UI and approved yet.

- If `updated.json` doesn't exist yet (fresh session / just absorbed into `layout.json`
  in step 6): base the first edit of the session on `layout.json`.
- If `updated.json` already exists (mid-session, e.g. the user asked for another tweak
  before confirming the previous one): base the next edit on `updated.json` directly,
  chaining onto it. **Do not restart from `layout.json`** — that silently discards
  whatever's already in `updated.json` and hasn't been absorbed yet (this happened once:
  arrow-color edits based on `layout.json` wiped out a not-yet-confirmed number-color
  edit that only existed in `updated.json`).
- Never ask the user for a "fresh export just in case" — read/edit these files directly.
  The UI is only where we send `updated.json` to import and visually verify, not a
  competing source of truth to reconcile against.

(Exception: if the user explicitly says they changed something directly in the UI
outside this workflow and wants it picked up, that's a distinct, explicitly-requested
sync — they give you a fresh export and it replaces `layout.json` wholesale. Don't
default to assuming this is needed.)

## 1. Make the edit

Pick the base file per step 0 (`layout.json` or, if mid-session, `updated.json`) — call
it `<base>` below.

- Key binding change: `python3 scripts/edit_layer_binding.py <base> "<Layer>" "<POSITION>" '<binding-json>'`
  (writes `<base> - edited.json` or similar). Remember the two binding formats from
  `CLAUDE.md` — anything referencing our aliases/custom behaviors needs the `Custom`
  wrapper. For several edits in one go, chain them: each call's output becomes the next
  call's input (see `edit_layer_binding.py`'s own output path, or pass an explicit output
  path) — don't round-trip through `build_import_json.py` between every single position.
- `.dtsi`-only change (RGB colors, behavior definitions, timing): no separate step,
  just edit `config/*.dtsi` directly first, then use `<base>` itself (unedited)
  as input to step 2 — it just needs the custom-code fields resynced.

## 2. Sync custom code + produce the import file

```sh
python3 scripts/build_import_json.py <base>                    # .dtsi-only change
# or
python3 scripts/build_import_json.py "<base> - edited.json"    # after key binding edit(s)
```

`build_import_json.py` prints the exact output filename it wrote. Then **immediately**,
per `CLAUDE.md`'s file-hygiene rule:

```sh
cp "<printed output filename>" updated.json
rm -f "<base> - edited.json" "<printed output filename>"   # intermediates only, never layout.json/updated.json themselves
```

Only `updated.json` should exist as the current import candidate.

## 3. Show the diff before asking to import

```sh
python3 scripts/diff_layout.py layout.json updated.json
```

Summarize the result for the user in plain language (which layer/position changed,
and/or that custom_devicetree/custom_defined_behaviors were resynced) — don't just
dump the raw output.

## 4. Ask the user to import

Tell them to drag `updated.json` into `https://my.moergo.com/glove80/#/workspace`
("Drag and drop JSON backup"). You cannot upload the file yourself (sandboxed —
`file_upload` only works on files explicitly shared with the session).

## 5. Verify via browser (Chrome MCP)

Once they confirm: use `mcp__claude-in-chrome__*` tools to check the imported
state directly rather than taking their word for it if the change is non-trivial:

1. `list_connected_browsers` (should already show a connected, logged-in Chrome).
2. Navigate to `https://my.moergo.com/glove80/#/workspace`.
3. Click the specific key position on the canvas (use screenshots to find
   coordinates; the bottom-left status bar shows the position name like `LH T5`
   to confirm you clicked the right one).
4. Read the right-side panel's **BEHAVIOR** field, compare against what was intended.

Remember: reloading the page does NOT reset the Workspace draft — it persists.
To see a new import take effect you need an actual new drag & drop, not a reload.

## 6. Once confirmed working: update the tracked snapshot

```sh
cp updated.json layout.json
```

Ask before committing (`git add layout.json config/*.dtsi && git commit ...`) —
don't commit without being asked, per standing project rules.

## 7. Clean up

Remove `updated.json` once `layout.json` has absorbed it (or leave it — it's
gitignored either way, just don't let it go stale and get re-imported by mistake
later, per the file-hygiene rule).
