"""Revit file-version rules for Family Studio library files.

Owner-approved behavior (2026-12-24, rebuild plan question 2):

- match: open with no message.
- older: warn that Revit upgrades the file in memory (never saved), which
  can take several minutes; the user chooses Continue or Cancel, and the UI
  makes Cancel the default. FSP-002 measured 471 s to upgrade a 2020 library
  in Revit 2024, against 5.9 s for the matching 2024 library.
- newer: block, because Revit cannot open newer files.
- unknown: the saved version could not be read; open, and report it.
"""

MATCH = 'match'
OLDER = 'older'
NEWER = 'newer'
UNKNOWN = 'unknown'

ALLOW = 'allow'
CONFIRM = 'confirm'
BLOCK = 'block'


def parse_version_year(text):
    """Return the four-digit Revit year found in version text, or None.

    Handles ``BasicFileInfo.Format`` values such as ``"2024"`` and older
    ``SavedInVersion`` strings such as ``"Autodesk Revit 2024 (Build: ...)"``.

    Args:
        text: Version text from the host, or None.

    Returns:
        An int such as 2024, or None when no year is present.
    """
    if not text:
        return None
    cleaned = str(text)
    for separator in '()[],:':
        cleaned = cleaned.replace(separator, ' ')
    for token in cleaned.split():
        if len(token) == 4 and token.isdigit() and token.startswith('20'):
            return int(token)
    return None


def classify(file_version, running_version):
    """Compare a file's saved version with the running Revit version."""
    if not file_version or not running_version:
        return UNKNOWN
    if file_version == running_version:
        return MATCH
    if file_version < running_version:
        return OLDER
    return NEWER


def gate(file_name, file_version, running_version):
    """Return the user-facing decision for opening one library file.

    Args:
        file_name: Display name of the file (no directory).
        file_version: Saved Revit year, or None when unreadable.
        running_version: Running Revit year.

    Returns:
        A dict with ``status`` (match/older/newer/unknown), ``action``
        (allow/confirm/block), and ``message`` (empty for a silent allow).
    """
    status = classify(file_version, running_version)
    if status == MATCH:
        return {'status': status, 'action': ALLOW, 'message': ''}
    if status == NEWER:
        return {
            'status': status,
            'action': BLOCK,
            'message': ('{} is saved in Revit {}. You are running Revit {}, '
                        'and Revit cannot open files saved in a newer version. '
                        'Choose the Revit {} library instead.').format(
                            file_name, file_version, running_version,
                            running_version),
        }
    if status == OLDER:
        return {
            'status': status,
            'action': CONFIRM,
            'message': ('{} is saved in Revit {}. You are running Revit {}. '
                        'Revit must upgrade it in memory, which can take '
                        'several minutes and slow your computer. The library '
                        'file is not changed. Choosing the Revit {} library '
                        'is recommended. Continue anyway?').format(
                            file_name, file_version, running_version,
                            running_version),
        }
    return {
        'status': status,
        'action': ALLOW,
        'message': ('The Revit version of {} could not be read. Family Studio '
                    'will try to open it.').format(file_name),
    }


def summarize_mismatches(file_versions, running_version):
    """Summarize per-file version status for a scanned folder.

    Args:
        file_versions: Mapping of display file name to saved year (or None).
        running_version: Running Revit year.

    Returns:
        A dict with counts per status, the mismatched file names per status,
        and a one-line status-bar ``message`` (empty when all files match).
    """
    counts = {MATCH: 0, OLDER: 0, NEWER: 0, UNKNOWN: 0}
    files = {OLDER: [], NEWER: [], UNKNOWN: []}
    for name in sorted(file_versions, key=lambda value: value.lower()):
        status = classify(file_versions[name], running_version)
        counts[status] += 1
        if status != MATCH:
            files[status].append(name)
    parts = []
    if counts[NEWER]:
        parts.append('{} newer than Revit {} (cannot load)'.format(
            counts[NEWER], running_version))
    if counts[OLDER]:
        parts.append('{} older (will upgrade on load)'.format(counts[OLDER]))
    if counts[UNKNOWN]:
        parts.append('{} unknown version'.format(counts[UNKNOWN]))
    message = ''
    if parts:
        message = 'Version mismatch: ' + ', '.join(parts) + '.'
    return {'counts': counts, 'files': files, 'message': message}
