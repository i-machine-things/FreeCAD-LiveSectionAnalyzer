# SPDX-License-Identifier: MIT

"""Puts the command on a 'Live Section' toolbar shown in every workbench.

Spike finding: FreeCAD's newer Gui.addWorkbenchManipulator() / modifyToolBars() can only
append a command to a toolbar a workbench already defines (confirmed by testing against
"File", which worked, and a brand-new toolbar name, which did not get created at all - no
new QToolBar appeared, total count unchanged). So it cannot reproduce the macro's single
toolbar shared across every workbench.

What actually creates that is the lower-level user parameter FreeCAD's own
Tools -> Customize -> Toolbars uses (User parameter:BaseApp/Workbench/Global/Toolbar) -
the same mechanism src/toolbar.py already relies on for the macro. This module does the
same thing, simplified because there is no "custom macro command" indirection to manage:
the command is already permanently registered by commands/run_command.py.

The real win over the macro: ensure_toolbar_installed_at_startup() runs from init_gui.py,
i.e. at FreeCAD startup, before the user has done anything - the macro can only act once
something has run it at least once (see src/toolbar.py's ensure_toolbar_auto_installed(),
which waits for the first Macro -> Run Macro).

Known rough edge of running both distributions on the same machine during this spike: the
macro's own in-panel "+/- Toolbar" button (src/panel.py) manages a toolbar group by this
same name, but a different (dynamically created "custom macro command") command id. Since
toolbar_installed() below only checks the group name, the two can step on each other. A
real conversion would drop the macro's own toggle in favor of this one.
"""

import FreeCAD as App
import FreeCADGui as Gui

from .commands import RunCommand

TOOLBAR_NAME = "Live Section"
_TOOLBAR_PARAM = "User parameter:BaseApp/Workbench/Global/Toolbar"
_PREF_PARAM = "User parameter:BaseApp/Preferences/Mod/LiveSectionAnalyzer"


def _toolbar_group():
    root = App.ParamGet(_TOOLBAR_PARAM)
    for g in root.GetGroups():
        if App.ParamGet(f"{_TOOLBAR_PARAM}/{g}").GetString("Name") == TOOLBAR_NAME:
            return g
    return None


def toolbar_installed() -> bool:
    return _toolbar_group() is not None


def install_toolbar() -> None:
    if _toolbar_group() is not None:
        return
    root = App.ParamGet(_TOOLBAR_PARAM)
    n = 1
    while f"Custom_{n}" in root.GetGroups():
        n += 1
    grp = App.ParamGet(f"{_TOOLBAR_PARAM}/Custom_{n}")
    grp.SetString("Name", TOOLBAR_NAME)
    grp.SetBool("Active", True)
    grp.SetString(RunCommand.Name, "FreeCAD")


def uninstall_toolbar() -> None:
    g = _toolbar_group()
    if g is not None:
        App.ParamGet(_TOOLBAR_PARAM).RemGroup(g)


def ensure_toolbar_installed_at_startup() -> None:
    """Called once from init_gui.py, every FreeCAD startup. Respects a user removal,
    tracked the same way the macro tracks its own one-shot auto-install."""
    pref = App.ParamGet(_PREF_PARAM)
    if pref.GetBool("ToolbarRemovedByUser", False):
        return
    if not toolbar_installed():
        install_toolbar()
    try:
        Gui.activeWorkbench().reloadActive()
    except Exception:
        pass
