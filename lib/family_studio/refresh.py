"""Refresh Library: build the session catalog from a picked folder (FSP-006).

This module decides what happens to each file; the Revit work is done by a
host object the caller supplies, so the decisions can be tested outside
Revit. In Revit the host is ``revit_library.RevitLibraryHost``.

The host provides:

- ``running_version``: the running Revit year.
- ``read_saved_version(path)``: ``(year or None, is_workshared)`` without
  opening the file.
- ``confirm_older(message)``: ask the user whether to open an older library;
  True to continue.
- ``open_library(path, is_workshared)``: open a library ``.rvt`` in the
  background and return the document.
- ``extract_items(document, path, saved_version)``: ``LibraryItem`` objects
  for the document's drafting views, legends, schedules, sheets, and
  families, with ``path`` as their source.
- ``save_upgraded_copy(document, copy_path)``: save an upgraded document to
  a local copy (never over the library).
- ``close_library(document)``: close without saving.
- ``read_family_details(path)``: ``part_atom.FamilyDetails`` for an
  ``.rfa``.

Families are listed straight from the folder scan. Details already in the
per-user cache are used at once; others are read on demand with
``fill_family_details`` (owner decision 2026-12-30). A family with a type
catalog lists the catalog's types even before its details are read.
"""
import os
import time

from family_studio import scanner, versions
from family_studio.models import FAMILY, SOURCE_RFA, SOURCE_RVT, LibraryItem
from family_studio.type_catalog import read_catalog

# Progress stages.
STAGE_SCAN = 'scan'
STAGE_FAMILIES = 'families'
STAGE_LIBRARIES = 'libraries'
STAGE_DETAILS = 'details'

# How a library file was opened.
OPENED_LIBRARY = 'library'
OPENED_UPGRADED_COPY = 'upgraded copy'


class LibraryOutcome(object):
    """What happened to one library ``.rvt`` during a refresh.

    Attributes:
        path: The library file.
        saved_version: Saved Revit year, or None.
        status: ``versions`` status (match/older/newer/unknown).
        opened_from: ``OPENED_LIBRARY``, ``OPENED_UPGRADED_COPY``, or ''.
        item_count: Items added to the catalog.
        seconds: Time spent on the file.
        skip_reason: Why its items were not read, or ''.
        upgrade_saved: True when an upgraded local copy was saved.
        warning: A problem that did not stop the file being read, or ''.
        dismissed: Dialogs and failures the host handled automatically
            while opening the file (from the host's optional ``dismissed``
            list).
    """

    def __init__(self, path, saved_version, status):
        self.path = path
        self.saved_version = saved_version
        self.status = status
        self.opened_from = ''
        self.item_count = 0
        self.seconds = 0.0
        self.skip_reason = ''
        self.upgrade_saved = False
        self.warning = ''
        self.dismissed = []


class RefreshReport(object):
    """Outcome of one refresh.

    Attributes:
        folder: The folder that was scanned.
        scan: The ``scanner.ScanResult``.
        duplicates: Dict from file path to ``scanner.DuplicateInfo``.
        issues: Scan and duplicate-check ``scanner.ScanIssue`` objects.
        libraries: ``LibraryOutcome`` objects, one per library ``.rvt``.
        family_count: Families listed.
        families_with_details: Families whose details came from the cache.
        families_pruned: Cache entries dropped for families now missing.
        cancelled: True when the user stopped the refresh.
        seconds: Total time.
    """

    def __init__(self, folder):
        self.folder = folder
        self.scan = None
        self.duplicates = {}
        self.issues = []
        self.libraries = []
        self.family_count = 0
        self.families_with_details = 0
        self.families_pruned = 0
        self.cancelled = False
        self.seconds = 0.0


