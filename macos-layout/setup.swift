#!/usr/bin/env swift
// One command for the keyboard layout on a Mac: installs
// "Universal ikarenkov.bundle" and leaves exactly two input sources enabled,
// "English - Universal" and "Russian - Universal".
//
//   swift macos-layout/setup.swift            # install, update or fix
//   swift macos-layout/setup.swift --dry-run  # only show the plan
//
// The same command is the fix when ABC (or any other layout) shows up again:
// it is idempotent and changes nothing when everything is already in place.
//
// Steps:
//   1. Copy the bundle next to this script into ~/Library/Keyboard Layouts if
//      it is missing or differs, and register it with the Text Input Sources
//      API so it is usable without logging out.
//      Old copies with the same bundle identifier (the original
//      Universal.bundle, an earlier renamed copy) go to the Trash.
//   2. Enable both Universal layouts and switch to English.
//   3. Language switching keys: F19 selects the previous input source (the
//      Glove80 language key sends F19, Cmd+Space stays free for Raycast and
//      Ctrl+Space for IDE completion), and a tap of fn/Globe on the built-in
//      keyboard changes the input source.
//   4. Remove every other keyboard layout. macOS keeps one built-in
//      ASCII-capable layout (usually ABC) and refuses to disable it while it
//      is the only Apple one, so the script uses the workaround from the
//      tonsky/Universal-Layout README: enable Vietnamese Simple Telex, remove
//      ABC, remove Simple Telex.
//
// Only keyboard layouts are touched. Input methods (Japanese, Chinese,
// dictation and the like) stay as they are. No admin rights needed.

import Carbon
import Foundation

let keep = [
    "me.tonsky.keyboardlayout.universal.english-universal",
    "me.tonsky.keyboardlayout.universal.russian-universal",
]
let telexParent = "com.apple.inputmethod.VietnameseIM"
let telex = "com.apple.inputmethod.VietnameseIM.VietnameseSimpleTelex"

let dryRun = CommandLine.arguments.contains("--dry-run")

func sources(includeAllInstalled: Bool) -> [TISInputSource] {
    let filter = [kTISPropertyInputSourceCategory as String: kTISCategoryKeyboardInputSource as String]
    let list = TISCreateInputSourceList(filter as CFDictionary, includeAllInstalled)?.takeRetainedValue()
    return (list as? [TISInputSource]) ?? []
}

func property(_ source: TISInputSource, _ key: CFString) -> String? {
    guard let raw = TISGetInputSourceProperty(source, key) else { return nil }
    return Unmanaged<CFString>.fromOpaque(raw).takeUnretainedValue() as String
}

func id(_ source: TISInputSource) -> String { property(source, kTISPropertyInputSourceID) ?? "?" }

func installed(_ wanted: String) -> TISInputSource? {
    sources(includeAllInstalled: true).first { id($0) == wanted }
}

func enabledIDs() -> [String] { sources(includeAllInstalled: false).map(id) }

func run(_ action: String, _ wanted: String, _ call: (TISInputSource) -> OSStatus) {
    guard let source = installed(wanted) else {
        print("skip \(action) \(wanted): not installed")
        return
    }
    if dryRun {
        print("would \(action) \(wanted)")
        return
    }
    let status = call(source)
    print("\(action) \(wanted)\(status == noErr ? "" : ": error \(status)")")
}

// 1. Install the bundle and register it.
let bundleName = "Universal ikarenkov.bundle"
let source = URL(fileURLWithPath: #filePath).deletingLastPathComponent().appendingPathComponent(bundleName)
let layoutsDir = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Keyboard Layouts")
let target = layoutsDir.appendingPathComponent(bundleName)
let fm = FileManager.default
var replacedBundle = false
var notes: [String] = []

if !fm.fileExists(atPath: source.path) {
    print("Bundle not found next to the script: \(source.path)")
    exit(1)
}
if !fm.fileExists(atPath: target.path) || !fm.contentsEqual(atPath: source.path, andPath: target.path) {
    replacedBundle = fm.fileExists(atPath: target.path)
    if dryRun {
        print("would copy \(bundleName) to \(layoutsDir.path)")
    } else {
        try fm.createDirectory(at: layoutsDir, withIntermediateDirectories: true)
        if replacedBundle { try fm.removeItem(at: target) }
        try fm.copyItem(at: source, to: target)
        print("copied \(bundleName) to \(layoutsDir.path)")
    }
}
// Old copies of the same layout (the original Universal.bundle, an earlier
// renamed copy) share its identifier and clash with it: move them to the Trash.
let ourID = Bundle(url: source)?.bundleIdentifier
for dir in [layoutsDir, URL(fileURLWithPath: "/Library/Keyboard Layouts")] {
    let items = (try? fm.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil)) ?? []
    for item in items where item.pathExtension == "bundle" && item.lastPathComponent != bundleName {
        guard let other = Bundle(url: item)?.bundleIdentifier, other == ourID else { continue }
        if dir != layoutsDir {
            print("Old copy needs admin rights to remove: sudo rm -rf \"\(item.path)\"")
        } else if dryRun {
            print("would move old copy \(item.lastPathComponent) to the Trash")
        } else {
            try fm.trashItem(at: item, resultingItemURL: nil)
            replacedBundle = true
            print("moved old copy \(item.lastPathComponent) to the Trash")
        }
    }
}

