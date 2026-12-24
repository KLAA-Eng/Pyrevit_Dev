"""In-memory session catalog of Family Studio items.

The catalog is rebuilt each session from the folder the user selects (owner
decision 2026-12-24); nothing here is persisted. Per-user data lives in
``user_store``.
"""
from family_studio import versions
from family_studio.models import KINDS


class LibrarySource(object):
    """One scanned library file and the outcome of reading it.

    Attributes:
        path: Full file path.
        source_kind: ``rfa`` or ``rvt``.
        saved_version: Saved Revit year, or None when unreadable.
        version_status: match/older/newer/unknown against the running Revit.
        loaded: True when the file's items were read into the catalog.
        skip_reason: Why the file's items were not read, or ''.
    """

    def __init__(self, path, source_kind, saved_version=None,
                 version_status=versions.UNKNOWN, loaded=False, skip_reason=''):
        self.path = path
        self.source_kind = source_kind
        self.saved_version = saved_version
        self.version_status = version_status
        self.loaded = loaded
        self.skip_reason = skip_reason


class SessionCatalog(object):
    """Items and sources gathered during one Family Studio session."""

    def __init__(self, running_version=None):
        self.running_version = running_version
        self._items = {}
        self._order = []
        self._sources = {}

    def __len__(self):
        return len(self._items)

    def clear(self):
        self._items = {}
        self._order = []
        self._sources = {}

    # Sources ---------------------------------------------------------------

    def add_source(self, path, source_kind, saved_version=None):
        """Register a scanned file and classify its version."""
        status = versions.classify(saved_version, self.running_version)
        source = LibrarySource(path, source_kind, saved_version, status)
        self._sources[path] = source
        return source

    def mark_source_loaded(self, path):
        self._sources[path].loaded = True
        self._sources[path].skip_reason = ''

    def mark_source_skipped(self, path, reason):
        self._sources[path].loaded = False
        self._sources[path].skip_reason = reason

    def sources(self):
        return [self._sources[path] for path in
                sorted(self._sources, key=lambda value: value.lower())]

    def version_summary(self):
        """Status-bar summary of version mismatches across sources."""
        file_versions = {}
        for source in self._sources.values():
            file_versions[source.path] = source.saved_version
        return versions.summarize_mismatches(file_versions, self.running_version)

    # Items -----------------------------------------------------------------

    def add(self, item):
        """Add or replace an item by key. Returns True when it was new."""
        key = item.key
        is_new = key not in self._items
        if is_new:
            self._order.append(key)
        self._items[key] = item
        return is_new

    def add_many(self, items):
        return sum(1 for item in items if self.add(item))

    def get(self, key):
        return self._items.get(key)

    def items(self, kind=None):
        """Items in insertion order, optionally restricted to one kind."""
        if kind is not None and kind not in KINDS:
            raise ValueError('Unknown item kind: {}'.format(kind))
        found = [self._items[key] for key in self._order]
        if kind is None:
            return found
        return [item for item in found if item.kind == kind]

    def counts(self):
        totals = dict((kind, 0) for kind in KINDS)
        for item in self._items.values():
            totals[item.kind] += 1
        return totals

    def remove_source_items(self, path):
        """Drop every item from one source (for a per-file rescan)."""
        doomed = [key for key in self._order
                  if self._items[key].source_path == path]
        for key in doomed:
            del self._items[key]
        self._order = [key for key in self._order if key in self._items]
        return len(doomed)
