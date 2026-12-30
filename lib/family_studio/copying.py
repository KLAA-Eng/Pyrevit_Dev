"""Copying views, legends, schedules, and sheets (FSP-006 stage 4).

Host-independent order and rules for Insert, proven in FSP-002 test 04:

- Every copied view is committed in phase A before sheets are assembled in
  phase B, because ``Viewport.Create`` returns None for a view created in
  the same transaction (technique 3). Both phases run inside one
  transaction group, so the user gets one undo.
- A failed item is skipped and reported; a phase that does not commit rolls
  back the whole import (technique 5).
- A view shown on a picked sheet that is also picked itself (or shown on
  another picked sheet) is copied once and reused.
- Revit opens a tab for each created view after the command returns; the
  ``TabCloser`` rules decide which tabs to close on each idle tick
  (technique 6).

Revit work goes through a host object (see ``copy_items``); the Revit
implementation is ``revit_copying.RevitCopyHost``.
"""
import time

from family_studio.models import (
    DRAFTING_VIEW, LEGEND, SCHEDULE, SHEET, normalize_path)

COPYABLE_VIEW_KINDS = (DRAFTING_VIEW, LEGEND, SCHEDULE)


class CopiedView(object):
    """What the host made for one source view or sheet.

    Attributes:
        new_id: Element id of the new view or sheet in the project.
        name: Name used in the project (sheets: "number - name").
        renamed: True when the name clash rule changed the name.
        notes: Problems that did not stop the copy (for example a viewport
            setting that could not be matched).
    """

    def __init__(self, new_id, name, renamed=False, notes=None):
        self.new_id = new_id
        self.name = name
        self.renamed = renamed
        self.notes = list(notes or [])


class ItemResult(object):
    """The outcome for one picked item."""

    def __init__(self, item):
        self.item = item
        self.ok = False
        self.new_name = None
        self.renamed = False
        self.reused_views = 0
        self.notes = []
        self.error = ''

    def to_dict(self):
        return {'kind': self.item.kind, 'name': self.item.name,
                'ok': self.ok, 'new_name': self.new_name,
                'renamed': self.renamed, 'reused_views': self.reused_views,
                'notes': list(self.notes), 'error': self.error}


class CopyReport(object):
    """What one Insert did.

    Attributes:
        results: ``ItemResult`` per picked item, in pick order.
        rolled_back: True when nothing was kept.
        error: Why the whole import was rolled back, or ''.
        created_ids: Ids of every view and sheet made, for the tab closer.
        seconds: Time taken.
    """

    def __init__(self, results):
        self.results = results
        self.rolled_back = False
        self.error = ''
        self.created_ids = []
        self.seconds = 0.0

    @property
    def copied(self):
        return [r for r in self.results if r.ok]

    @property
    def failed(self):
        return [r for r in self.results if not r.ok]

    @property
    def message(self):
        if self.rolled_back:
            return u'Nothing was inserted. {}'.format(self.error).strip()
        parts = [u'Inserted {} item{}'.format(
            len(self.copied), '' if len(self.copied) == 1 else 's')]
        renamed = len([r for r in self.copied if r.renamed])
        if renamed:
            parts.append(u'{} renamed'.format(renamed))
        if self.failed:
            parts.append(u'{} not inserted'.format(len(self.failed)))
        return u'; '.join(parts) + u'.'

    def to_dict(self):
        return {'results': [r.to_dict() for r in self.results],
                'rolled_back': self.rolled_back, 'error': self.error,
                'created': len(self.created_ids), 'message': self.message,
                'seconds': self.seconds}


def undo_name(items):
    """The undo entry for an import, such as "Insert 3 items"."""
    if len(items) == 1:
        return u'Insert {}'.format(items[0].name)
    return u'Insert {} items'.format(len(items))