if !dryRun && keep.contains(where: { installed($0) == nil }) {
    let status = TISRegisterInputSource(target as CFURL)
    print("register \(bundleName)\(status == noErr ? "" : ": error \(status)")")
}
let missing = dryRun ? [] : keep.filter { installed($0) == nil }
if !missing.isEmpty {
    print("macOS does not see yet: \(missing.joined(separator: ", ")).")
    print("Log out and back in, then run this script again.")
    exit(1)
}

// 2. Enable both and switch to English, so nothing we remove is the active one.
let enabledBefore = enabledIDs()
for wanted in keep where !enabledBefore.contains(wanted) {
    run("enable", wanted) { TISEnableInputSource($0) }
}
run("select", keep[0]) { TISSelectInputSource($0) }

// 3. Language switching keys.
// Symbolic hotkey 60 is "Select the previous input source"; F19 is virtual key
// 80, and macOS stores F-keys with the function-key flag (0x800000).
let hotkeysDomain = "com.apple.symbolichotkeys" as CFString
let f19 = ["enabled": true,
           "value": ["parameters": [65535, 80, 8388608], "type": "standard"]] as [String: Any]
var hotkeys = (CFPreferencesCopyAppValue("AppleSymbolicHotKeys" as CFString, hotkeysDomain) as? [String: Any]) ?? [:]
if !NSDictionary(dictionary: hotkeys["60"] as? [String: Any] ?? [:]).isEqual(to: f19) {
    if dryRun {
        print("would set F19 as \"Select the previous input source\"")
    } else {
        hotkeys["60"] = f19
        CFPreferencesSetAppValue("AppleSymbolicHotKeys" as CFString, hotkeys as CFDictionary, hotkeysDomain)
        CFPreferencesAppSynchronize(hotkeysDomain)
        // makes the running system pick up the new shortcut without logging out
        let activate = Process()
        activate.executableURL = URL(fileURLWithPath:
            "/System/Library/PrivateFrameworks/SystemAdministration.framework/Resources/activateSettings")
        activate.arguments = ["-u"]
        try? activate.run()
        activate.waitUntilExit()
        print("set F19 as \"Select the previous input source\"")
    }
}
// AppleFnUsageType: 0 Do Nothing, 1 Change Input Source, 2 Show Emoji & Symbols, 3 Start Dictation
let toolboxDomain = "com.apple.HIToolbox" as CFString
if (CFPreferencesCopyAppValue("AppleFnUsageType" as CFString, toolboxDomain) as? Int) != 1 {
    if dryRun {
        print("would set \"Press fn/Globe key to\" to Change Input Source")
    } else {
        CFPreferencesSetAppValue("AppleFnUsageType" as CFString, 1 as CFNumber, toolboxDomain)
        CFPreferencesAppSynchronize(toolboxDomain)
        notes.append("\"Press fn/Globe key to\" is now Change Input Source: log out and back in to apply it.")
        print("set \"Press fn/Globe key to\" to Change Input Source")
    }
}

// 4. Every other enabled keyboard layout goes.
let extras = sources(includeAllInstalled: false).filter { source in
    property(source, kTISPropertyInputSourceType) == (kTISTypeKeyboardLayout as String)
        && !keep.contains(id(source))
}.map(id)

func finish() -> Never {
    if replacedBundle && !dryRun {
        notes.append("Installed layouts changed: log out and back in so macOS loads them.")
    }
    notes.forEach { print($0) }
    exit(0)
}

if extras.isEmpty {
    print("Nothing to remove: only \(keep.joined(separator: " and ")) are enabled.")
    finish()
}

// 5. Simple Telex in, extras out, Simple Telex out (unless it was there before).
let telexWasEnabled = enabledBefore.contains(telex)
let telexParentWasEnabled = enabledBefore.contains(telexParent)
if !telexParentWasEnabled { run("enable", telexParent) { TISEnableInputSource($0) } }
if !telexWasEnabled { run("enable", telex) { TISEnableInputSource($0) } }
for extra in extras {
    run("disable", extra) { TISDisableInputSource($0) }
}
if !telexWasEnabled { run("disable", telex) { TISDisableInputSource($0) } }
if !telexParentWasEnabled { run("disable", telexParent) { TISDisableInputSource($0) } }

if dryRun { finish() }

// 6. Report what is left; fail if macOS kept something.
let left = sources(includeAllInstalled: false).filter { source in
    property(source, kTISPropertyInputSourceType) == (kTISTypeKeyboardLayout as String)
}.map(id)
print("Enabled keyboard layouts: \(left.joined(separator: ", "))")
let stillThere = left.filter { !keep.contains($0) }
if !stillThere.isEmpty {
    print("macOS kept: \(stillThere.joined(separator: ", ")). Remove it in System Settings > Keyboard > Input Sources.")
    exit(1)
}
finish()
