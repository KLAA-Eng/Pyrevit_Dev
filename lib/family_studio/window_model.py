"""State and rules for the Family Studio window (FSP-007).

Host-independent: the WPF window binds to ``RowView`` objects and asks this
model what to show and which actions are available. No WPF or Revit
imports.

Window rules (owner decisions):

- Double-click in the results never loads, inserts, or opens anything; at
  most it previews (2026-12-24).
- The window shows the name of each library file being opened or scanned,
  so the user can verify it (2026-12-30).
- Checks survive filtering and mode changes; Check All affects shown rows
  only; actions use every checked item of the current mode, including
  checked items hidden by the filter (shared Review template rule).
"""
import os

from family_studio import search
from family_studio.models import FAMILY, VIEW_KINDS
from family_studio.refresh import (
    OPENED_UPGRADED_COPY, STAGE_DETAILS, STAGE_FAMILIES, STAGE_LIBRARIES,
    STAGE_SCAN)

MODE_FAMILIES = 'families'
MODE_VIEWS = 'views'
MODES = (MODE_FAMILIES, MODE_VIEWS)

# Status chip tags understood by the shared klcStatusTagChip style.
READY = 'Ready'
WARNING = 'Warning'
BLOCKED = 'Blocked'

ALL = None                      # the "All ..." choice in a filter list

KIND_LABELS = {
    'family': 'Family',
    'drafting': 'Drafting view',
    'legend': 'Legend',
    'schedule': 'Schedule',
    'sheet': 'Sheet',
}


class Choice(object):
    """One entry of a filter drop-down."""

    def __init__(self, label, value):
        self.label = label
        self.value = value

    def __repr__(self):
        return 'Choice({!r})'.format(self.label)

    def __str__(self):
        return self.label


class RowView(object):
    """One result row. Attribute names are the WPF binding paths.

    The same object is reused for an item across searches, so its check
    state survives filtering.
    """

    def __init__(self, item, running_version):
        self.item = item
        self.key = item.key
        self.IsChecked = False
        self.CanUse = True
        self.Name = item.name
        self.Source = item.source_name
        self.update(None, running_version)

    def update(self, result_row, running_version):
        item = self.item
        detail = [KIND_LABELS.get(item.kind, item.kind)]
        if item.category:
            detail.append(item.category)
        if item.kind == FAMILY and item.type_names:
            count = len(item.type_names)
            detail.append('{} type{}'.format(count, '' if count == 1 else 's'))
        if result_row is not None:
            for field, value in result_row.hits:
                if field != search.FIELD_NAME:
                    detail.append(u'{}: {}'.format(field, value))
            duplicate = result_row.duplicate
            if duplicate is not None and (duplicate.has_exact_copies or
                                          duplicate.has_name_variants):
                detail.append(duplicate.label)
        self.Detail = u' | '.join(detail)
        self.Favorite = bool(result_row.favorite) if result_row else False
        self.Status, self.StatusText = version_status(item.saved_version,
                                                      running_version)
        self.Version = str(item.saved_version) if item.saved_version else ''


def version_status(saved_version, running_version):
    """``(chip tag, chip text)`` for an item's saved Revit version."""
    if not saved_version or not running_version:
        return READY, 'Ready'
    if saved_version > running_version:
        return BLOCKED, 'Newer ({})'.format(saved_version)
    if saved_version < running_version:
        return WARNING, 'Older ({})'.format(saved_version)
    return READY, 'Ready'


def progress_text(stage, done, total, name):
    """Status line text for a refresh step, naming the file in use."""
    if stage == STAGE_SCAN:
        return u'Scanning {}...'.format(name)
    if stage == STAGE_FAMILIES:
        return u'Listing families ({} of {}): {}'.format(done + 1, total, name)
    if stage == STAGE_LIBRARIES:
        return u'Opening library {} of {}: {}.rvt'.format(done + 1, total,
                                                           name)
    if stage == STAGE_DETAILS:
        return u'Reading family details ({} of {}): {}'.format(
            done + 1, total, name)
    return u'{}...'.format(name)


