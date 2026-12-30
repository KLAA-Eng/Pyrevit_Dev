"""Folder scanner for Family Studio libraries (FSP-004).

Finds the library files under the folder the user picks: ``.rfa`` family
files and ``.rvt`` library files. It reports problems per file or folder
instead of failing the whole scan, and flags exact copies and same-name
variants. It never opens a file in Revit; version checks and item extraction
belong to the Revit adapters (FSP-006).

Ported from the V1 ``FileSystemLibraryScanner`` with these changes:

- ``.rvt`` library files are found as well as ``.rfa`` files.
- Revit backup copies (``Name.0001.rfa``) are skipped and counted.
- A family's type catalog (same-named ``.txt`` beside the ``.rfa``) is noted
  from the same directory listing, with no extra file-system calls.
- Duplicate detection hashes only files whose size matches another file, so
  a scan over the shared server does not read every file in full.
- V1's persisted change detection is deferred with the persisted index.

The file system is reached through a small backend so the logic can be tested
outside Revit. Under IronPython the backend lists folders with
``System.IO.DirectoryInfo``, which returns size, time, and attributes in one
directory read. Under CPython it uses ``os.scandir``.
"""
import hashlib
import os
import re
import sys

RFA = 'rfa'
RVT = 'rvt'
LIBRARY_EXTENSIONS = {'.rfa': RFA, '.rvt': RVT}

# Revit writes backup copies as "<name>.<four digits>.<ext>".
_BACKUP_PATTERN = re.compile(r'\.\d{4}\.(rfa|rvt)$', re.IGNORECASE)

# Windows FILE_ATTRIBUTE_REPARSE_POINT: symbolic links and junctions.
_REPARSE_POINT = 0x400

_HASH_CHUNK = 1024 * 1024


class ScanEntry(object):
    """One directory entry as reported by a file-system backend."""

    def __init__(self, name, path, is_dir, is_reparse, size=0, modified=0.0):
        self.name = name
        self.path = path
        self.is_dir = is_dir
        self.is_reparse = is_reparse
        self.size = size
        self.modified = modified


class ScanFile(object):
    """One library file found by the scanner.

    Attributes:
        path: Full file path as the file system reported it.
        kind: ``rfa`` or ``rvt``.
        name: File name without its extension. For an ``.rfa`` this is the
            family name Revit uses.
        size: Size in bytes.
        modified: Last write time in UTC seconds since 1970.
        catalog_path: Path of the family's type catalog, or None.
        file_hash: SHA-256 hex digest, filled in only when duplicate
            detection needed it; otherwise None.
    """

    def __init__(self, path, kind, name, size, modified, catalog_path=None):
        self.path = path
        self.kind = kind
        self.name = name
        self.size = size
        self.modified = modified
        self.catalog_path = catalog_path
        self.file_hash = None

    def __repr__(self):
        return 'ScanFile({!r})'.format(self.path)


class ScanIssue(object):
    """A folder or file the scanner could not read, and why."""

    def __init__(self, path, message):
        self.path = path
        self.message = message

    def __repr__(self):
        return 'ScanIssue({!r}, {!r})'.format(self.path, self.message)


class ScanResult(object):
    """Outcome of one scan.

    Attributes:
        files: ``ScanFile`` objects ordered case-insensitively by path.
        issues: ``ScanIssue`` objects in the order they were found.
        skipped_backups: Number of Revit backup copies left out.
        cancelled: True when the scan stopped early at the caller's request;
            ``files`` then holds what was found before stopping.
    """

    def __init__(self, files, issues, skipped_backups=0, cancelled=False):
        self.files = files
        self.issues = issues
        self.skipped_backups = skipped_backups
        self.cancelled = cancelled

    def count(self, kind):
        return sum(1 for item in self.files if item.kind == kind)


class DuplicateInfo(object):
    """Duplicate signals for one file, matching V1's labels.

    Attributes:
        exact_copy_count: Files with identical content, this one included.
        name_variant_count: Distinct contents among same-kind files with the
            same name, this one included.
    """

    def __init__(self, exact_copy_count=1, name_variant_count=1):
        self.exact_copy_count = exact_copy_count
        self.name_variant_count = name_variant_count

    @property
    def has_exact_copies(self):
        return self.exact_copy_count > 1

    @property
    def has_name_variants(self):
        return self.name_variant_count > 1

    @property
    def label(self):
        if self.has_exact_copies:
            return 'Exact copy ({} paths)'.format(self.exact_copy_count)
        if self.has_name_variants:
            return 'Same-name variant ({} versions)'.format(
                self.name_variant_count)
        return 'Unique'


