"""Per-user Family Studio data: tags, favorites, recent items, thumbnails.

Stored as versioned JSON (default ``%APPDATA%\\KLCode\\FamilyStudio\\
user_data.json``) and keyed by ``LibraryItem.key`` so it survives re-scans.
Writes are atomic: data goes to a temporary file that then replaces the
original, so a crash never leaves a half-written file.
"""
import datetime
import io
import json
import os

SCHEMA_VERSION = 1
MAX_RECENT = 50
MAX_TAG_LENGTH = 40
APP_FOLDER = os.path.join('KLCode', 'FamilyStudio')
FILE_NAME = 'user_data.json'


def default_user_data_path(environ=None):
    """Return the default per-user data file path.

    Args:
        environ: Mapping of environment variables (defaults to os.environ).

    Returns:
        The path under ``APPDATA``, or under the home folder when ``APPDATA``
        is not set.
    """
    environ = os.environ if environ is None else environ
    base = environ.get('APPDATA') or os.path.expanduser('~')
    return os.path.join(base, APP_FOLDER, FILE_NAME)


def normalize_tag(tag):
    """Trim and collapse whitespace; return '' for an unusable tag."""
    if tag is None:
        return ''
    text = ' '.join(str(tag).split())
    return text[:MAX_TAG_LENGTH]


def _empty_data():
    return {
        'schema_version': SCHEMA_VERSION,
        'tags': {},
        'favorites': [],
        'recent': [],
        'custom_thumbnails': {},
    }


def _replace_file(source, destination):
    """Replace ``destination`` with ``source`` as atomically as available."""
    replace = getattr(os, 'replace', None)
    if replace is not None:  # CPython 3
        replace(source, destination)
        return
    # COMPAT: IronPython 2.7 has no os.replace and os.rename will not
    # overwrite on Windows. .NET File.Replace swaps the files in one step.
    if os.path.exists(destination):
        try:
            from System.IO import File  # IronPython only
            File.Replace(source, destination, None)
            return
        except ImportError:
            os.remove(destination)
    os.rename(source, destination)