def refresh_summary(report, item_count):
    """Status line text after a refresh."""
    if report.cancelled:
        return u'Refresh stopped. {} items listed so far.'.format(item_count)
    files = len(report.scan.files) if report.scan is not None else 0
    parts = [u'{:,} items from {} file{} in {} s.'.format(
        item_count, files, '' if files == 1 else 's', report.seconds)]
    skipped = [outcome for outcome in report.libraries if outcome.skip_reason]
    for outcome in skipped:
        parts.append(u'{} was not opened: {}.'.format(
            os.path.basename(outcome.path), outcome.skip_reason))
    upgraded = [outcome for outcome in report.libraries
                if outcome.opened_from == OPENED_UPGRADED_COPY]
    if upgraded:
        parts.append(u'{} older librar{} opened from an upgraded copy.'.format(
            len(upgraded), 'y' if len(upgraded) == 1 else 'ies'))
    if report.issues:
        parts.append(u'{} file{} could not be read.'.format(
            len(report.issues), '' if len(report.issues) == 1 else 's'))
    return u' '.join(parts)


class FamilyStudioModel(object):
    """Search, filter, check, and select state for the window.

    Args:
        store: ``user_store.UserDataStore`` for favorites and tags, or None.
    """

    def __init__(self, store=None):
        self.store = store
        self.folder = ''
        self.running_version = None
        self.mode = MODE_FAMILIES
        self.text = ''
        self.category = ALL
        self.source = ALL
        self.version = ALL
        self.duplicates_only = False
        self.favorites_only = False
        self.selected_key = None
        self._index = search.SearchIndex([])
        self._items = {}
        self._rows = {}
        self.result = search.SearchResult([], 0, {})
        self.shown = []

    # Loading ---------------------------------------------------------------

    def set_items(self, items, duplicates=None, folder='',
                  running_version=None):
        """Replace the catalog after a refresh; keeps checks of kept items."""
        self.folder = folder
        self.running_version = running_version
        self._items = dict((item.key, item) for item in items)
        self._index = search.SearchIndex(items, duplicates)
        self._rows = dict((key, row) for key, row in self._rows.items()
                          if key in self._items)
        for row in self._rows.values():
            row.item = self._items[row.key]
        if self.selected_key not in self._items:
            self.selected_key = None
        return self.search()

    @property
    def item_count(self):
        return len(self._items)

    @property
    def folder_label(self):
        return self.folder or 'No library folder chosen'

    # Searching -------------------------------------------------------------

    def query(self):
        kinds = (FAMILY,) if self.mode == MODE_FAMILIES else VIEW_KINDS
        return search.SearchQuery(
            text=self.text, kinds=kinds,
            categories=[self.category] if self.category else None,
            sources=[self.source] if self.source else None,
            versions=[self.version] if self.version else None,
            duplicates_only=self.duplicates_only,
            favorites_only=self.favorites_only)

    def search(self):
        """Run the current query; returns the shown ``RowView`` list."""
        store = self.store
        self.result = self._index.search(
            self.query(),
            tags_for=store.tags_for if store is not None else None,
            is_favorite=store.is_favorite if store is not None else None)
        shown = []
        for result_row in self.result.rows:
            row = self._row(result_row.item)
            row.update(result_row, self.running_version)
            shown.append(row)
        self.shown = shown
        return shown

    def _row(self, item):
        row = self._rows.get(item.key)
        if row is None:
            row = self._rows[item.key] = RowView(item, self.running_version)
        return row

    def set_mode(self, mode):
        if mode not in MODES:
            raise ValueError('Unknown mode: {}'.format(mode))
        if mode != self.mode:
            self.mode = mode
            self.category = ALL
            self.selected_key = None
        return self.search()

    def clear_filters(self):
        self.text = ''
        self.category = self.source = self.version = ALL
        self.duplicates_only = self.favorites_only = False
        return self.search()

    # Filter lists ------------------------------------------------------------

    def choices(self, facet):
        """``Choice`` list for a filter drop-down, "All" first."""
        names = {search.FACET_CATEGORY: 'All categories',
                 search.FACET_SOURCE: 'All files',
                 search.FACET_VERSION: 'All versions'}
        choices = [Choice(names[facet], ALL)]
        for value, count in self.result.facets.get(facet, []):
            label = value
            if facet == search.FACET_SOURCE:
                label = os.path.basename(value.replace('/', '\\'))
            choices.append(Choice(u'{} ({})'.format(label, count), value))
        return choices

    # Checks and selection ----------------------------------------------------

    def set_checked(self, key, checked):
        row = self._rows.get(key)
        if row is not None and row.CanUse:
            row.IsChecked = bool(checked)

    def check_all_shown(self, checked=True):
        for row in self.shown:
            if row.CanUse:
                row.IsChecked = checked

    def checked_items(self):
        """Every checked item of the current mode, shown or hidden."""
        kinds = (FAMILY,) if self.mode == MODE_FAMILIES else VIEW_KINDS
        return [row.item for row in sorted(self._rows.values(),
                                           key=lambda r: r.Name.lower())
                if row.IsChecked and row.item.kind in kinds]

    def select(self, key):
        self.selected_key = key if key in self._items else None

    @property
    def selected(self):
        return self._items.get(self.selected_key)

    def double_click(self, key):
        """Owner rule: double-click selects and previews, nothing more."""
        self.select(key)
        return 'preview' if self.selected is not None else None

    # Actions -----------------------------------------------------------------

    def targets(self):
        """Items an action applies to: the checked ones, else the selection."""
        checked = self.checked_items()
        if checked:
            return checked
        selected = self.selected
        kinds = (FAMILY,) if self.mode == MODE_FAMILIES else VIEW_KINDS
        return [selected] if selected is not None and selected.kind in kinds \
            else []

    def actions(self):
        """Enabled state and captions for the action buttons."""
        targets = self.targets()
        count = len(targets)
        usable = [t for t in targets if version_status(
            t.saved_version, self.running_version)[0] != BLOCKED]
        selected = self.selected
        if self.mode == MODE_FAMILIES:
            return {
                'load': bool(usable),
                'load_caption': 'Load' if count <= 1 else
                                'Load {} Checked'.format(count),
                # Load and Place always uses the highlighted family; checks
                # only drive Load (owner feedback 2026-12-30).
                'place': (selected is not None and selected.kind == FAMILY
                          and version_status(selected.saved_version,
                                             self.running_version)[0]
                          != BLOCKED),
                'insert': False,
                'insert_caption': 'Insert',
            }
        return {
            'load': False, 'load_caption': 'Load', 'place': False,
            'insert': bool(usable),
            'insert_caption': 'Insert' if count <= 1 else
                              'Insert {} Checked'.format(count),
        }

    def toggle_favorite(self):
        selected = self.selected
        if selected is None or self.store is None:
            return None
        value = self.store.toggle_favorite(selected.key)
        self.store.save()
        return value

    # Text --------------------------------------------------------------------

    @property
    def summary(self):
        shown = len(self.shown)
        if not self._items:
            return 'Choose a library folder, then Refresh Library.'
        noun = 'families' if self.mode == MODE_FAMILIES else 'views and sheets'
        text = u'{:,} of {:,} {} shown'.format(shown, self.result.total, noun)
        if self.result.truncated:
            text += u' (first {:,}; refine the search)'.format(shown)
        checked = len(self.checked_items())
        if checked:
            text += u'; {} checked'.format(checked)
        return text + u'.'

    def detail_lines(self):
        """Read-only detail text for the selected item."""
        item = self.selected
        if item is None:
            return ''
        lines = [item.name, u'{} in {}'.format(
            KIND_LABELS.get(item.kind, item.kind), item.source_name)]
        if item.category:
            lines.append(u'Category: {}'.format(item.category))
        if item.saved_version:
            lines.append(u'Saved in Revit {}'.format(item.saved_version))
        if item.parameters:
            lines.append('')
            lines.append('Parameters:')
            for name in sorted(item.parameters, key=lambda n: n.lower())[:40]:
                value = item.parameters[name]
                lines.append(u'  {}: {}'.format(name, value) if value
                             else u'  {}'.format(name))
        lines.append('')
        lines.append(item.source_path)
        return u'\n'.join(lines)