def is_backup_name(file_name):
    """Return True for a Revit backup copy such as ``Desk.0003.rfa``."""
    return bool(_BACKUP_PATTERN.search(file_name or ''))


def library_kind(file_name):
    """Return ``rfa`` or ``rvt`` for a library file name, else None."""
    extension = os.path.splitext(file_name or '')[1].lower()
    return LIBRARY_EXTENSIONS.get(extension)


def scan(roots, file_system=None, should_cancel=None, progress=None):
    """Find library files under one or more folders.

    Args:
        roots: A folder path, or a list of folder paths. Overlapping folders
            are allowed; each file is reported once.
        file_system: Backend to use; defaults to ``LocalFileSystem()``.
        should_cancel: Optional callable checked before each folder; when it
            returns True the scan stops and the result is marked cancelled.
        progress: Optional callable given ``(folders_read, files_found)``
            after each folder.

    Returns:
        A ``ScanResult``.
    """
    if isinstance(roots, _string_type()):
        roots = [roots]
    fs = file_system or LocalFileSystem()
    found = {}
    issues = []
    state = {'backups': 0, 'folders': 0, 'cancelled': False}

    for root in roots:
        if state['cancelled']:
            break
        _scan_root(root, fs, found, issues, state, should_cancel, progress)

    files = sorted(found.values(), key=lambda item: item.path.lower())
    return ScanResult(files, issues, state['backups'], state['cancelled'])


def _scan_root(root, fs, found, issues, state, should_cancel, progress):
    if not root or not root.strip():
        issues.append(ScanIssue(root or '', 'Library folder is empty.'))
        return
    root = fs.full_path(root.strip())
    try:
        if not fs.is_dir(root):
            issues.append(ScanIssue(root, 'Library folder does not exist.'))
            return
        if fs.is_reparse(root):
            issues.append(ScanIssue(
                root, 'Linked folders (symbolic links or junctions) are not '
                      'scanned.'))
            return
    except Exception as error:
        issues.append(ScanIssue(
            root, 'Library folder could not be read: {}'.format(error)))
        return

    pending = [root]
    while pending:
        if should_cancel is not None and should_cancel():
            state['cancelled'] = True
            return
        folder = pending.pop()
        children = _scan_folder(folder, fs, found, issues, state)
        # Reverse so the stack visits sub-folders in name order.
        pending.extend(reversed(children))
        state['folders'] += 1
        if progress is not None:
            progress(state['folders'], len(found))


def _scan_folder(folder, fs, found, issues, state):
    """Record one folder's library files and return its sub-folders."""
    try:
        entries = fs.list_entries(folder)
    except Exception as error:
        issues.append(ScanIssue(
            folder, 'Folder could not be read: {}'.format(error)))
        return []

    catalogs = {}
    for entry in entries:
        if not entry.is_dir and entry.name.lower().endswith('.txt'):
            catalogs[entry.name.lower()] = entry.path

    children = []
    for entry in sorted(entries, key=lambda value: value.name.lower()):
        if entry.is_dir:
            if entry.is_reparse:
                issues.append(ScanIssue(
                    entry.path, 'Linked folders (symbolic links or junctions) '
                                'are not scanned.'))
            else:
                children.append(entry.path)
            continue

        kind = library_kind(entry.name)
        if kind is None:
            continue
        if is_backup_name(entry.name):
            state['backups'] += 1
            continue
        if entry.is_reparse:
            issues.append(ScanIssue(
                entry.path, 'Linked files (symbolic links) are not scanned.'))
            continue

        key = entry.path.lower()
        if key in found:
            continue
        name = os.path.splitext(entry.name)[0]
        catalog = None
        if kind == RFA:
            catalog = catalogs.get(name.lower() + '.txt')
        found[key] = ScanFile(entry.path, kind, name, entry.size,
                              entry.modified, catalog)
    return children