def copy_items(items, host, clock=time.time):
    """Insert library views, legends, schedules, and sheets into the project.

    Args:
        items: Picked ``LibraryItem`` objects. Families are not copied here
            (see ``loading``); they are reported as not inserted.
        host: Revit adapter with:
            ``start(name)`` opens the transaction group;
            ``begin_phase(name)`` / ``end_phase()`` open and commit one
            transaction (``end_phase`` raises when Revit does not commit);
            ``finish()`` keeps the group as one undo; ``roll_back()``
            discards everything;
            ``copy_view(source_path, identity)`` copies one view in its own
            sub-transaction and returns a ``CopiedView`` or raises;
            ``sheet_views(item)`` lists the identities of the views and
            schedules a sheet shows;
            ``assemble_sheet(item, view_ids)`` builds the sheet from the
            copied views (``{identity: new_id}``) and returns a
            ``CopiedView`` or raises.

    Returns:
        ``CopyReport``.
    """
    started = clock()
    results = [ItemResult(item) for item in items]
    report = CopyReport(results)
    views = [r for r in results if r.item.kind in COPYABLE_VIEW_KINDS]
    sheets = [r for r in results if r.item.kind == SHEET]
    for result in results:
        if result.item.kind not in COPYABLE_VIEW_KINDS + (SHEET,):
            result.error = 'Families are loaded, not inserted.'
    if not views and not sheets:
        report.seconds = round(clock() - started, 3)
        return report

    copied = {}                     # (source, identity) -> CopiedView
    sheet_views = {}                # id(result) -> {identity: new_id}

    def copy_once(source_path, identity):
        key = (normalize_path(source_path), identity)
        if key not in copied:
            copied[key] = host.copy_view(source_path, identity)
            report.created_ids.append(copied[key].new_id)
            return copied[key], False
        return copied[key], True

    host.start(undo_name(items))
    try:
        host.begin_phase('Copy views')
        for result in views:
            try:
                view, _ = copy_once(result.item.source_path,
                                    result.item.identity)
                result.ok = True
                result.new_name = view.name
                result.renamed = view.renamed
                result.notes.extend(view.notes)
            except Exception as error:
                result.error = _text(error)
        for result in sheets:
            try:
                mapping = {}
                for identity in host.sheet_views(result.item):
                    try:
                        view, reused = copy_once(result.item.source_path,
                                                 identity)
                    except Exception as error:
                        # The sheet is still assembled with the other views.
                        result.notes.append(u'A view on the sheet was not '
                                            u'copied: {}'.format(_text(error)))
                        continue
                    mapping[identity] = view.new_id
                    if reused:
                        result.reused_views += 1
                    result.notes.extend(view.notes)
                sheet_views[id(result)] = mapping
            except Exception as error:
                result.error = _text(error)
        host.end_phase()

        ready = [r for r in sheets if id(r) in sheet_views]
        if ready:
            host.begin_phase('Assemble sheets')
            for result in ready:
                try:
                    sheet = host.assemble_sheet(result.item,
                                                sheet_views[id(result)])
                    report.created_ids.append(sheet.new_id)
                    result.ok = True
                    result.new_name = sheet.name
                    result.renamed = sheet.renamed
                    result.notes.extend(sheet.notes)
                except Exception as error:
                    result.error = _text(error)
            host.end_phase()

        if report.copied:
            host.finish()
        else:
            host.roll_back()
            report.rolled_back = True
            report.created_ids = []
            report.error = 'No item could be inserted.'
    except Exception as error:
        host.roll_back()
        report.rolled_back = True
        report.created_ids = []
        report.error = _text(error)
        for result in results:
            if result.ok:
                result.ok = False
                result.error = 'Rolled back with the whole import.'
    report.seconds = round(clock() - started, 3)
    return report


def _text(error):
    return u'{}'.format(error).split('\n')[0]


class TabCloser(object):
    """Decides which view tabs to close after an import, one idle tick at a time.

    Revit opens a tab for each created view after the command returns, so
    tabs cannot be prevented inside the transaction. Each tick, the host
    reports the open views and the active view; ``tick`` returns what to do.
    FSP-002 found that setting the active view during Idling throws, so an
    imported active view is left with a single view change request, and
    every other imported tab is closed.

    Args:
        created_ids: Ids of views made by the import.
        open_before_ids: Ids of views open before the import, in tab order.
        max_ticks: Give up after this many ticks.
        settle_ticks: Finish once no imported tab has been open for this
            many ticks after the first one appeared.
    """

    def __init__(self, created_ids, open_before_ids, max_ticks=300,
                 settle_ticks=5):
        self.created = set(created_ids)
        self.open_before = list(open_before_ids)
        self.max_ticks = max_ticks
        self.settle_ticks = settle_ticks
        self.ticks = 0
        self.seen_imported = False
        self.change_requested = False
        self.clear_since = None
        self.done = False

    def tick(self, open_ids, active_id):
        """Return ``(close_ids, switch_to_id)`` for this tick.

        ``switch_to_id`` is None unless the active tab is an imported view
        and no change has been requested yet. Check ``done`` afterwards.
        """
        self.ticks += 1
        before = set(self.open_before)
        imported = [view_id for view_id in open_ids
                    if view_id in self.created and view_id not in before]
        close_ids = [view_id for view_id in imported if view_id != active_id]
        switch_to = None
        if active_id in imported and not self.change_requested:
            fallback = [view_id for view_id in self.open_before
                        if view_id in open_ids or view_id not in self.created]
            if fallback:
                switch_to = fallback[0]
                self.change_requested = True
        if imported:
            self.seen_imported = True
            self.clear_since = None
        elif self.seen_imported and self.clear_since is None:
            self.clear_since = self.ticks
        settled = (self.clear_since is not None
                   and self.ticks - self.clear_since + 1 >= self.settle_ticks)
        if settled or self.ticks >= self.max_ticks:
            self.done = True
        return close_ids, switch_to
