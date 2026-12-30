"""Search and filter engine for the Family Studio session catalog (FSP-005).

Matches typed text against an item's name, category, type names, parameter
names and values, and the user's tags. Facet filters narrow the results, and
each facet reports how many items each of its values would show. Results are
capped so a large library never floods the window.

Text rules:

- The text is split into words; double quotes keep a phrase together
  (``"w shapes" w12``).
- Every word must match some field (words are combined with AND); a word
  matches when it appears anywhere in a field, ignoring case.
- Results rank exact name matches first, then names that start with the
  text, then names that contain it, then matches in other fields. Ties sort
  by name, then by source file.

Filter rules:

- Values chosen within one facet are combined with OR; different facets are
  combined with AND.
- A facet's counts apply every other filter and the text, but not the facet
  itself, so the user can see what choosing another value would give.

Ported from the V1 repository search, which matched the whole text as one
substring across the same fields. V1's status and discipline filters came
from library configuration that the rebuild does not have; the source-file
facet replaces V1's library-root filter.
"""
from family_studio.models import KINDS

FIELD_NAME = 'name'
FIELD_CATEGORY = 'category'
FIELD_TYPE = 'type'
FIELD_PARAMETER = 'parameter'
FIELD_TAG = 'tag'

FACET_KIND = 'kind'
FACET_CATEGORY = 'category'
FACET_SOURCE = 'source'
FACET_VERSION = 'version'
FACET_TAG = 'tag'
FACETS = (FACET_KIND, FACET_CATEGORY, FACET_SOURCE, FACET_VERSION, FACET_TAG)

DEFAULT_LIMIT = 500

# Rank values: lower sorts first.
RANK_NAME_EXACT = 0
RANK_NAME_PREFIX = 1
RANK_NAME_CONTAINS = 2
RANK_OTHER_FIELD = 3
RANK_NO_TEXT = 4

_MAX_HITS = 3


def tokenize(text):
    """Split search text into lower-case words, keeping quoted phrases.

    Args:
        text: Text typed by the user, or None.

    Returns:
        A list of non-empty words and phrases, in typed order, without
        repeats. An unmatched quote runs to the end of the text.
    """
    if not text:
        return []
    words = []
    for index, part in enumerate(text.split('"')):
        if index % 2:
            phrase = ' '.join(part.split()).lower()
            pieces = [phrase] if phrase else []
        else:
            pieces = part.lower().split()
        for piece in pieces:
            if piece not in words:
                words.append(piece)
    return words


class SearchQuery(object):
    """What the user asked for.

    Attributes:
        text: Typed search text.
        kinds, categories, sources, versions, tags: Chosen facet values; an
            empty collection means no filter. ``sources`` holds source paths,
            ``versions`` holds saved Revit years, and ``tags`` and
            ``categories`` match without regard to case.
        type_name: Keep only items with this type name (any case), or None.
        parameter_name: Keep only items with this parameter (any case), or
            None.
        duplicates_only: Keep only items whose source file has an exact copy
            or a same-name variant.
        favorites_only: Keep only the user's favorites.
        limit: Most rows to return.
    """

    def __init__(self, text='', kinds=None, categories=None, sources=None,
                 versions=None, tags=None, type_name=None,
                 parameter_name=None, duplicates_only=False,
                 favorites_only=False, limit=DEFAULT_LIMIT):
        self.text = text or ''
        self.kinds = set(kinds or ())
        self.categories = set(value.lower() for value in (categories or ()))
        self.sources = set(value.lower() for value in (sources or ()))
        self.versions = set(versions or ())
        self.tags = set(value.lower() for value in (tags or ()))
        self.type_name = type_name.lower() if type_name else None
        self.parameter_name = parameter_name.lower() if parameter_name \
            else None
        self.duplicates_only = duplicates_only
        self.favorites_only = favorites_only
        if limit is None or limit < 1:
            raise ValueError('A search needs a positive limit.')
        self.limit = limit


