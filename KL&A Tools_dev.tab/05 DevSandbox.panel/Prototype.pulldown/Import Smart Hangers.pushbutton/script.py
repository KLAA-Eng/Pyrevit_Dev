# -*- coding: utf-8 -*-
from __future__ import print_function

__title__ = "Import Smart\nHangers"
__version__ = "v0.0"

import os
import traceback

from pyrevit import DB, forms, revit, script

from smart_hanger_import import (
    DEFAULT_SHEET,
    FAMILY_PREFIX,
    TEMPLATE_TYPE,
    ScheduleError,
    integer_value,
    natural_key,
    number_value,
    plan_summary,
    plan_sync,
    read_schedule,
)


COMMAND_TITLE = 'Import Smart Hangers'
WORKBOOK_FILTER = 'Excel workbooks (*.xlsx;*.xlsm;*.xls)|*.xlsx;*.xlsm;*.xls'
APPLY = 'Apply'
APPLY_KEEP = 'Apply without deleting'
CANCEL = 'Cancel'


def _stop(message):
    forms.alert(message, title=COMMAND_TITLE, warn_icon=True, exitscript=True)


def _name(element):
    # pyRevit 6.5's IronPython exposes Element.Name as a getset_descriptor
    # (no GetValue); FamilySymbol.Name can be shadowed, so fall back to the
    # base-class getter.
    try:
        return element.Name
    except Exception:
        return DB.Element.Name.__get__(element)


# ---------------------------------------------------------------- Revit reads

def _hanger_family(doc):
    families = sorted(
        (f for f in DB.FilteredElementCollector(doc).OfClass(DB.Family)
         if _name(f).lower().startswith(FAMILY_PREFIX.lower())),
        key=_name)
    if not families:
        _stop('No "{}" family is loaded. Load the smart hanger family (with a '
              '"{}" type) and run again.'.format(FAMILY_PREFIX, TEMPLATE_TYPE))
    if len(families) == 1:
        return families[0]
    by_name = dict((_name(f), f) for f in families)
    picked = forms.SelectFromList.show(sorted(by_name), title='Smart hanger family',
                                       button_name='Use family', multiselect=False)
    if not picked:
        script.exit()
    return by_name[picked]


def _family_types(doc, family):
    """Type name -> (FamilySymbol, placed instance count)."""
    types = {}
    for type_id in family.GetFamilySymbolIds():
        symbol = doc.GetElement(type_id)
        placed = (DB.FilteredElementCollector(doc)
                  .WherePasses(DB.FamilyInstanceFilter(doc, type_id))
                  .GetElementCount())
        types[_name(symbol)] = (symbol, placed)
    return types


def _template_type(family, types):
    for name in types:
        if name.lower() == TEMPLATE_TYPE.lower():
            return name
    picked = forms.SelectFromList.show(
        sorted(types, key=natural_key), multiselect=False, button_name='Use as template',
        title='No "{}" type in {}: pick the template type'.format(TEMPLATE_TYPE, _name(family)))
    if not picked:
        script.exit()
    return picked


# ------------------------------------------------------------------- Workbook

def _choose_workbook(doc, config):
    """Ask for the workbook every run, starting in the last workbook's folder."""
    last = config.get_option('last_workbook', '')
    folder = os.path.dirname(last) if last else ''
    if not os.path.isdir(folder):
        folder = os.path.dirname(doc.PathName or '')
    path = forms.pick_file(files_filter=WORKBOOK_FILTER, init_dir=folder or '',
                           restore_dir=False,
                           title='Pick the hanger schedule Excel workbook')
    if not path:
        script.exit()
    return path


class _Quiet(object):
    """Discards xlrd's log; its default (stdout) opens pyRevit's output window."""

    def write(self, text):
        pass


