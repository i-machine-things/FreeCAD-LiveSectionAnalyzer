# SPDX-License-Identifier: MIT

"""The Live Section Analyzer command.

Spike only: reuses macro/LiveSectionAnalyzer.FCMacro (built from src/ by
tools/build_macro.py) as-is instead of re-splitting src/ into a proper package with
real imports between modules. src/ assumes one shared namespace (that's what
build_macro.py pastes together); a real conversion would give each src/ file its own
imports and drop this exec(). Good enough to test whether the init_gui.py /
WorkbenchManipulator loading path actually solves issue #9 (toolbar present at
FreeCAD startup, no macro run needed first).
"""

from typing import ClassVar

import FreeCAD as App

from ..resources import Resources

translate = App.Qt.translate

_HERE_PKG = __name__.rsplit(".", 2)[0]  # freecad.LiveSectionAnalyzer


def _macro_source_path():
    import importlib.resources
    import os

    pkg_dir = str(importlib.resources.files(_HERE_PKG))
    # freecad/LiveSectionAnalyzer/ -> repo root -> macro/LiveSectionAnalyzer.FCMacro
    repo_root = os.path.dirname(os.path.dirname(pkg_dir))
    return os.path.join(repo_root, "macro", "LiveSectionAnalyzer.FCMacro")


class RunCommand:
    """Runs the macro's code in-process, the same as Macro -> Run Macro would."""

    Name: ClassVar[str] = "LiveSectionAnalyzer_Run"
    _last_globals: ClassVar[dict] = None

    def GetResources(self) -> dict:
        return {
            "Pixmap": Resources.icon("LiveSectionAnalyzer.png"),
            "MenuText": translate("LiveSectionAnalyzer", "Live Section Analyzer"),
            "ToolTip": translate(
                "LiveSectionAnalyzer", "Interactive section view (Live Section Analyzer)"
            ),
        }

    def Activated(self) -> None:
        path = _macro_source_path()
        try:
            with open(path, encoding="utf-8") as fh:
                code = fh.read()
        except OSError as e:
            App.Console.PrintError(
                f"Live Section Analyzer: could not read {path}: {e}\n"
                "Run tools/build_macro.py first.\n"
            )
            return
        g = {"__file__": path, "__name__": "__main__"}
        exec(compile(code, path, "exec"), g)
        RunCommand._last_globals = g

    def IsActive(self) -> bool:
        return App.ActiveDocument is not None

    @classmethod
    def Install(cls) -> None:
        if App.GuiUp:
            App.Gui.addCommand(cls.Name, cls())
