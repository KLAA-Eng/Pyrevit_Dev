# -*- coding: utf-8 -*-
from __future__ import print_function

__title__ = "Renumber Details"
__version__ = "v0.0"

# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
#==================================================
# Imports
import traceback

from pyrevit import DB, forms, revit, script

from GUI.forms import select_from_dict
from renumber_details.layout import ViewportBox, order_viewports
from renumber_details.numbering import plan_sheet, preview_rows


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
#==================================================
# Variables
COMMAND_TITLE = __title__
TRANSACTION_NAME = 'Renumber Details on Sheet'

# The Dynamo graph renumbered only viewports whose type parameter Show Title
# equals 1 (Yes); untitled viewports such as key plans keep their numbers.
SHOW_TITLE_YES = 1

MOVE_OPTION = 'Move them to free numbers'
SKIP_OPTION = 'Skip those sheets'
WRITE_ALL_OPTION = 'Renumber'
WRITE_CLEAR_OPTION = 'Renumber unflagged sheets only'
CANCEL_OPTION = 'Cancel'


# ╔═╗╦ ╦╔╗╔╔═╗╔╦╗╦╔═╗╔╗╔╔═╗
# ╠╣ ║ ║║║║║   ║ ║║ ║║║║╚═╗
# ╚  ╚═╝╝╚╝╚═╝ ╩ ╩╚═╝╝╚╝╚═╝
#==================================================
# Functions
def _stop(message):
    forms.alert(message, title=COMMAND_TITLE, warn_icon=True)
    script.exit()


def _element_id_value(element_id):
    """Return an ElementId's integer value across Revit 2024+ builds."""
    # COMPAT: Revit 2024 added ElementId.Value; Revit 2026 removed
    # IntegerValue. Try the current name first.
    for property_name in ('Value', 'IntegerValue'):
        try:
            return int(getattr(element_id, property_name))
        except Exception:
            pass
    return None


def _sheet_label(sheet):
    return u'{} - {}'.format(sheet.SheetNumber, sheet.Name)


def _rect(outline):
    """Return a Revit Outline as `(min_x, min_y, max_x, max_y)` in feet."""
    low = outline.MinimumPoint
    high = outline.MaximumPoint
    return (low.X, low.Y, high.X, high.Y)


def _collect_sheets(doc):
    """Return non-placeholder sheets; placeholders cannot hold viewports."""
    return [
        sheet for sheet in DB.FilteredElementCollector(doc)
        .OfClass(DB.ViewSheet)
        .ToElements()
        if not sheet.IsPlaceholder
    ]


def _select_sheets(sheets, active_view):
    """Ask for sheets, pre-checking the active sheet when one is open."""
    options = dict((_sheet_label(sheet), sheet) for sheet in sheets)
    checked = []
    if isinstance(active_view, DB.ViewSheet):
        checked.append(_sheet_label(active_view))
    selected = select_from_dict(
        options,
        title=COMMAND_TITLE,
        label='Select sheets to renumber:',
        button_name='Preview Renumbering',
        version='DevSandbox ' + __version__,
        SelectMultiple=True,
        initial_checked_names=checked,
    )
    if not selected:
        _stop('Select at least one sheet.')
    return sorted(selected, key=lambda sheet: sheet.SheetNumber)


def _detail_number_parameter(viewport):
    return viewport.get_Parameter(DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER)


def _show_title_value(doc, viewport):
    """Return the viewport type's Show Title integer, or None if absent."""
    viewport_type = doc.GetElement(viewport.GetTypeId())
    if viewport_type is None:
        return None
    parameter = viewport_type.get_Parameter(
        DB.BuiltInParameter.VIEWPORT_ATTR_SHOW_LABEL)
    if parameter is None:
        parameter = viewport_type.LookupParameter('Show Title')
    if parameter is None or not parameter.HasValue:
        return None
    return parameter.AsInteger()


class SheetWork(object):
    """Collected viewports, proposed order, and plan for one sheet."""

    def __init__(self, sheet):
        self.sheet = sheet
        self.viewports = {}
        self.ordered = []
        self.excluded = []
        self.exclusion_notes = []
        self.read_errors = []
        self.layout = None
        self.plan = None

    @property
    def label(self):
        return _sheet_label(self.sheet)

    @property
    def flagged(self):
        return bool(self.layout is not None and self.layout.is_ambiguous)


