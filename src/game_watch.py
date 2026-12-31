"""Close the assistant when the game process it watched is no longer running."""
import psutil


def alive(identity):
    """A hidden or re-created window does not matter; only the process does."""
    _, pid, created = identity
    try:
        process = psutil.Process(pid)
        return process.is_running() and process.create_time() == created
    except psutil.Error:
        return False


class Watch:
    """Remember the game process of this session and spot when it is gone."""

    def __init__(self, grace=2):
        self.identity = None
        self.misses = 0
        self.grace = grace

    def closed(self, identity):
        """True once the remembered game process was missing for `grace` checks."""
        if identity:
            self.identity = identity
            self.misses = 0
            return False
        if not self.identity:
            return False
        if alive(self.identity):
            self.misses = 0
            return False
        self.misses += 1
        if self.misses < self.grace:
            return False
        self.identity = None
        return True
