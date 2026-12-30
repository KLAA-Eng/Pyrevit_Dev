"""Local copies of library ``.rvt`` files upgraded to the running Revit.

Opening a library saved in an older Revit makes Revit upgrade it in memory,
which FSP-002 measured at 471 s for a 2020 library in Revit 2024. After the
user accepts that once, Family Studio saves the upgraded document as a local
copy and opens the copy next time, which is as fast as a matching library.
The library file itself is never saved or changed.

Copies live in ``%LOCALAPPDATA%\\KLCode\\FamilyStudio\\upgraded\\``. There is
at most one copy per library file and Revit version: ``<id>_<year>.rvt``,
where ``<id>`` is derived from the library path. Beside each copy, a small
``.json`` file records the library's size and last-write time when it was
upgraded; if the library changes, the copy is stale and is replaced.
"""
import hashlib
import io
import json
import os

from family_studio.models import normalize_path
from family_studio.user_store import APP_FOLDER

FOLDER_NAME = 'upgraded'
TIME_TOLERANCE_SECONDS = 2.0


def default_cache_folder(environ=None):
    """Return the folder that holds upgraded copies."""
    environ = os.environ if environ is None else environ
    base = (environ.get('LOCALAPPDATA') or environ.get('APPDATA') or
            os.path.expanduser('~'))
    return os.path.join(base, APP_FOLDER, FOLDER_NAME)


class UpgradeCache(object):
    """Find, record, and clear upgraded copies in one folder."""

    def __init__(self, folder=None):
        self.folder = folder or default_cache_folder()

    def copy_path(self, library_path, running_version):
        """Where the upgraded copy of a library is (or will be) saved."""
        digest = hashlib.sha1(
            normalize_path(library_path).encode('utf-8')).hexdigest()[:16]
        return os.path.join(self.folder, '{}_{}.rvt'.format(
            digest, running_version))

    def find(self, library_path, size, modified, running_version):
        """Return the path of a current upgraded copy, or None.

        Args:
            library_path: The library ``.rvt`` the user picked.
            size: Its current size in bytes.
            modified: Its current last-write time in UTC seconds.
            running_version: The running Revit year.
        """
        copy = self.copy_path(library_path, running_version)
        record = _read_record(copy)
        if record is None or not os.path.exists(copy):
            return None
        if record.get('size') != size:
            return None
        if abs(record.get('modified', 0) - modified) > TIME_TOLERANCE_SECONDS:
            return None
        return copy

    def record(self, library_path, size, modified, running_version,
               saved_version):
        """Note that a copy was saved at ``copy_path`` for this library.

        Call it after the Revit adapter has saved the upgraded document.
        """
        copy = self.copy_path(library_path, running_version)
        data = {'library_path': library_path, 'size': size,
                'modified': modified, 'running_version': running_version,
                'saved_version': saved_version}
        # COMPAT: IronPython 2.7's json fails on non-ASCII text (such as a
        # degree sign in a parameter value) unless ensure_ascii is False.
        text = json.dumps(data, sort_keys=True, ensure_ascii=False)
        with io.open(_record_path(copy), 'w', encoding='utf-8') as handle:
            handle.write(text if isinstance(text, type(u''))
                         else text.decode('utf-8'))
        return copy

    def prepare(self):
        """Create the cache folder if needed and return it."""
        if not os.path.isdir(self.folder):
            os.makedirs(self.folder)
        return self.folder

    def remove(self, library_path, running_version):
        """Delete a copy and its record. Returns True when anything went."""
        copy = self.copy_path(library_path, running_version)
        removed = False
        for path in (copy, _record_path(copy)):
            if os.path.exists(path):
                os.remove(path)
                removed = True
        return removed


def _record_path(copy_path):
    return os.path.splitext(copy_path)[0] + '.json'


def _read_record(copy_path):
    path = _record_path(copy_path)
    if not os.path.exists(path):
        return None
    try:
        with io.open(path, 'r', encoding='utf-8') as handle:
            data = json.load(handle)
    except (IOError, OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None