def _read_grid(path, config):
    """The chosen sheet's cells as rows of values from A1 (no Excel needed)."""
    import xlrd                                   # bundled with pyRevit
    try:
        book = xlrd.open_workbook(path, logfile=_Quiet())
    except Exception as error:
        _stop('Could not read "{}":\n{}'.format(os.path.basename(path), error))
    try:
        names = book.sheet_names()
        wanted = config.get_option('last_sheet', DEFAULT_SHEET)
        sheet_name = next((n for n in names if n.lower() == wanted.lower()), None)
        if sheet_name is None:
            sheet_name = next((n for n in names if n.lower() == DEFAULT_SHEET.lower()), None)
        if sheet_name is None:
            sheet_name = forms.SelectFromList.show(
                names, multiselect=False, button_name='Use sheet',
                title='No "{}" sheet: pick the hanger sheet'.format(DEFAULT_SHEET))
            if not sheet_name:
                script.exit()
        sheet = book.sheet_by_name(sheet_name)
        grid = [sheet.row_values(r) for r in range(sheet.nrows)]
    finally:
        book.release_resources()
    return sheet_name, grid


# --------------------------------------------------------------- Revit writes

def _shown(param):
    if param.StorageType == DB.StorageType.String:
        return param.AsString() or ''
    return param.AsValueString() or ''


def _set(param, text):
    """Set param from sheet text; True when set, None when left as is."""
    storage = param.StorageType
    if storage == DB.StorageType.String:
        return param.Set(text)
    if storage == DB.StorageType.Double:
        if not text:
            return None                           # blank number: leave as is
        try:
            if param.SetValueString(text):        # project display units
                return True
        except Exception:
            pass
        number = number_value(text)
        return number is not None and param.Set(number)
    if storage == DB.StorageType.Integer:
        number = integer_value(text)
        return number is not None and param.Set(number)
    return False


def _apply_row(symbol, row, issues):
    """Write a row's values to the type; returns [(parameter, before, after)]."""
    changes = []
    for name, text in row['values']:
        param = symbol.LookupParameter(name)
        if param is None:
            issues['missing'].add(name)
            continue
        if param.IsReadOnly:
            issues['read_only'].add(name)
            continue
        before = _shown(param)
        try:
            done = _set(param, text)
        except Exception:
            done = False
        if done is False:
            issues['failed'].append(u'{}: could not set {} to "{}".'.format(
                row['mark'], name, text))
        elif before != _shown(param):
            changes.append((name, before, _shown(param)))
    return changes


def _apply(doc, plan, types, template, delete):
    result = {'created': [], 'updated': [], 'unchanged': [], 'deleted': [],
              'issues': {'missing': set(), 'read_only': set(), 'failed': []}}
    issues = result['issues']
    template_symbol = types[template][0]
    with revit.Transaction(COMMAND_TITLE, doc=doc):
        for row in plan['create']:
            try:
                symbol = template_symbol.Duplicate(row['mark'])
            except Exception as error:
                issues['failed'].append(u'{}: could not create the type ({}).'.format(
                    row['mark'], error))
                continue
            _apply_row(symbol, row, issues)
            result['created'].append(row)
        for name, row in plan['update']:
            changes = _apply_row(types[name][0], row, issues)
            (result['updated'] if changes else result['unchanged']).append((name, changes))
        if delete:
            for name in plan['delete']:
                try:
                    doc.Delete(types[name][0].Id)
                    result['deleted'].append(name)
                except Exception as error:
                    issues['failed'].append(u'{}: could not delete the type ({}).'.format(
                        name, error))
    return result


# --------------------------------------------------------------------- Report