def refresh(folder, host, catalog, details_cache, upgrade_cache=None,
            scan=None, catalog_reader=None, should_cancel=None,
            progress=None, read_family_versions=True, documents=None):
    """Scan a folder and fill the session catalog.

    The catalog is cleared first. The details cache may be pruned; call its
    ``save`` afterwards.

    Args:
        folder: Folder the user picked.
        host: Revit host (see the module docstring).
        catalog: ``catalog.SessionCatalog`` to fill.
        details_cache: ``details_cache.FamilyDetailsCache``, loaded.
        upgrade_cache: Optional ``upgrade_cache.UpgradeCache``; without it,
            older libraries are upgraded every time.
        scan: Scanner function (defaults to ``scanner.scan``).
        catalog_reader: Type catalog reader (defaults to
            ``type_catalog.read_catalog``).
        should_cancel: Optional callable; True stops the refresh between
            files.
        progress: Optional callable given ``(stage, done, total, name)``.
        read_family_versions: Read each uncached family's saved version
            with the host (fast, no open), so mismatches show at once.
        documents: Optional ``previews.DocumentPool``. Libraries read
            successfully are handed to it and stay open for previews and
            copies; without it they are closed.

    Returns:
        A ``RefreshReport``.
    """
    started = time.time()
    scan = scan or scanner.scan
    catalog_reader = catalog_reader or read_catalog
    cancelled = should_cancel or (lambda: False)
    report_progress = progress or (lambda stage, done, total, name: None)
    report = RefreshReport(folder)

    catalog.clear()
    catalog.running_version = host.running_version
    report_progress(STAGE_SCAN, 0, 0, os.path.basename(folder))
    report.scan = scan(folder, should_cancel=should_cancel)
    report.issues.extend(report.scan.issues)
    if report.scan.cancelled:
        report.cancelled = True
        report.seconds = round(time.time() - started, 3)
        return report

    report.duplicates, hash_issues = scanner.find_duplicates(report.scan.files)
    report.issues.extend(hash_issues)

    families = [item for item in report.scan.files if item.kind == scanner.RFA]
    libraries = [item for item in report.scan.files
                 if item.kind == scanner.RVT]

    for index, scan_file in enumerate(families):
        if cancelled():
            report.cancelled = True
            break
        report_progress(STAGE_FAMILIES, index, len(families), scan_file.name)
        details = details_cache.get(scan_file.path, scan_file.size,
                                    scan_file.modified)
        # The saved version always comes from BasicFileInfo; Part Atom
        # reports the running Revit instead.
        saved_version = None
        if read_family_versions:
            saved_version = _safe_version(host, scan_file.path)
        item = family_item(scan_file, details, catalog_reader)
        item.saved_version = saved_version
        catalog.add_source(scan_file.path, SOURCE_RFA, saved_version)
        catalog.add(item)
        catalog.mark_source_loaded(scan_file.path)
        report.family_count += 1
        if details is not None:
            report.families_with_details += 1

    if not report.cancelled:
        report.families_pruned = details_cache.prune(
            folder, [item.path for item in families])

    for index, scan_file in enumerate(libraries):
        if report.cancelled or cancelled():
            report.cancelled = True
            break
        report_progress(STAGE_LIBRARIES, index, len(libraries), scan_file.name)
        report.libraries.append(_read_library(
            scan_file, host, catalog, upgrade_cache, documents))

    report.seconds = round(time.time() - started, 3)
    return report


def family_item(scan_file, details=None, catalog_reader=None):
    """Build the catalog item for one scanned ``.rfa``.

    With details, the item carries the category, types, and parameters.
    Without them it carries the family name and, when a type catalog sits
    beside the file, the catalog's type names.
    """
    category = ''
    type_names = []
    parameters = {}
    if details is not None:
        category = details.category
        type_names = details.type_names
        parameters = details.search_parameters()
    elif scan_file.catalog_path:
        reader = catalog_reader or read_catalog
        try:
            type_names = [entry.name for entry in
                          reader(scan_file.catalog_path).types]
        except Exception:
            type_names = []
    return LibraryItem(FAMILY, scan_file.name, scan_file.path, SOURCE_RFA,
                       identity=scan_file.name, category=category,
                       type_names=type_names, parameters=parameters,
                       file_hash=scan_file.file_hash)


def fill_family_details(scan_file, host, catalog, details_cache):
    """Read one family's details, cache them, and update its catalog item.

    Uses the cache when the file is unchanged. Call the cache's ``save``
    when convenient (for example when the window closes).

    Returns:
        ``(item, details, from_cache)``.

    Raises:
        Whatever the host raises when the family cannot be read.
    """
    details = details_cache.get(scan_file.path, scan_file.size,
                                scan_file.modified)
    from_cache = details is not None
    if details is None:
        details = host.read_family_details(scan_file.path)
        details_cache.put(scan_file.path, scan_file.size, scan_file.modified,
                          details)
    item = family_item(scan_file, details)
    previous = catalog.get(item.key)
    if previous is not None:
        item.saved_version = previous.saved_version
    else:
        item.saved_version = _safe_version(host, scan_file.path)
    catalog.add(item)
    return item, details, from_cache


