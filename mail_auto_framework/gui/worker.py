# -*- coding: utf-8 -*-
"""Worker thread and stdout redirection for Tkinter GUI applications."""
import sys
import threading
import traceback


class OutputRedirector:
    """Context manager that tee's sys.stdout and sys.stderr into a queue for GUI display."""

    def __init__(self, msg_queue):
        self._queue = msg_queue
        self._original_stdout = None
        self._original_stderr = None
        self._buffer = ""

    def __enter__(self):
        self._original_stdout = sys.stdout
        self._original_stderr = sys.stderr
        sys.stdout = self
        sys.stderr = self
        return self

    def __exit__(self, *args):
        sys.stdout = self._original_stdout
        sys.stderr = self._original_stderr
        if self._buffer.strip():
            self._queue.put(("info", self._buffer.rstrip()))
        self._buffer = ""

    def write(self, text):
        if self._original_stdout:
            self._original_stdout.write(text)
        self._buffer += text
        while "\n" in self._buffer:
            line, self._buffer = self._buffer.split("\n", 1)
            if line.strip():
                self._queue.put(("info", line.strip()))

    def flush(self):
        if self._original_stdout:
            self._original_stdout.flush()


class WorkerThread(threading.Thread):
    """Run business logic off the main thread, forwarding output to the GUI."""

    def __init__(self, msg_queue, target, *args, **kwargs):
        super().__init__(daemon=True)
        self._queue = msg_queue
        self._target = target
        self._args = args
        self._kwargs = kwargs

    def run(self):
        import mail_auto_framework.runtime as _runtime

        _original_pause = _runtime.pause
        _runtime.pause = lambda *a, **kw: None

        try:
            with OutputRedirector(self._queue):
                result = self._target(*self._args, **self._kwargs)
            self._queue.put(("__done__", result if result is not None else True))
        except Exception:
            self._queue.put(("__done__", False))
            self._queue.put(("error", traceback.format_exc()))
        finally:
            _runtime.pause = _original_pause
