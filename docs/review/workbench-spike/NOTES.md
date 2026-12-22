# Spike: proper FreeCAD addon instead of a macro

Prompted by [upstream issue #7](https://github.com/sedatkrn/FreeCAD-LiveSectionAnalyzer/issues/7)
("Addon structure improvements") and a side-effect of fixing
[issue #9](https://github.com/sedatkrn/FreeCAD-LiveSectionAnalyzer/issues/9): a macro has no
"on install" hook, so the best we could do there was auto-install the toolbar button on the
macro's first run. This spike asks whether a real FreeCAD addon does better, and tries it instead
of just reasoning about it.

**Does not touch `src/`, `macro/`, or `tools/build_macro.py`.** The macro build and its tests are
unaffected; this adds a second, independent distribution under `freecad/LiveSectionAnalyzer/`
that reuses the built macro as its implementation (see `commands/run_command.py`).

## What was built

Following the official [FreeCAD/Addon-Template](https://github.com/FreeCAD/Addon-Template)
structure (native namespace package, no root `InitGui.py`/`Init.py`):

```
freecad/LiveSectionAnalyzer/
├── __init__.py          headless entry point (always runs)
├── init_gui.py           GUI entry point (runs once, at FreeCAD startup)
├── version.py
├── toolbar.py            puts the command on a toolbar shown in every workbench
├── commands/
│   ├── __init__.py
│   └── run_command.py    the Gui.Command; Activated() execs macro/LiveSectionAnalyzer.FCMacro
└── resources/
    ├── __init__.py       icon path registration
    └── icons/LiveSectionAnalyzer.png
```

## Result: yes, this solves issue #9 properly

Tested by launching real FreeCAD 26.3 with `freecad -M <repo>` (no install, no symlink into
`Mod/`, no prior run of anything) and checking state *before* touching any UI:

- `"LiveSectionAnalyzer_Run" in Gui.Command.listAll()` → `True` at startup.
- A **Live Section** toolbar with our icon exists before any command is run
  ([01_toolbar_at_startup.png](01_toolbar_at_startup.png),
  close-up: [03_toolbar_closeup.png](03_toolbar_closeup.png)).
- Running the command via `Gui.runCommand("LiveSectionAnalyzer_Run")` (what clicking the
  toolbar button does) opens the real panel and sections the demo box/cylinder correctly
  ([02_panel_after_command.png](02_panel_after_command.png)).

This is strictly better than the macro's fix for #9: no first run required at all, not even once
— `init_gui.py` runs on every FreeCAD startup, which is as close to "on install" as FreeCAD's
addon loading gets.

## Finding: `Gui.addWorkbenchManipulator()` can't create a new shared toolbar

The modern, documented way to inject a command into every workbench's UI is a
`WorkbenchManipulator` (`modifyToolBars()` returning `{"append": cmd, "toolBar": name}`,
reapplied by FreeCAD on every workbench activation). I tried this first; it was removed again
after testing because of what the test showed:

- Appending our command to an *existing* toolbar (`"File"`) worked immediately.
- Appending to a brand-new name (`"Probe New"`) did **not** create a toolbar — total toolbar
  count on the main window was unchanged, and no `QToolBar` with that title appeared.

Grepping the entire shipped FreeCAD 26.3 install for `modifyToolBars` turned up exactly one
real example (`Mod/BIM/nativeifc/ifc_status.py`), and it only appends to the existing `"File"`
toolbar too — no shipped addon uses this API to create a new one either.

So a dedicated, cross-workbench **Live Section** toolbar still needs the same low-level
mechanism the macro already uses (`User parameter:BaseApp/Workbench/Global/Toolbar`, what
`Tools -> Customize -> Toolbars` edits) — just invoked from `init_gui.py` at startup instead of
from the macro's first run. That's what `toolbar.py` does here.

## Known rough edges (fine for a spike, not for a real conversion)

- `commands/run_command.py` execs `macro/LiveSectionAnalyzer.FCMacro` instead of importing real
  modules. `src/*.py` currently assumes one shared namespace (that's what `build_macro.py` pastes
  together); a real conversion would give each `src/` file its own imports and drop the `exec()`.
- The macro's own in-panel **+/- Toolbar** button (`src/panel.py`, still present since this
  branch is off `main`, before the #9 fix) manages a toolbar group by the same name
  (`"Live Section"`) but a different, dynamically-created command id. Running both the macro
  and this addon on the same machine, the panel's button can step on the addon's toolbar group
  (`toolbar_installed()` only checks the group name). A real conversion would drop the macro's
  own toggle in favor of this one rather than run both.
- `package.xml` was **not** changed (still declares `<macro>` only) — this was tested via
  `freecad -M <repo>`, not through the Addon Manager. Submitting this for real would need an
  `<other/>` (or similar) content entry, per the template's convention for addons without a
  dedicated workbench tab.
- Dev-tooling scaffolding the template also generates (`pyproject.toml`, `pixi.toml`, `.ruff.toml`,
  translations, `LICENSE-Code`/`LICENSE-Assets` split) was skipped — not relevant to answering
  "does the loading mechanism work."

## How to reproduce

```
"C:\Program Files\FreeCAD 26.3\bin\freecad.exe" -M "<path to this repo>"
```

Then check the Python console: `"LiveSectionAnalyzer_Run" in Gui.Command.listAll()` should be
`True`, and a **Live Section** toolbar should already be visible, with nothing else done first.
