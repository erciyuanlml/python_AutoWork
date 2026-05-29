# -*- coding: utf-8 -*-
"""Execute VBS scripts via cscript.exe."""
import logging
import os
import subprocess

logger = logging.getLogger(__name__)


def execute_vbs(vbs_path: str, timeout: int = 120) -> bool:
    """Execute a VBS script via cscript.exe and clean up the temp file.

    Args:
        vbs_path: Full path to the .vbs file.
        timeout: Maximum execution time in seconds.

    Returns:
        True if cscript returned exit code 0, False otherwise.
        A non-zero exit code is treated as a warning (files may still have been
        saved before a COM cleanup error).
    """
    try:
        result = subprocess.run(
            ["cscript.exe", "//Nologo", vbs_path],
            capture_output=True,
            text=True,
            encoding="mbcs",
            errors="replace",
            timeout=timeout,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        output = "\n".join(part for part in [result.stdout, result.stderr] if part).strip()
        if output:
            print(output)
        if result.returncode == 0:
            return True
        print("[WARNING] VBS script returned non-zero exit code; output files may still be valid")
        return False
    except subprocess.TimeoutExpired:
        logger.warning("VBS execution timed out")
        return False
    except Exception as exc:
        logger.error("VBS execution failed: %s", exc)
        return False
    finally:
        try:
            if os.path.exists(vbs_path):
                os.unlink(vbs_path)
        except OSError:
            logger.warning("Failed to clean up VBS temp file: %s", vbs_path)
