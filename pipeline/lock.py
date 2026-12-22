"""One pipeline command at a time. The operating system drops the lock if the command dies."""
import contextlib
import sys

from pipeline import config

if sys.platform == "win32":
    import msvcrt

    def _take(handle):
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)

    def _drop(handle):
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
else:
    import fcntl

    def _take(handle):
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _drop(handle):
        fcntl.flock(handle, fcntl.LOCK_UN)


class Locked(Exception):
    pass


def path():
    return config.WORKSPACE_ROOT / "pipeline.lock"


@contextlib.contextmanager
def held(command):
    """Hold the lock while a command runs; raise Locked if another command holds it."""
    target = path()
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "a+b") as handle:
        if handle.seek(0, 2) == 0:
            handle.write(b"\0")  # a locked byte must exist
            handle.flush()
        try:
            _take(handle)
        except OSError as error:
            raise Locked(f"another pipeline command is running (lock file {target})") from error
        try:
            yield
        finally:
            _drop(handle)
