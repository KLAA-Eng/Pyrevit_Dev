# -*- coding: utf-8 -*-
"""Plan collision-safe Detail Number changes for one sheet.

Revit rejects a Detail Number already used by another viewport on the same
sheet, so swapping numbers in one pass fails. The plan written here gives
every changing viewport a unique temporary number first, then its final
number, which the command applies inside one transaction. The module has no
Revit dependency.
"""

# Final numbers are plain integers starting at 1, matching the Dynamo graph's
# Sequence(1, n, 1) passed through String from Object.
DEFAULT_START = 1

# Temporary numbers only exist inside the transaction. The prefix keeps them
# visibly distinct if a failure report ever shows one.
TEMP_PREFIX = u'RN-TMP-'

ROLE_RENUMBER = 'renumber'
ROLE_RELOCATE = 'relocate'


class PlanRow(object):
    """One viewport's planned change.

    Attributes:
        key: Caller identifier for the viewport.
        name: Display name for reports.
        old: Current Detail Number text.
        new: Planned Detail Number text.
        role: `renumber` for ordered details or `relocate` for an excluded
            viewport moved off a number the details need.
    """

    def __init__(self, key, name, old, new, role):
        self.key = key
        self.name = name
        self.old = old
        self.new = new
        self.role = role

    @property
    def changed(self):
        return self.old != self.new


class SheetPlan(object):
    """Planned Detail Number changes for one sheet.

    Attributes:
        rows: Ordered details as PlanRow values, in final-number order.
        relocations: Excluded viewports moved to free numbers.
        conflicts: Excluded viewports whose numbers collide with the plan.
        blocked_reason: Non-empty text when the sheet must not be written.
        temp_steps: `(key, temporary_number)` writes for pass one.
        final_steps: `(key, final_number)` writes for pass two.
    """

    def __init__(self):
        self.rows = []
        self.relocations = []
        self.conflicts = []
        self.blocked_reason = u''
        self.temp_steps = []
        self.final_steps = []

    @property
    def blocked(self):
        return bool(self.blocked_reason)

    @property
    def change_count(self):
        """Return how many viewports this plan writes."""
        return len(self.final_steps)


def _text(value):
    """Return a Detail Number as text, treating None as empty."""
    if value is None:
        return u''
    return u'{}'.format(value)


def final_numbers(count, start=DEFAULT_START):
    """Return `count` final Detail Number strings beginning at `start`."""
    return [u'{}'.format(start + index) for index in range(count)]


def _free_integers(used, first, count):
    """Return `count` integer strings at or above `first` not in `used`."""
    result = []
    candidate = first
    while len(result) < count:
        text = u'{}'.format(candidate)
        if text not in used:
            result.append(text)
        candidate += 1
    return result


def _temp_numbers(used, count):
    """Return `count` temporary numbers that collide with nothing in `used`."""
    result = []
    candidate = 1
    while len(result) < count:
        text = u'{}{}'.format(TEMP_PREFIX, candidate)
        if text not in used:
            result.append(text)
        candidate += 1
    return result


def plan_sheet(ordered, excluded=(), relocate_conflicts=False,
               start=DEFAULT_START):
    """Plan Detail Number writes for one sheet.

    Args:
        ordered: Sequence of `(key, current_number, name)` for details to
            renumber, already in final order.
        excluded: Sequence of `(key, current_number, name)` for viewports on
            the same sheet that are not renumbered.
        relocate_conflicts: When True, an excluded viewport holding a number
            the details need is moved to the next free integer above the
            detail range. When False, such a sheet is blocked instead.
        start: First final number.

    Returns:
        A SheetPlan. A blocked plan contains rows for preview but no steps.
    """
    plan = SheetPlan()
    finals = final_numbers(len(ordered), start)
    for (key, old, name), new in zip(ordered, finals):
        plan.rows.append(PlanRow(key, name, _text(old), new, ROLE_RENUMBER))

    final_set = set(finals)
    excluded_rows = [(key, _text(old), name) for key, old, name in excluded]
    plan.conflicts = [
        PlanRow(key, name, old, old, ROLE_RELOCATE)
        for key, old, name in excluded_rows if old in final_set]

    if plan.conflicts and not relocate_conflicts:
        plan.blocked_reason = (
            u'Viewport(s) not being renumbered already use number(s) {}.'
            .format(u', '.join(row.old for row in plan.conflicts)))
        return plan

    if plan.conflicts:
        # Relocated numbers must avoid the final range and every excluded
        # viewport that keeps its current number.
        kept = set(old for _key, old, _name in excluded_rows
                   if old not in final_set)
        free = _free_integers(final_set | kept, start + len(finals),
                              len(plan.conflicts))
        for row, new in zip(plan.conflicts, free):
            row.new = new
            plan.relocations.append(row)

    changing = [row for row in plan.rows + plan.relocations if row.changed]
    used = set(row.old for row in plan.rows)
    used.update(old for _key, old, _name in excluded_rows)
    used.update(row.new for row in plan.rows + plan.relocations)
    temps = _temp_numbers(used, len(changing))

    # INVARIANT: Every temporary write precedes every final write, so no
    # final number is written while another viewport still holds it.
    plan.temp_steps = [(row.key, temp) for row, temp in zip(changing, temps)]
    plan.final_steps = [(row.key, row.new) for row in changing]
    return plan


def preview_rows(plan):
    """Return report rows `[order, name, old, new, status]` for one plan."""
    rows = []
    for index, row in enumerate(plan.rows):
        if plan.blocked:
            status = u'Blocked'
        elif row.changed:
            status = u'Change'
        else:
            status = u'Unchanged'
        rows.append([u'{}'.format(index + 1), row.name, row.old or u'(blank)',
                     row.new, status])
    for row in plan.relocations:
        rows.append([u'-', row.name, row.old, row.new,
                     u'Moved (not a detail)'])
    return rows