def fill_all_family_details(scan_files, host, catalog, details_cache,
                            should_cancel=None, progress=None):
    """Read details for every family not yet cached.

    Returns:
        ``(read_count, failures)`` where failures is a list of
        ``(path, message)``.
    """
    cancelled = should_cancel or (lambda: False)
    report_progress = progress or (lambda stage, done, total, name: None)
    pending = [item for item in scan_files if item.kind == scanner.RFA and
               details_cache.get(item.path, item.size, item.modified) is None]
    read_count = 0
    failures = []
    for index, scan_file in enumerate(pending):
        if cancelled():
            break
        report_progress(STAGE_DETAILS, index, len(pending), scan_file.name)
        try:
            fill_family_details(scan_file, host, catalog, details_cache)
            read_count += 1
        except Exception as error:
            failures.append((scan_file.path, str(error)))
    return read_count, failures


def _safe_version(host, path):
    try:
        return host.read_saved_version(path)[0]
    except Exception:
        return None


def _read_library(scan_file, host, catalog, upgrade_cache, documents=None):
    started = time.time()
    try:
        saved_version, is_workshared = host.read_saved_version(scan_file.path)
    except Exception as error:
        saved_version, is_workshared = None, False
        warning = 'Saved version could not be read: {}'.format(error)
    else:
        warning = ''
    name = os.path.basename(scan_file.path)
    gate = versions.gate(name, saved_version, host.running_version)
    outcome = LibraryOutcome(scan_file.path, saved_version, gate['status'])
    outcome.warning = warning
    catalog.add_source(scan_file.path, SOURCE_RVT, saved_version)

    open_path = scan_file.path
    opened_from = OPENED_LIBRARY
    save_copy_to = None
    if gate['action'] == versions.BLOCK:
        return _skip(outcome, catalog, gate['message'], started)
    if gate['action'] == versions.CONFIRM:
        cached = None
        if upgrade_cache is not None:
            cached = upgrade_cache.find(scan_file.path, scan_file.size,
                                        scan_file.modified,
                                        host.running_version)
        if cached:
            open_path, opened_from = cached, OPENED_UPGRADED_COPY
        elif not host.confirm_older(gate['message']):
            return _skip(outcome, catalog, 'Skipped: the user chose not to '
                         'upgrade this older library.', started)
        elif upgrade_cache is not None:
            save_copy_to = upgrade_cache.copy_path(scan_file.path,
                                                   host.running_version)

    document = None
    try:
        try:
            document = host.open_library(open_path, is_workshared)
        finally:
            outcome.dismissed = list(getattr(host, 'dismissed', None) or [])
        if save_copy_to:
            try:
                upgrade_cache.prepare()
                host.save_upgraded_copy(document, save_copy_to)
                upgrade_cache.record(scan_file.path, scan_file.size,
                                     scan_file.modified, host.running_version,
                                     saved_version)
                outcome.upgrade_saved = True
            except Exception as error:
                outcome.warning = ('The upgraded copy could not be saved; '
                                   'the next refresh will upgrade again: '
                                   '{}'.format(error))
        items = host.extract_items(document, scan_file.path, saved_version)
        outcome.item_count = catalog.add_many(items)
        outcome.opened_from = opened_from
        catalog.mark_source_loaded(scan_file.path)
        if documents is not None:
            # Reopen from the upgraded copy when one was just saved.
            reopen_path = save_copy_to if outcome.upgrade_saved else open_path
            documents.adopt(scan_file.path, document, reopen_path,
                            is_workshared)
            document = None
    except Exception as error:
        _skip(outcome, catalog, 'Could not be read: {}'.format(error), started)
    finally:
        if document is not None:
            try:
                host.close_library(document)
            except Exception as error:
                outcome.warning = outcome.warning or (
                    'The library did not close cleanly: {}'.format(error))
    outcome.seconds = round(time.time() - started, 3)
    return outcome


def _skip(outcome, catalog, reason, started):
    outcome.skip_reason = reason
    outcome.seconds = round(time.time() - started, 3)
    catalog.mark_source_skipped(outcome.path, reason)
    return outcome