class ResultRow(object):
    """One item in the results.

    Attributes:
        item: The ``LibraryItem``.
        rank: One of the ``RANK_*`` values.
        hits: Up to three ``(field, value)`` pairs showing why an item
            matched outside its name, such as ``('type', 'W12X26')``.
        duplicate: The source file's ``scanner.DuplicateInfo``, or None.
        tags: The user's tags for the item.
        favorite: True when the item is a favorite.
    """

    def __init__(self, item, rank, hits, duplicate, tags, favorite):
        self.item = item
        self.rank = rank
        self.hits = hits
        self.duplicate = duplicate
        self.tags = tags
        self.favorite = favorite

    @property
    def duplicate_label(self):
        return self.duplicate.label if self.duplicate is not None else ''

    def __repr__(self):
        return 'ResultRow({!r}, rank={})'.format(self.item.name, self.rank)


class SearchResult(object):
    """Rows for one query, with facet counts.

    Attributes:
        rows: ``ResultRow`` objects in display order, at most ``limit``.
        total: How many items matched before the limit.
        truncated: True when ``total`` is larger than ``len(rows)``.
        facets: Dict from facet name to a list of ``(value, count)``. Kind
            values follow ``models.KINDS``; versions sort newest first;
            the rest sort by name. Empty values are left out, but a chosen
            value is always listed, even with a count of 0.
    """

    def __init__(self, rows, total, facets):
        self.rows = rows
        self.total = total
        self.truncated = total > len(rows)
        self.facets = facets


class _Entry(object):
    """An item with its search text prepared once."""

    def __init__(self, item):
        self.item = item
        self.name = item.name.lower()
        self.fields = [(FIELD_NAME, item.name)]
        if item.category:
            self.fields.append((FIELD_CATEGORY, item.category))
        for type_name in item.type_names:
            self.fields.append((FIELD_TYPE, type_name))
        for name in sorted(item.parameters):
            value = item.parameters[name]
            self.fields.append((FIELD_PARAMETER, name))
            if value not in (None, ''):
                self.fields.append((FIELD_PARAMETER, u'{}: {}'.format(
                    name, value)))
        self.folded = [(field, value.lower()) for field, value in self.fields]
        self.type_names = set(value.lower() for value in item.type_names)
        self.parameter_names = set(name.lower() for name in item.parameters)
        self.category = item.category.lower()
        self.source = (item.source_path or '').lower()


class SearchIndex(object):
    """Searchable form of a set of catalog items.

    Build it once after a scan, and again when the catalog changes. Tags and
    favorites are read at search time, so tagging an item needs no rebuild.
    """

    def __init__(self, items, duplicates=None):
        """
        Args:
            items: ``LibraryItem`` objects, usually ``SessionCatalog.items()``.
            duplicates: Optional dict from source path to
                ``scanner.DuplicateInfo``, from ``scanner.find_duplicates``.
        """
        self._entries = [_Entry(item) for item in items]
        self._duplicates = dict(
            (path.lower(), info) for path, info in (duplicates or {}).items())

    def __len__(self):
        return len(self._entries)

    def search(self, query, tags_for=None, is_favorite=None):
        """Run a query.

        Args:
            query: A ``SearchQuery``.
            tags_for: Optional callable from item key to a list of tags,
                such as ``UserDataStore.tags_for``.
            is_favorite: Optional callable from item key to bool, such as
                ``UserDataStore.is_favorite``.

        Returns:
            A ``SearchResult``.
        """
        tags_for = tags_for or (lambda key: [])
        is_favorite = is_favorite or (lambda key: False)
        words = tokenize(query.text)

        candidates = []
        for entry in self._entries:
            key = entry.item.key
            tags = list(tags_for(key) or [])
            favorite = bool(is_favorite(key))
            if query.favorites_only and not favorite:
                continue
            duplicate = self._duplicates.get(entry.source)
            if query.duplicates_only and not _is_duplicate(duplicate):
                continue
            if query.type_name and query.type_name not in entry.type_names:
                continue
            if query.parameter_name and \
                    query.parameter_name not in entry.parameter_names:
                continue
            matched = _match_words(entry, tags, words)
            if matched is None:
                continue
            rank, hits = matched
            facet_values = _facet_values(entry, tags)
            candidates.append((entry, rank, hits, duplicate, tags, favorite,
                               facet_values))

        facets = _count_facets(candidates, query)
        rows = [
            ResultRow(entry.item, rank, hits, duplicate, tags, favorite)
            for entry, rank, hits, duplicate, tags, favorite, values
            in candidates if _passes_facets(values, query, None)]
        rows.sort(key=lambda row: (row.rank, row.item.name.lower(),
                                   (row.item.source_path or '').lower(),
                                   KINDS.index(row.item.kind)))
        return SearchResult(rows[:query.limit], len(rows), facets)


