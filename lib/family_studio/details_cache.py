"""Per-user cache of family details (owner decision 2026-12-30).

Reading an ``.rfa`` family's category, types, and parameters takes 0.4-4 s
per family from the shared server, so the details are kept between sessions
in one versioned JSON file (default ``%LOCALAPPDATA%\\KLCode\\FamilyStudio\\
family_details_cache.json``). The file is local to the machine rather than
roaming, because it can always be rebuilt.

Each entry is keyed by the family's file path and remembers the size and
last-write time it was read at. A family whose size or time has changed is
treated as not cached, so it is read again; families no longer found in a
scanned folder can be dropped with ``prune``. Writes are atomic.
"""
import io
import json
import os

from family_studio.models import normalize_path
from family_studio.part_atom import FamilyDetails
from family_studio.user_store import APP_FOLDER, _replace_file

SCHEMA_VERSION = 1
FILE_NAME = 'family_details_cache.json'

# Network shares and some file systems round write times; treat times this
# close together as the same.
TIME_TOLERANCE_SECONDS = 2.0

try:
    _INTEGER_TYPES = (int, long)  # noqa: F821 (IronPython 2.7)
except NameError:
    _INTEGER_TYPES = (int,)


def default_cache_path(environ=None):
    """Return the default cache file path.

    Args:
        environ: Mapping of environment variables (defaults to os.environ).

    Returns:
        The path under ``LOCALAPPDATA``, else ``APPDATA``, else the home
        folder.
    """
    environ = os.environ if environ is None else environ
    base = (environ.get('LOCALAPPDATA') or environ.get('APPDATA') or
            os.path.expanduser('~'))
    return os.path.join(base, APP_FOLDER, FILE_NAME)


class FamilyDetailsCache(object):
    """Load, look up, update, and save cached family details.

    Attributes:
        path: JSON file location.
        read_only: True when the file was written by a newer Family Studio
            version; it is used but never overwritten.
        warnings: Messages for the UI about unreadable or newer files.
        dirty: True when there are changes that ``save`` has not written.
    """

    def __init__(self, path=None):
        self.path = path or default_cache_path()
        self.read_only = False
        self.warnings = []
        self.dirty = False
        self._entries = {}

    def __len__(self):
        return len(self._entries)

    def load(self):
        """Read the file. A missing or unreadable file means an empty cache.

        An unreadable file is replaced on the next save, because everything
        in it can be read again from the library.
        """
        self._entries = {}
        self.read_only = False
        self.warnings = []
        self.dirty = False
        if not os.path.exists(self.path):
            return self
        try:
            with io.open(self.path, 'r', encoding='utf-8') as handle:
                raw = json.load(handle)
            if not isinstance(raw, dict):
                raise ValueError('top level is not an object')
        except (IOError, OSError, ValueError) as error:
            self.warnings.append(
                'The family details cache could not be read ({}); family '
                'details will be read again.'.format(error))
            return self
        version = raw.get('schema_version', 0)
        if not isinstance(version, int) or version > SCHEMA_VERSION:
            self.read_only = True
            self.warnings.append(
                'The family details cache was saved by a newer version of '
                'Family Studio; it is used but not updated.')
        entries = raw.get('entries') or {}
        if isinstance(entries, dict):
            for key, entry in entries.items():
                if _valid_entry(entry):
                    self._entries[key] = entry
        return self

    def save(self):
        """Write the file atomically when there are changes.

        Returns:
            True when the file was written.
        """
        if self.read_only or not self.dirty:
            return False
        folder = os.path.dirname(self.path)
        if folder and not os.path.isdir(folder):
            os.makedirs(folder)
        temp_path = self.path + '.tmp'
        text = json.dumps({'schema_version': SCHEMA_VERSION,
                           'entries': self._entries},
        # COMPAT: IronPython 2.7's json fails on non-ASCII text (such as a
        # degree sign in a parameter value) unless ensure_ascii is False.
                          sort_keys=True, separators=(',', ':'),
                          ensure_ascii=False)
        with io.open(temp_path, 'w', encoding='utf-8') as handle:
            handle.write(text if isinstance(text, type(u''))
                         else text.decode('utf-8'))
        _replace_file(temp_path, self.path)
        self.dirty = False
        return True

    def get(self, path, size, modified):
        """Return cached ``FamilyDetails`` for an unchanged file, else None.

        Args:
            path: Family file path.
            size: Current size in bytes, from the scanner.
            modified: Current last-write time in UTC seconds, from the
                scanner.
        """
        entry = self._entries.get(normalize_path(path))
        if entry is None or entry['size'] != size:
            return None
        if abs(entry['modified'] - modified) > TIME_TOLERANCE_SECONDS:
            return None
        return FamilyDetails.from_dict(entry['details'])

    def put(self, path, size, modified, details):
        """Store details read from a file at the given size and time."""
        self._entries[normalize_path(path)] = {
            'path': path,
            'size': size,
            'modified': modified,
            'details': details.to_dict(),
        }
        self.dirty = True

    def prune(self, folder, present_paths):
        """Drop entries under a scanned folder whose files are gone.

        Entries outside ``folder`` are kept, so scanning one library does not
        forget another.

        Args:
            folder: The folder that was scanned.
            present_paths: Paths of every family found under it.

        Returns:
            The number of entries dropped.
        """
        prefix = normalize_path(folder) + '\\'
        present = set(normalize_path(path) for path in present_paths)
        doomed = [key for key in self._entries
                  if key.startswith(prefix) and key not in present]
        for key in doomed:
            del self._entries[key]
        if doomed:
            self.dirty = True
        return len(doomed)


def _valid_entry(entry):
    return (isinstance(entry, dict) and
            isinstance(entry.get('size'), _INTEGER_TYPES) and
            isinstance(entry.get('modified'), _INTEGER_TYPES + (float,)) and
            isinstance(entry.get('details'), dict))