def _collect_sheet(doc, sheet):
    """Read one sheet's viewports and order the titled ones.

    Reads only; no model changes. Viewports that cannot be measured are
    recorded as read errors, which block the sheet from being written.
    """
    work = SheetWork(sheet)
    boxes = []
    for viewport_id in sheet.GetAllViewports():
        viewport = doc.GetElement(viewport_id)
        if viewport is None:
            continue
        key = _element_id_value(viewport.Id)
        view = doc.GetElement(viewport.ViewId)
        name = view.Name if view is not None else u'Viewport {}'.format(key)
        work.viewports[key] = viewport
        parameter = _detail_number_parameter(viewport)
        old = parameter.AsString() if parameter is not None else None

        show_title = _show_title_value(doc, viewport)
        if show_title != SHOW_TITLE_YES:
            work.excluded.append((key, old, name))
            work.exclusion_notes.append(
                u'{} (title not shown)'.format(name))
            continue
        if parameter is None or parameter.IsReadOnly:
            work.excluded.append((key, old, name))
            work.exclusion_notes.append(
                u'{} (Detail Number is read-only)'.format(name))
            continue

        try:
            box = _rect(viewport.GetBoxOutline())
        except Exception as error:
            work.read_errors.append(
                u'Could not read the position of {}: {}'.format(name, error))
            continue
        try:
            label = _rect(viewport.GetLabelOutline())
        except Exception:
            # A missing title outline only weakens row matching; the layout
            # module falls back to outline bottoms and reports it.
            label = None
        boxes.append(ViewportBox(key, box, label=label, name=name))
        work.ordered.append((key, old, name))

    work.layout = order_viewports(boxes)
    by_key = dict((entry[0], entry) for entry in work.ordered)
    work.ordered = [by_key[key] for key in work.layout.order]
    return work


def _plan_all(works, relocate):
    for work in works:
        work.plan = plan_sheet(work.ordered, work.excluded,
                               relocate_conflicts=relocate)
        if work.read_errors:
            work.plan.blocked_reason = work.read_errors[0]


def _print_preview(output, works):
    """Report the proposed order for every selected sheet."""
    output.print_md('# {} - Preview'.format(COMMAND_TITLE))
    output.print_md(
        'Order: start at the lower-right detail, read up each column, then '
        'move left. Columns joined by a wide detail are read row by row, '
        'right to left. **Review flagged sheets before writing.**')
    for work in works:
        flag = ' (REVIEW ORDER)' if work.flagged else ''
        output.print_md('## {}{} {}'.format(
            work.label, flag, output.linkify(work.sheet.Id)))
        if not work.ordered:
            output.print_md('No titled viewports to renumber.')
        for message in work.read_errors:
            output.print_md('- **Blocked:** {}'.format(message))
        if work.plan.blocked and not work.read_errors:
            output.print_md('- **Blocked:** {}'.format(
                work.plan.blocked_reason))
        for message in work.layout.warnings:
            output.print_md('- **Check:** {}'.format(message))
        if work.exclusion_notes:
            output.print_md('- Not renumbered: {}'.format(
                '; '.join(work.exclusion_notes)))
        rows = preview_rows(work.plan)
        if rows:
            output.print_table(
                table_data=rows,
                columns=['#', 'View', 'Current', 'New', 'Status'])


def _set_detail_number(viewport, value):
    parameter = _detail_number_parameter(viewport)
    if parameter is None or parameter.IsReadOnly:
        raise ValueError('Detail Number is not editable.')
    if not parameter.Set(value):
        raise ValueError('Revit rejected Detail Number "{}".'.format(value))


def _write_sheets(doc, works):
    """Apply each plan in one transaction, one sub-transaction per sheet.

    Returns:
        A tuple `(written, failures)` with the sheets written and
        `(sheet_label, message)` failures. A failing sheet is rolled back
        alone; the other sheets still commit.
    """
    written = []
    failures = []
    transaction = DB.Transaction(doc, TRANSACTION_NAME)
    transaction.Start()
    try:
        for work in works:
            sub = DB.SubTransaction(doc)
            sub.Start()
            try:
                # INVARIANT: All temporary numbers are written before any
                # final number, so Revit never sees a duplicate on the sheet.
                for key, value in work.plan.temp_steps + work.plan.final_steps:
                    _set_detail_number(work.viewports[key], value)
                sub.Commit()
                written.append(work)
            except Exception as error:
                sub.RollBack()
                failures.append((work.label, u'{}'.format(error)))
        status = transaction.Commit()
    except Exception:
        if transaction.HasStarted() and not transaction.HasEnded():
            transaction.RollBack()
        raise
    if status != DB.TransactionStatus.Committed:
        return [], [(u'All sheets', u'Revit did not commit the transaction '
                     u'({}); no numbers changed.'.format(status))]
    return written, failures