def _is_duplicate(info):
    return info is not None and (info.has_exact_copies or
                                 info.has_name_variants)


def _match_words(entry, tags, words):
    """Return ``(rank, hits)`` when every word matches, else None."""
    if not words:
        return RANK_NO_TEXT, []
    folded = entry.folded + [(FIELD_TAG, tag.lower()) for tag in tags]
    originals = entry.fields + [(FIELD_TAG, tag) for tag in tags]
    hits = []
    in_name = True
    for word in words:
        found = False
        for index, (field, value) in enumerate(folded):
            if word in value:
                found = True
                if field != FIELD_NAME:
                    pair = originals[index]
                    if pair not in hits and len(hits) < _MAX_HITS:
                        hits.append(pair)
                break
        if not found:
            return None
        if word not in entry.name:
            in_name = False

    if not in_name:
        return RANK_OTHER_FIELD, hits
    phrase = ' '.join(words)
    if entry.name == phrase:
        return RANK_NAME_EXACT, hits
    if entry.name.startswith(words[0]):
        return RANK_NAME_PREFIX, hits
    return RANK_NAME_CONTAINS, hits


def _facet_values(entry, tags):
    item = entry.item
    return {
        FACET_KIND: set([item.kind]),
        FACET_CATEGORY: set([item.category]) if item.category else set(),
        FACET_SOURCE: set([item.source_path]) if item.source_path else set(),
        FACET_VERSION: set([item.saved_version])
        if item.saved_version else set(),
        FACET_TAG: set(tags),
    }


def _chosen(query, facet):
    return {
        FACET_KIND: query.kinds,
        FACET_CATEGORY: query.categories,
        FACET_SOURCE: query.sources,
        FACET_VERSION: query.versions,
        FACET_TAG: query.tags,
    }[facet]


def _comparable(facet, value):
    if facet in (FACET_CATEGORY, FACET_SOURCE, FACET_TAG):
        return value.lower()
    return value


def _passes_facets(values, query, skip):
    for facet in FACETS:
        if facet == skip:
            continue
        chosen = _chosen(query, facet)
        if not chosen:
            continue
        if not any(_comparable(facet, value) in chosen
                   for value in values[facet]):
            return False
    return True


def _count_facets(candidates, query):
    facets = {}
    for facet in FACETS:
        counts = {}
        display = {}
        for candidate in candidates:
            values = candidate[6]
            if not _passes_facets(values, query, facet):
                continue
            for value in values[facet]:
                folded = _comparable(facet, value)
                counts[folded] = counts.get(folded, 0) + 1
                display.setdefault(folded, value)
        for folded in _chosen(query, facet):
            if folded not in counts:
                counts[folded] = 0
                display.setdefault(folded, folded)
        facets[facet] = _ordered(facet, [(display[folded], counts[folded])
                                         for folded in counts])
    return facets


def _ordered(facet, pairs):
    if facet == FACET_KIND:
        return sorted(pairs, key=lambda pair: (
            KINDS.index(pair[0]) if pair[0] in KINDS else len(KINDS),
            str(pair[0])))
    if facet == FACET_VERSION:
        return sorted(pairs, key=lambda pair: -pair[0])
    return sorted(pairs, key=lambda pair: (pair[0].lower(), pair[0]))