class WindowSettings(object):
    """Per-user window settings (the last library folder).

    Stored beside the user's tags and favorites. A missing or unreadable
    file gives the defaults; settings are a convenience, never an error.
    """

    FILE_NAME = 'window_settings.json'

    def __init__(self, path=None):
        if path is None:
            from family_studio.user_store import default_user_data_path
            path = os.path.join(os.path.dirname(default_user_data_path()),
                                self.FILE_NAME)
        self.path = path
        self.last_folder = ''

    def load(self):
        import io
        import json
        try:
            with io.open(self.path, 'r', encoding='utf-8') as handle:
                data = json.load(handle)
            self.last_folder = data.get('last_folder') or ''
        except (IOError, OSError, ValueError, AttributeError):
            self.last_folder = ''
        return self

    def save(self):
        import io
        import json
        folder = os.path.dirname(self.path)
        try:
            if folder and not os.path.isdir(folder):
                os.makedirs(folder)
            # COMPAT: IronPython 2.7 json needs ensure_ascii=False for
            # non-ASCII text; io.open writes it as UTF-8.
            text = json.dumps({'last_folder': self.last_folder},
                              ensure_ascii=False, indent=2)
            with io.open(self.path, 'w', encoding='utf-8') as handle:
                handle.write(u'' + text)
            return True
        except (IOError, OSError):
            return False
