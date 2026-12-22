# SPDX-License-Identifier: MIT

"""
Resource manager for the addon.

Provides the Resources class to handle icon registration with FreeCAD's GUI system.
Uses importlib.resources for path resolution, so it works the same whether the addon
was installed as a plain folder or imported from a zip.

Usage from init_gui.py:
    from .resources import Resources
    Resources.gui_register_icons()
"""

import importlib
import importlib.resources

from typing import ClassVar

import FreeCAD as App

try:
    from importlib.resources.abc import Traversable
except ImportError:
    from importlib.abc import Traversable


class Resources:
    """Addon LiveSectionAnalyzer resource manager"""

    _pkg: ClassVar[Traversable] = importlib.resources.files(__name__)
    _gui_icons_added: ClassVar[bool] = False

    @classmethod
    def icon(cls, path: str) -> str:
        """Resolve relative icon path to actual path in the module system"""
        base = cls._pkg / "icons"
        return str(base.joinpath(path))

    @classmethod
    def gui_register_icons(cls) -> bool:
        if not App.GuiUp:
            msg = f"{__name__}: Icon path cannot be added without Gui."
            raise RuntimeError(msg)

        if cls._gui_icons_added:
            return False

        icons = str(cls._pkg / "icons")
        App.Console.PrintLog(f"Installing {__name__}: icons={icons}\n")
        App.Gui.addIconPath(icons)
        cls._gui_icons_added = True
        return True
