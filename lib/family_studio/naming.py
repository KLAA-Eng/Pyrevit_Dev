"""Name-clash rule for items Family Studio copies into a project.

Owner decision (2026-12-24): when a copied view, legend, schedule, sheet
number, or reference plane name already exists in the destination project,
append ``" copy1"``; if that is also taken, ``" copy2"``, and so on. The same
rule applies to every unique-name item so results are predictable.
"""

COPY_SUFFIX = ' copy'


def unique_copy_name(base_name, existing_names, case_sensitive=False):
    """Return ``base_name`` or the first free ``"<base> copyN"`` variant.

    Args:
        base_name: The name as it appears in the library.
        existing_names: Iterable of names already used in the destination.
        case_sensitive: Revit compares most names case-insensitively, so the
            default treats "Detail A" and "detail a" as a clash.

    Returns:
        A name not present in ``existing_names``.
    """
    if not base_name:
        raise ValueError('A name is required.')

    def fold(value):
        return value if case_sensitive else value.lower()

    taken = set(fold(name) for name in existing_names if name)
    if fold(base_name) not in taken:
        return base_name
    index = 1
    while True:
        candidate = '{}{}{}'.format(base_name, COPY_SUFFIX, index)
        if fold(candidate) not in taken:
            return candidate
        index += 1


class NameAllocator(object):
    """Allocate unique names across a batch, remembering each name it hands out.

    Use one allocator per name scope (views, sheet numbers, reference planes)
    for one import, so two items in the same batch never get the same name.
    """

    def __init__(self, existing_names, case_sensitive=False):
        self._case_sensitive = case_sensitive
        self._taken = set()
        for name in existing_names:
            if name:
                self._taken.add(self._fold(name))
        self.renamed = []

    def _fold(self, value):
        return value if self._case_sensitive else value.lower()

    def allocate(self, base_name):
        """Return a unique name and reserve it."""
        name = unique_copy_name(base_name, self._taken, self._case_sensitive)
        self._taken.add(self._fold(name))
        if name != base_name:
            self.renamed.append((base_name, name))
        return name
