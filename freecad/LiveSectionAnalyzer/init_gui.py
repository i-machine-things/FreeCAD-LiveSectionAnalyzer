# SPDX-License-Identifier: MIT

"""
GUI entry point for the addon.

This file is imported by FreeCAD after __init__.py when the GUI is available.
It runs only in GUI mode and is the place for GUI-related initialization:
registering commands, toolbars and icons.

FreeCAD loading sequence:
    1. freecad.LiveSectionAnalyzer.__init__.py (headless, always runs)
    2. freecad.LiveSectionAnalyzer.init_gui.py (GUI only, runs when GUI is available)

Keep this file fast - it runs on every FreeCAD GUI startup.
"""

from .resources import Resources
from .commands import RunCommand
from . import toolbar

# Install icons
Resources.gui_register_icons()

# Install the command
RunCommand.Install()

# Put the command on a "Live Section" toolbar shown in every workbench (see
# toolbar.py for why this isn't done with Gui.addWorkbenchManipulator()).
toolbar.ensure_toolbar_installed_at_startup()