def find_duplicates(files, hasher=None):
    """Flag exact copies and same-name variants among scanned files.

    A file is hashed only when another file has the same size, because files
    of different sizes cannot be identical. Hashes are stored on each
    ``ScanFile.file_hash``. A file that cannot be read is treated as unique
    content and is reported in the returned issues.

    Args:
        files: ``ScanFile`` objects, usually ``ScanResult.files``.
        hasher: Callable taking a path and returning a hex digest; defaults
            to SHA-256 of the file's bytes.

    Returns:
        ``(info_by_path, issues)``: a dict from ``ScanFile.path`` to
        ``DuplicateInfo``, and a list of ``ScanIssue`` for unreadable files.
    """
    hasher = hasher or sha256_file
    issues = []

    by_size = {}
    for item in files:
        by_size.setdefault(item.size, []).append(item)
    for group in by_size.values():
        if len(group) < 2:
            continue
        for item in group:
            if item.file_hash is not None:
                continue
            try:
                item.file_hash = hasher(item.path)
            except Exception as error:
                issues.append(ScanIssue(
                    item.path, 'File could not be read for duplicate '
                               'checking: {}'.format(error)))

    by_hash = {}
    for item in files:
        if item.file_hash is not None:
            by_hash.setdefault(item.file_hash, []).append(item)

    by_name = {}
    for item in files:
        by_name.setdefault((item.kind, item.name.lower()), []).append(item)

    info = {}
    for item in files:
        exact = len(by_hash.get(item.file_hash, [item])) \
            if item.file_hash is not None else 1
        contents = set(_content_identity(other)
                       for other in by_name[(item.kind, item.name.lower())])
        info[item.path] = DuplicateInfo(exact, len(contents))
    return info, issues


def _content_identity(item):
    # Same hash means same content. Without a hash the file's size was unique
    # among all files, so its content differs from every other file.
    if item.file_hash is not None:
        return ('hash', item.file_hash)
    return ('path', item.path.lower())


def sha256_file(path):
    """Return the SHA-256 hex digest of a file, read in chunks."""
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        while True:
            chunk = stream.read(_HASH_CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest().upper()


def _string_type():
    """Return the string base type for IronPython 2.7 and CPython 3."""
    try:
        return basestring  # noqa: F821 (IronPython 2.7)
    except NameError:
        return str


class LocalFileSystem(object):
    """File-system backend for the machine the scan runs on."""

    def __init__(self):
        self._dotnet = sys.platform == 'cli'

    def full_path(self, path):
        return os.path.abspath(path)

    def is_dir(self, path):
        return os.path.isdir(path)

    def is_reparse(self, path):
        if self._dotnet:
            from System.IO import File, FileAttributes
            attributes = File.GetAttributes(path)
            return (attributes & FileAttributes.ReparsePoint) \
                == FileAttributes.ReparsePoint
        stat = os.lstat(path)
        attributes = getattr(stat, 'st_file_attributes', None)
        if attributes is not None:
            return bool(attributes & _REPARSE_POINT)
        return os.path.islink(path)

    def list_entries(self, folder):
        if self._dotnet:
            return self._list_dotnet(folder)
        return self._list_scandir(folder)

    @staticmethod
    def _list_dotnet(folder):
        from System import DateTime, DateTimeKind
        from System.IO import DirectoryInfo, FileAttributes
        epoch = DateTime(1970, 1, 1, 0, 0, 0, DateTimeKind.Utc)
        entries = []
        for info in DirectoryInfo(folder).EnumerateFileSystemInfos():
            attributes = info.Attributes
            is_dir = (attributes & FileAttributes.Directory) \
                == FileAttributes.Directory
            is_reparse = (attributes & FileAttributes.ReparsePoint) \
                == FileAttributes.ReparsePoint
            size = 0 if is_dir else int(info.Length)
            modified = (info.LastWriteTimeUtc - epoch).TotalSeconds
            entries.append(ScanEntry(info.Name, info.FullName, is_dir,
                                     is_reparse, size, modified))
        return entries

    @staticmethod
    def _list_scandir(folder):
        entries = []
        for item in os.scandir(folder):
            stat = item.stat(follow_symlinks=False)
            attributes = getattr(stat, 'st_file_attributes', 0) or 0
            is_reparse = item.is_symlink() or bool(attributes & _REPARSE_POINT)
            is_dir = item.is_dir(follow_symlinks=False) or (
                is_reparse and os.path.isdir(item.path))
            size = 0 if is_dir else stat.st_size
            entries.append(ScanEntry(item.name, item.path, is_dir,
                                     is_reparse, size, stat.st_mtime))
        return entries
