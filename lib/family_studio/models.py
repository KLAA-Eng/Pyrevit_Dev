"""Item models for the Family Studio session catalog.

Items are plain data built by the Revit adapters from a scanned folder, a
library ``.rvt``, or the active project. Their ``key`` is the identity used by
per-user data (tags, favorites, recent items, custom thumbnails), so it must
stay stable when the same library is scanned again in a later session.
"""
import os

# Item kinds.
FAMILY = 'family'
DRAFTING_VIEW = 'drafting'
LEGEND = 'legend'
SCHEDULE = 'schedule'
SHEET = 'sheet'

KINDS = (FAMILY, DRAFTING_VIEW, LEGEND, SCHEDULE, SHEET)
VIEW_KINDS = (DRAFTING_VIEW, LEGEND, SCHEDULE, SHEET)

# Where an item lives.
SOURCE_RFA = 'rfa'
SOURCE_RVT = 'rvt'
SOURCE_PROJECT = 'project'

SOURCE_KINDS = (SOURCE_RFA, SOURCE_RVT, SOURCE_PROJECT)
PROJECT_SOURCE_PATH = '<active project>'


def normalize_path(path):
    """Return a case- and separator-insensitive form of a Windows path.

    The result is identical on every platform so keys written under Revit
    match keys computed in tests. UNC prefixes (``\\\\server``) are kept.
    """
    if not path:
        return ''
    if path == PROJECT_SOURCE_PATH:
        return path
    text = path.strip().replace('/', '\\')
    prefix = ''
    if text.startswith('\\\\'):
        prefix, text = '\\\\', text.lstrip('\\')
    while '\\\\' in text:
        text = text.replace('\\\\', '\\')
    return (prefix + text.rstrip('\\')).lower()


def make_key(source_path, kind, identity):
    """Build a stable item key.

    Args:
        source_path: Library file path (``.rfa`` or ``.rvt``), or
            ``PROJECT_SOURCE_PATH``.
        kind: One of ``KINDS``.
        identity: The element ``UniqueId`` when available, else the item name.
            For an ``.rfa`` item, the family name.

    Returns:
        A string key such as ``"\\\\server\\lib\\details.rvt|drafting|<id>"``.
    """
    return '{}|{}|{}'.format(normalize_path(source_path), kind, identity or '')


class LibraryItem(object):
    """One searchable family or view-like item.

    Attributes:
        kind: One of ``KINDS``.
        name: Display name (family name, view name, or "number - name").
        source_path: Full path of the containing file, or
            ``PROJECT_SOURCE_PATH``.
        source_kind: One of ``SOURCE_KINDS``.
        identity: Stable identity inside the source (UniqueId or name).
        category: Revit category name, or '' when not applicable.
        type_names: Family type names (families only).
        parameters: Mapping of parameter name to display value text.
        saved_version: Saved Revit year of the source file, or None.
        element_id: Integer element id inside an open source, or None. It is
            a session hint only and is never used as identity.
        file_hash: SHA-256 of an ``.rfa`` source, or None.
    """

    def __init__(self, kind, name, source_path, source_kind, identity=None,
                 category='', type_names=None, parameters=None,
                 saved_version=None, element_id=None, file_hash=None):
        if kind not in KINDS:
            raise ValueError('Unknown item kind: {}'.format(kind))
        if source_kind not in SOURCE_KINDS:
            raise ValueError('Unknown source kind: {}'.format(source_kind))
        if not name:
            raise ValueError('An item needs a name.')
        self.kind = kind
        self.name = name
        self.source_path = source_path
        self.source_kind = source_kind
        self.identity = identity or name
        self.category = category or ''
        self.type_names = list(type_names or [])
        self.parameters = dict(parameters or {})
        self.saved_version = saved_version
        self.element_id = element_id
        self.file_hash = file_hash

    @property
    def key(self):
        return make_key(self.source_path, self.kind, self.identity)

    @property
    def source_name(self):
        """File name of the source, for display."""
        if self.source_path == PROJECT_SOURCE_PATH:
            return 'Active project'
        return os.path.basename(self.source_path.replace('/', '\\').rstrip('\\'))

    @property
    def is_view_like(self):
        return self.kind in VIEW_KINDS

    def to_dict(self):
        return {
            'kind': self.kind,
            'name': self.name,
            'source_path': self.source_path,
            'source_kind': self.source_kind,
            'identity': self.identity,
            'category': self.category,
            'type_names': list(self.type_names),
            'parameters': dict(self.parameters),
            'saved_version': self.saved_version,
            'element_id': self.element_id,
            'file_hash': self.file_hash,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            kind=data['kind'],
            name=data['name'],
            source_path=data['source_path'],
            source_kind=data['source_kind'],
            identity=data.get('identity'),
            category=data.get('category', ''),
            type_names=data.get('type_names'),
            parameters=data.get('parameters'),
            saved_version=data.get('saved_version'),
            element_id=data.get('element_id'),
            file_hash=data.get('file_hash'),
        )

    def __repr__(self):
        return 'LibraryItem({!r}, {!r}, {!r})'.format(
            self.kind, self.name, self.source_name)
