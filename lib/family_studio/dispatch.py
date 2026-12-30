"""Work queue between the modeless window and Revit (FSP-007).

A modeless window must not call the Revit API from its own events. It puts
work on this queue and raises one ``ExternalEvent``; Revit then calls
``run_next`` on its main thread, where the work may use the API.
``revit_dispatch.RevitDispatcher`` connects the queue to the event.

Host-independent, so the queue rules are tested without Revit:

- Work runs one item at a time, in the order requested.
- While work is queued or running the window is busy; it should disable
  actions that start more Revit work.
- An error in one item is passed to its ``done`` callback and never stops
  the queue.
"""


class Work(object):
    """One piece of Revit work.

    Attributes:
        name: Short description, for the status line.
        run: ``run(revit_app)`` returning a result; runs on Revit's thread.
        done: Optional ``done(result, error)`` called after ``run``.
    """

    def __init__(self, name, run, done=None):
        self.name = name
        self.run = run
        self.done = done


class WorkQueue(object):
    """First-in, first-out queue of ``Work``.

    Args:
        raise_event: Callable that asks Revit to call ``run_next`` soon
            (``ExternalEvent.Raise``). Called once per queued item.
    """

    def __init__(self, raise_event):
        self._raise = raise_event
        self._pending = []
        self.running = None
        self.closed = False

    @property
    def busy(self):
        return self.running is not None or bool(self._pending)

    @property
    def pending_names(self):
        return [work.name for work in self._pending]

    def submit(self, name, run, done=None):
        """Queue work and ask Revit to run it. Returns False when closed."""
        if self.closed:
            return False
        self._pending.append(Work(name, run, done))
        self._raise()
        return True

    def run_next(self, revit_app):
        """Run the oldest queued work. Called on Revit's main thread."""
        if not self._pending:
            return None
        work = self._pending.pop(0)
        self.running = work
        result, error = None, None
        try:
            result = work.run(revit_app)
        except Exception as exc:  # reported to the caller, never raised
            error = exc
        finally:
            self.running = None
        if work.done is not None:
            try:
                work.done(result, error)
            except Exception:
                pass  # a window callback must not break Revit's event
        return work

    def finish(self, name, run, done=None):
        """Drop queued work, run one last item, then refuse new work.

        Used when the window closes: cleanup such as closing libraries must
        still run on Revit's thread.
        """
        del self._pending[:]
        self.submit(name, run, done)
        self.closed = True

    def close(self):
        """Refuse new work and drop queued work (window closing)."""
        self.closed = True
        dropped = len(self._pending)
        del self._pending[:]
        return dropped
