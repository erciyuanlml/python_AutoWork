# -*- coding: utf-8 -*-
"""Runtime helpers: venv auto-restart, safe pause."""
import os
import sys


def restart_in_venv(project_root, venv_subpath=None):
    """Restart the current script with the project virtual environment if it exists.

    Args:
        project_root: Root directory of the project.
        venv_subpath: Relative path from project_root to the virtual env.
                      Defaults to ``.venv``.
    """
    if venv_subpath is None:
        venv_subpath = ".venv"

    if os.environ.get("MAILAUTO_NO_VENV_RESTART") == "1":
        return
    if os.environ.get("MAILAUTO_VENV_ACTIVE") == "1":
        return

    venv_python = os.path.join(project_root, venv_subpath, "Scripts", "python.exe")
    if not os.path.exists(venv_python):
        return

    current = os.path.normcase(os.path.abspath(sys.executable))
    target = os.path.normcase(os.path.abspath(venv_python))
    if current == target:
        return

    env = os.environ.copy()
    env["MAILAUTO_VENV_ACTIVE"] = "1"
    os.execve(venv_python, [venv_python, os.path.abspath(sys.argv[0]), *sys.argv[1:]], env)


def pause(message="Press Enter to exit..."):
    """Pause for double-click users, but do not crash in non-interactive runs."""
    if sys.stdin is None:
        return
    try:
        input(message)
    except (EOFError, OSError, RuntimeError):
        return