def _report(output, family, workbook, sheet, warnings, plan, result):
    output.print_md('## {}'.format(COMMAND_TITLE))
    output.print_md('**Family:** {}  \n**Workbook:** {}  \n**Sheet:** {}'.format(
        _name(family), workbook, sheet))
    if result['created']:
        headers = [h for h, _ in result['created'][0]['values']]
        output.print_table([[text for _, text in row['values']] for row in result['created']],
                           columns=headers, title='New types ({})'.format(len(result['created'])))
    if result['updated']:
        rows = [[name, '<br>'.join(u'{}: {} → {}'.format(p, b or '(blank)', a or '(blank)')
                                   for p, b, a in changes)]
                for name, changes in result['updated']]
        output.print_table(rows, columns=['Type', 'Changes'],
                           title='Updated types ({})'.format(len(rows)))
    if result['unchanged']:
        output.print_md('**Already up to date ({}):** {}'.format(
            len(result['unchanged']), ', '.join(n for n, _ in result['unchanged'])))
    if result['deleted']:
        output.print_md('**Deleted unused types ({}):** {}'.format(
            len(result['deleted']), ', '.join(result['deleted'])))
    elif plan['delete']:
        output.print_md('**Unused types left in place ({}):** {}'.format(
            len(plan['delete']), ', '.join(plan['delete'])))
    if plan['keep']:
        output.print_md('**Placed but not in the sheet, left unchanged ({}):** {}'.format(
            len(plan['keep']), ', '.join('{} ({} placed)'.format(n, c) for n, c in plan['keep'])))

    issues = result['issues']
    notes = list(warnings)
    if issues['missing']:
        notes.append('Columns with no matching type parameter (not written): {}'.format(
            ', '.join(sorted(issues['missing']))))
    if issues['read_only']:
        notes.append('Read-only parameters (not written): {}'.format(
            ', '.join(sorted(issues['read_only']))))
    notes.extend(issues['failed'])
    if notes:
        output.print_md('### Notes')
        for note in notes:
            output.print_md(u'- {}'.format(note))


# ----------------------------------------------------------------------- Main

def main():
    doc = revit.doc
    if doc.IsFamilyDocument:
        _stop('Run this in a project, not a family document.')
    config = script.get_config()

    workbook = _choose_workbook(doc, config)
    sheet, grid = _read_grid(workbook, config)
    try:
        schedule = read_schedule(grid)
    except ScheduleError as error:
        _stop('Sheet "{}" of {}: {}'.format(sheet, os.path.basename(workbook), error))
    if not schedule['rows']:
        _stop('Sheet "{}" of {} has no hanger rows.'.format(sheet, os.path.basename(workbook)))
    config.set_option('last_workbook', workbook)
    config.set_option('last_sheet', sheet)
    script.save_config()

    family = _hanger_family(doc)
    types = _family_types(doc, family)
    template = _template_type(family, types)
    plan = plan_sync(schedule['rows'], dict((n, t[1]) for n, t in types.items()), template)
    warnings = schedule['warnings'] + plan['warnings']

    details = []
    if plan['create']:
        details.append('New: ' + ', '.join(r['mark'] for r in plan['create']))
    if plan['update']:
        details.append('Update: ' + ', '.join(n for n, _ in plan['update']))
    if plan['delete']:
        details.append('Delete (not placed, not in sheet): ' + ', '.join(plan['delete']))
    if plan['keep']:
        details.append('Keep (placed, not in sheet): ' + ', '.join(n for n, _ in plan['keep']))
    details.extend(warnings)
    options = [APPLY, APPLY_KEEP, CANCEL] if plan['delete'] else [APPLY, CANCEL]
    choice = forms.alert(
        '{} hanger rows from "{}" will update {}.'.format(
            len(schedule['rows']), sheet, _name(family)),
        title=COMMAND_TITLE, sub_msg=plan_summary(plan), expanded='\n'.join(details),
        options=options, warn_icon=False)
    if choice not in (APPLY, APPLY_KEEP):
        script.exit()

    result = _apply(doc, plan, types, template, delete=(choice == APPLY))
    _report(script.get_output(), family, workbook, sheet, warnings, plan, result)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        # Shown in a dialog: pyRevit's output window can render tracebacks blank.
        forms.alert('Import Smart Hangers stopped with an error.', title=COMMAND_TITLE,
                    sub_msg='The model changes only after Apply, in one step that is '
                            'rolled back if it fails. Expand the details for the error.',
                    expanded=traceback.format_exc(), warn_icon=True)