def _verify(works):
    """Return `(sheet_label, message)` for numbers that did not stick."""
    problems = []
    for work in works:
        for key, value in work.plan.final_steps:
            parameter = _detail_number_parameter(work.viewports[key])
            actual = parameter.AsString() if parameter is not None else None
            if actual != value:
                problems.append((work.label, u'Viewport {} is "{}", expected '
                                 u'"{}".'.format(key, actual, value)))
    return problems


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
#==================================================
# Main
def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        _stop('Open a Revit project to renumber details.')

    # Select sheets. The active sheet is pre-checked for the common case of
    # renumbering the sheet the user is looking at.
    sheets = _collect_sheets(doc)
    if not sheets:
        _stop('No sheets were found in the active model.')
    selected = _select_sheets(sheets, revit.active_view)

    # Collect and order every selected sheet before any model change.
    works = [_collect_sheet(doc, sheet) for sheet in selected]
    _plan_all(works, relocate=False)

    # Resolve number collisions with untitled viewports before previewing,
    # so the preview shows exactly what will be written.
    conflicted = [work for work in works
                  if work.plan.conflicts and not work.read_errors]
    if conflicted:
        choice = forms.alert(
            '{} sheet(s) have untitled viewports (for example key plans) '
            'that already use a number the details need.\n\nMove those '
            'viewports to the next free numbers, or skip those sheets?'
            .format(len(conflicted)),
            title=COMMAND_TITLE,
            options=[MOVE_OPTION, SKIP_OPTION])
        if not choice:
            script.exit()
        _plan_all(works, relocate=(choice == MOVE_OPTION))

    output = script.get_output()
    output.set_title(COMMAND_TITLE)
    _print_preview(output, works)

    writable = [work for work in works
                if not work.plan.blocked and work.plan.change_count]
    if not writable:
        forms.alert('No Detail Numbers need to change. See the output '
                    'window for details.', title=COMMAND_TITLE)
        return

    flagged = [work for work in writable if work.flagged]
    options = [WRITE_ALL_OPTION]
    if flagged and len(flagged) < len(writable):
        options.append(WRITE_CLEAR_OPTION)
    options.append(CANCEL_OPTION)
    message = ('Write new Detail Numbers on {} sheet(s)? Review the preview '
               'in the output window first.'.format(len(writable)))
    if flagged:
        message += ('\n\n{} sheet(s) are flagged REVIEW ORDER: {}'.format(
            len(flagged), ', '.join(work.sheet.SheetNumber
                                     for work in flagged)))
    choice = forms.alert(message, title=COMMAND_TITLE, options=options)
    if choice not in (WRITE_ALL_OPTION, WRITE_CLEAR_OPTION):
        output.print_md('**Cancelled. No changes were made.**')
        return
    if choice == WRITE_CLEAR_OPTION:
        writable = [work for work in writable if not work.flagged]

    written, failures = _write_sheets(doc, writable)
    # Read the numbers back so a silently ignored write is still reported.
    failures.extend(_verify(written))

    # Report the outcome after the transaction, including rolled-back sheets.
    output.print_md('# Result')
    output.print_md('Sheets renumbered: {}; viewports changed: {}.'.format(
        len(written), sum(work.plan.change_count for work in written)))
    skipped = [work for work in works if work not in writable]
    if skipped:
        output.print_md('Sheets not written: {}'.format(', '.join(
            work.sheet.SheetNumber for work in skipped)))
    if failures:
        output.print_md('## Problems (a failed sheet is rolled back alone)')
        output.print_table(table_data=[list(row) for row in failures],
                           columns=['Sheet', 'Problem'])
        forms.alert('{} problem(s) occurred. See the output window.'.format(
            len(failures)), title=COMMAND_TITLE, warn_icon=True)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        output = script.get_output()
        output.print_md('**{} failed:**'.format(COMMAND_TITLE))
        print(traceback.format_exc())
        forms.alert('Renumber Details failed. See the output window.',
                    title=COMMAND_TITLE, warn_icon=True)