class UserDataStore(object):
    """Load, edit, and save one user's Family Studio data.

    Attributes:
        path: JSON file location.
        read_only: True when the file was written by a newer Family Studio
            version; such data is shown but never overwritten.
        warnings: Messages about recovered or unreadable data, for the UI.
    """

    def __init__(self, path=None, clock=None):
        self.path = path or default_user_data_path()
        self.read_only = False
        self.warnings = []
        self._clock = clock or datetime.datetime.now
        self._data = _empty_data()

    # Persistence -------------------------------------------------------------

    def load(self):
        """Read the file. A missing file means an empty store."""
        self._data = _empty_data()
        self.read_only = False
        self.warnings = []
        if not os.path.exists(self.path):
            return self
        try:
            with io.open(self.path, 'r', encoding='utf-8') as handle:
                raw = json.load(handle)
            if not isinstance(raw, dict):
                raise ValueError('top level is not an object')
        except (IOError, OSError, ValueError) as exc:
            self._quarantine(exc)
            return self
        version = raw.get('schema_version', 0)
        if not isinstance(version, int) or version > SCHEMA_VERSION:
            self.read_only = True
            self.warnings.append(
                'Your Family Studio data was saved by a newer version. Tags '
                'and favorites are shown but changes will not be saved.')
        self._data = self._migrate(raw)
        return self

    def save(self):
        """Write the file atomically. Returns False when read-only."""
        if self.read_only:
            return False
        folder = os.path.dirname(self.path)
        if folder and not os.path.isdir(folder):
            os.makedirs(folder)
        temp_path = self.path + '.tmp'
        # COMPAT: IronPython 2.7's json fails on non-ASCII text (such as a
        # degree sign in a parameter value) unless ensure_ascii is False.
        text = json.dumps(self._data, indent=2, sort_keys=True,
                          ensure_ascii=False)
        with io.open(temp_path, 'w', encoding='utf-8') as handle:
            handle.write(text if isinstance(text, type(u'')) else text.decode('utf-8'))
        _replace_file(temp_path, self.path)
        return True

    def _quarantine(self, exc):
        """Move an unreadable file aside so the user starts clean."""
        stamp = self._clock().strftime('%Y%m%d-%H%M%S')
        moved_to = '{}.corrupt-{}'.format(self.path, stamp)
        try:
            os.rename(self.path, moved_to)
            self.warnings.append(
                'Your Family Studio data could not be read ({}). It was moved '
                'to {} and a new file was started.'.format(
                    exc, os.path.basename(moved_to)))
        except OSError:
            self.read_only = True
            self.warnings.append(
                'Your Family Studio data could not be read ({}) and could not '
                'be moved aside. Changes will not be saved.'.format(exc))

    @staticmethod
    def _migrate(raw):
        """Return data in the current schema, tolerating missing fields."""
        data = _empty_data()
        data['schema_version'] = raw.get('schema_version', SCHEMA_VERSION)
        tags = raw.get('tags') or {}
        if isinstance(tags, dict):
            for key, values in tags.items():
                if isinstance(values, list):
                    clean = sorted(set(normalize_tag(v) for v in values) - set(['']),
                                   key=lambda value: value.lower())
                    if clean:
                        data['tags'][key] = clean
        favorites = raw.get('favorites') or []
        if isinstance(favorites, list):
            seen = set()
            for key in favorites:
                if key not in seen:
                    seen.add(key)
                    data['favorites'].append(key)
        recent = raw.get('recent') or []
        if isinstance(recent, list):
            data['recent'] = [entry for entry in recent
                              if isinstance(entry, dict) and entry.get('key')][:MAX_RECENT]
        thumbnails = raw.get('custom_thumbnails') or {}
        if isinstance(thumbnails, dict):
            data['custom_thumbnails'] = dict(
                (key, value) for key, value in thumbnails.items() if value)
        return data

    # Tags --------------------------------------------------------------------

    def tags_for(self, key):
        return list(self._data['tags'].get(key, []))

    def add_tag(self, key, tag):
        """Add a tag to an item. Returns the normalized tag, or ''."""
        clean = normalize_tag(tag)
        if not clean:
            return ''
        current = self._data['tags'].setdefault(key, [])
        if clean.lower() not in [value.lower() for value in current]:
            current.append(clean)
            current.sort(key=lambda value: value.lower())
        return clean

    def remove_tag(self, key, tag):
        clean = normalize_tag(tag).lower()
        current = self._data['tags'].get(key, [])
        kept = [value for value in current if value.lower() != clean]
        if kept:
            self._data['tags'][key] = kept
        else:
            self._data['tags'].pop(key, None)
        return len(kept) != len(current)

    def all_tags(self):
        """Every distinct tag with its item count, sorted by name."""
        counts = {}
        display = {}
        for values in self._data['tags'].values():
            for value in values:
                folded = value.lower()
                counts[folded] = counts.get(folded, 0) + 1
                display.setdefault(folded, value)
        return [(display[folded], counts[folded]) for folded in sorted(counts)]

    # Favorites ---------------------------------------------------------------

    def is_favorite(self, key):
        return key in self._data['favorites']

    def set_favorite(self, key, value=True):
        favorites = self._data['favorites']
        if value and key not in favorites:
            favorites.append(key)
        elif not value and key in favorites:
            favorites.remove(key)

    def toggle_favorite(self, key):
        self.set_favorite(key, not self.is_favorite(key))
        return self.is_favorite(key)

    def favorites(self):
        return list(self._data['favorites'])

    # Recent ------------------------------------------------------------------

    def record_recent(self, key, action):
        """Record that an item was loaded, placed, or copied."""
        entry = {'key': key, 'action': action,
                 'when': self._clock().strftime('%Y-%m-%dT%H:%M:%S')}
        recent = [item for item in self._data['recent'] if item['key'] != key]
        recent.insert(0, entry)
        self._data['recent'] = recent[:MAX_RECENT]
        return entry

    def recent(self, limit=None):
        entries = list(self._data['recent'])
        return entries if limit is None else entries[:limit]

    # Custom thumbnails -------------------------------------------------------

    def thumbnail_for(self, key):
        return self._data['custom_thumbnails'].get(key)

    def set_custom_thumbnail(self, key, image_path):
        if not image_path:
            raise ValueError('A custom thumbnail needs an image path.')
        self._data['custom_thumbnails'][key] = image_path

    def clear_custom_thumbnail(self, key):
        return self._data['custom_thumbnails'].pop(key, None) is not None
