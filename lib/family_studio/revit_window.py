# -*- coding: utf-8 -*-
"""The modeless Family Studio window (FSP-007). Revit only.

Thin adapter: WPF events go to ``window_model.FamilyStudioModel``; every
Revit API call goes through ``dispatch.WorkQueue`` and one
``ExternalEvent``, so it runs on Revit's main thread in a valid API context.
Prompts use the shared KLCode dialogs (Action Choice, Selection, Text
Entry, Message). The command script must keep its engine alive
(``__persistentengine__ = True``).
"""
import io
import os
import tempfile
import time
import traceback

from System import Action, Uri
from System.Windows import TextWrapping, Thickness, Visibility, Window
from System.Windows.Controls import Border, ColumnDefinition, Grid, \
    RowDefinition, TextBlock
from System.Windows.Interop import WindowInteropHelper
from System.Windows.Media.Imaging import BitmapCacheOption, BitmapImage
from System.Windows.Threading import DispatcherPriority

from Autodesk.Revit import UI

from GUI.dialogs import (
    ActionChoice, SelectionItem, ask_text, choose_action, select_many,
    select_one, show_message)
from GUI.window_chrome import load_window, revit_window_handle

from family_studio import copying, loading, previews, refresh, search
from family_studio import window_model as wm
from family_studio.catalog import SessionCatalog
from family_studio.details_cache import FamilyDetailsCache
from family_studio.dispatch import WorkQueue
from family_studio.models import FAMILY, SOURCE_RFA
from family_studio.revit_copying import RevitCopyHost
from family_studio.revit_library import RevitLibraryHost
from family_studio.revit_loading import RevitLoadHost
from family_studio.revit_previews import RevitPreviewer
from family_studio.type_catalog import catalog_path_for, read_catalog
from family_studio.upgrade_cache import UpgradeCache
from family_studio.user_store import UserDataStore

XAML_PATH = os.path.join(os.path.dirname(__file__), 'FamilyStudioWindow.xaml')

FACET_FILTERS = (
    (search.FACET_CATEGORY, 'category_filter', 'category'),
    (search.FACET_SOURCE, 'source_filter', 'source'),
    (search.FACET_VERSION, 'version_filter', 'version'),
)


ERROR_LOG = os.path.join(tempfile.gettempdir(), 'KLCode_FamilyStudio_errors.log')
ACTIVITY_LOG = os.path.join(tempfile.gettempdir(),
                            'KLCode_FamilyStudio_activity.jsonl')


def _log_activity(kind, data):
    """Append one action outcome to the activity log (one JSON per line)."""
    import json
    try:
        record = {'when': time.strftime('%Y-%m-%dT%H:%M:%S'), 'kind': kind}
        record.update(data)
        with io.open(ACTIVITY_LOG, 'a', encoding='utf-8') as handle:
            # COMPAT: IronPython 2.7 json needs ensure_ascii=False.
            handle.write(u'' + json.dumps(record, ensure_ascii=False) + u'\n')
    except Exception:
        pass


def _log_error(where):
    """Append the current traceback to the error log; returns its last line."""
    details = traceback.format_exc()
    try:
        with io.open(ERROR_LOG, 'a', encoding='utf-8') as handle:
            handle.write(u'{} {}\n{}\n'.format(
                time.strftime('%Y-%m-%d %H:%M:%S'), where, details))
    except Exception:
        pass
    return details.strip().splitlines()[-1]


def _guarded(method):
    """Keep an error in a WPF event handler from reaching Revit."""
    def handler(self, *args):
        try:
            return method(self, *args)
        except Exception:
            last = _log_error(method.__name__)
            try:
                self._set_busy(None)
                self._set_status(u'Something went wrong ({}). Details are in '
                                 u'{}'.format(last, ERROR_LOG))
            except Exception:
                pass
    handler.__name__ = method.__name__
    handler.__doc__ = method.__doc__
    return handler


class _QueueHandler(UI.IExternalEventHandler):
    """Runs the next queued work item when Revit raises the event."""

    def __init__(self):
        self.queue = None

    def Execute(self, ui_application):
        if self.queue is not None:
            self.queue.run_next(ui_application)

    def GetName(self):
        return 'KLCode Family Studio'


class FamilyStudioWindow(Window):
    """Modeless Family Studio window. Create it from the command script."""

    def __init__(self, ui_application, title, version=None):
        self._ready = False
        self._updating = False
        self._stop_requested = False
        self._long_work = None
        self._preview_pending = False
        self._title = title
        self._version = version
        load_window(self, XAML_PATH, title, version)
        owner = revit_window_handle()
        if owner is not None:
            WindowInteropHelper(self).Owner = owner

        self.ui_application = ui_application
        self.settings = wm.WindowSettings().load()
        store = UserDataStore()
        store.load()
        self.model = wm.FamilyStudioModel(store)
        self.details_cache = FamilyDetailsCache().load()
        self.upgrade_cache = UpgradeCache()
        self.library_host = RevitLibraryHost(ui_application,
                                             confirm=self._confirm_older)
        self.pool = previews.DocumentPool(self.library_host.open_library,
                                          self.library_host.close_library)
        self.preview_store = previews.PreviewStore()
        self.previewer = RevitPreviewer(self.library_host, self.preview_store,
                                        self.pool)
        self.load_host = RevitLoadHost(
            ui_application, documents=self.pool,
            read_details=self.library_host.read_family_details)
        self.copy_host = RevitCopyHost(ui_application, self.pool)

        # ExternalEvent.Create must run in a Revit API context (the command).
        self._handler = _QueueHandler()
        self._event = UI.ExternalEvent.Create(self._handler)
        self.queue = WorkQueue(lambda: self._event.Raise())
        self._handler.queue = self.queue

        self.Closing += self._on_closing
        self.model.folder = self.settings.last_folder
        self._show_rows()
        self._ready = True

    # Opening ---------------------------------------------------------------

    def open(self):
        """Show the window and start reading the last folder, if any."""
        self.Show()
        if self.model.folder and os.path.isdir(self.model.folder):
            self._start_refresh()
        else:
            self._set_status('Choose a library folder to begin.')
            self.folder_clicked(None, None)

    # Status ----------------------------------------------------------------

    def _set_status(self, text, progress=None):
        self.status_text.Text = text
        if progress is None:
            self.progress_bar.Visibility = Visibility.Collapsed
        else:
            self.progress_bar.Visibility = Visibility.Visible
            self.progress_bar.Value = progress

    def _pump(self):
        """Let WPF repaint and handle Stop while Revit work runs."""
        try:
            self.Dispatcher.Invoke(DispatcherPriority.Background,
                                   Action(lambda: None))
        except Exception:
            pass

    def _set_busy(self, label):
        self._long_work = label
        self._update_actions()

    def _message(self, text, severity='information', details=''):
        show_message(self._title, text, severity=severity, details=details,
                     owner=self)

    # Refresh ---------------------------------------------------------------

    def folder_clicked(self, sender, args):
        from pyrevit import forms
        folder = forms.pick_folder(title='Choose the library folder')
        if not folder:
            return
        self.model.folder = folder
        self.settings.last_folder = folder
        self.settings.save()
        self.folder_text.Text = folder
        self._start_refresh()

    def refresh_clicked(self, sender, args):
        if not self.model.folder:
            self.folder_clicked(sender, args)
            return
        self._start_refresh()

    def stop_clicked(self, sender, args):
        self._stop_requested = True
        self._set_status('Stopping after the current file...')

    def _start_refresh(self):
        if self._long_work:
            return
        folder = self.model.folder
        self.folder_text.Text = folder
        self._stop_requested = False
        self._set_busy('Refresh')
        self.stop_button.Visibility = Visibility.Visible
        self._set_status(u'Waiting for Revit to read {}...'.format(folder), 0)
        self.queue.submit('Refresh', lambda app: self._run_refresh(folder),
                          self._refresh_done)

    def _run_refresh(self, folder):
        self.pool.close_all()
        catalog = SessionCatalog()
        report = refresh.refresh(
            folder, self.library_host, catalog, self.details_cache,
            upgrade_cache=self.upgrade_cache,
            should_cancel=lambda: self._stop_requested,
            progress=self._on_progress, documents=self.pool)
        self.details_cache.save()
        return catalog, report

    def _on_progress(self, stage, done, total, name):
        value = (100.0 * done / total) if total else 0
        self._set_status(wm.progress_text(stage, done, total, name), value)
        self._pump()

    def _refresh_done(self, result, error):
        self.stop_button.Visibility = Visibility.Collapsed
        self._set_busy(None)
        if error is not None:
            self._set_status(u'The library could not be read: {}'.format(
                error))
            return
        catalog, report = result
        items = catalog.items()
        _log_activity('refresh', {
            'folder': report.folder, 'items': len(items),
            'seconds': report.seconds, 'cancelled': report.cancelled,
            'libraries': [{'file': os.path.basename(o.path),
                           'opened_from': o.opened_from,
                           'skip_reason': o.skip_reason,
                           'items': o.item_count} for o in report.libraries]})
        self.model.set_items(items, report.duplicates, report.folder,
                             self.library_host.running_version)
        self._show_rows()
        self._set_status(wm.refresh_summary(report, len(items)))

    def _confirm_older(self, message):
        result = choose_action(
            self._title,
            [ActionChoice('open', 'Open and upgrade a local copy',
                          'The library file itself is not changed.')],
            prompt='Older library', content=message, buttons=('cancel',),
            default=('button', 'cancel'), severity='warning', owner=self)
        return result.action == 'accept' and result.value['key'] == 'open'

    # Results ---------------------------------------------------------------

    def _show_rows(self):
        self._updating = True
        try:
            self.folder_text.Text = self.model.folder_label
            self.folder_text.ToolTip = self.model.folder_label
            selected = self.model.selected_key
            self.results_grid.ItemsSource = None
            self.results_grid.ItemsSource = self.model.shown
            for row in self.model.shown:
                if row.key == selected:
                    self.results_grid.SelectedItem = row
                    self.results_grid.ScrollIntoView(row)
                    break
            for facet, name, attribute in FACET_FILTERS:
                combo = getattr(self, name)
                choices = self.model.choices(facet)
                combo.ItemsSource = choices
                current = getattr(self.model, attribute)
                combo.SelectedItem = next(
                    (c for c in choices if c.value == current), choices[0])
            self.favorites_only.IsChecked = self.model.favorites_only
            self.duplicates_only.IsChecked = self.model.duplicates_only
        finally:
            self._updating = False
        self._show_detail()
        self._update_actions()
        if not self._long_work:
            self._set_status(self.model.summary)

    def search_changed(self, sender, args):
        if not self._ready or self._updating:
            return
        self.model.text = self.search_box.Text
        self.model.search()
        self._show_rows()

    def mode_changed(self, sender, args):
        if not self._ready or self._updating:
            return
        mode = wm.MODE_VIEWS if self.mode_views.IsChecked else \
            wm.MODE_FAMILIES
        self.model.set_mode(mode)
        self._show_rows()

    def filter_changed(self, sender, args):
        if not self._ready or self._updating:
            return
        for facet, name, attribute in FACET_FILTERS:
            choice = getattr(self, name).SelectedItem
            setattr(self.model, attribute,
                    choice.value if choice is not None else None)
        self.model.favorites_only = bool(self.favorites_only.IsChecked)
        self.model.duplicates_only = bool(self.duplicates_only.IsChecked)
        self.model.search()
        self._show_rows()

    def clear_filters_clicked(self, sender, args):
        self._updating = True
        try:
            self.search_box.Text = ''
        finally:
            self._updating = False
        self.model.clear_filters()
        self._show_rows()

    def row_checked_changed(self, sender, args):
        if not self._ready or self._updating:
            return
        row = sender.DataContext
        if row is not None:
            self.model.set_checked(row.key, bool(sender.IsChecked))
        self._update_actions()
        if not self._long_work:
            self._set_status(self.model.summary)

    def check_all_clicked(self, sender, args):
        self.model.check_all_shown(True)
        self._show_rows()

    def uncheck_all_clicked(self, sender, args):
        self.model.check_all_shown(False)
        self._show_rows()

    def results_selection_changed(self, sender, args):
        if self._updating:
            return
        row = self.results_grid.SelectedItem
        self.model.select(row.key if row is not None else None)
        self._show_detail()
        self._update_actions()

    def results_double_click(self, sender, args):
        # Owner rule: double-click previews at most; it never loads,
        # inserts, or opens anything.
        row = self.results_grid.SelectedItem
        if row is not None and self.model.double_click(row.key) == 'preview':
            self._show_detail()

    # Detail and preview ----------------------------------------------------

    def _show_detail(self):
        item = self.model.selected
        self.detail_heading.Content = item.name if item else 'Selected Item'
        self.detail_text.Text = self.model.detail_lines()
        is_family = item is not None and item.kind == FAMILY
        self.type_panel.Visibility = Visibility.Visible if is_family \
            else Visibility.Collapsed
        if is_family:
            self.type_list.ItemsSource = list(item.type_names)
            if item.type_names:
                self.type_list.SelectedIndex = 0
        self.favorite_button.Content = 'Unfavorite' if (
            item is not None and self.model.store is not None
            and self.model.store.is_favorite(item.key)) else 'Favorite'
        self._request_preview()

    def _request_preview(self):
        item = self.model.selected
        if item is None:
            self._show_preview(None)
            return
        remembered = self.preview_store.get(item.key)
        if remembered is not None:
            self._show_preview(remembered)
            return
        self._show_preview_text('Making the preview...')
        if self._preview_pending or self.queue.closed:
            return
        self._preview_pending = True
        self.queue.submit('Preview', lambda app: (item.key,
                                                  self.previewer.preview(item)),
                          self._preview_done)

    def _preview_done(self, result, error):
        self._preview_pending = False
        selected = self.model.selected
        if error is not None:
            self._show_preview_text(u'The preview could not be made: {}'
                                    .format(error))
            return
        key, preview = result
        if selected is not None and selected.key == key:
            self._show_preview(preview)
        elif selected is not None:
            self._request_preview()

    def _show_preview_text(self, text):
        self.preview_image.Source = None
        self.preview_table.Visibility = Visibility.Collapsed
        self.preview_text.Visibility = Visibility.Visible
        self.preview_text.Text = text

    def _show_preview(self, preview):
        if preview is None:
            self._show_preview_text('Select an item to preview it.')
            return
        if preview.kind == previews.IMAGE and preview.image_path:
            bitmap = BitmapImage()
            bitmap.BeginInit()
            bitmap.CacheOption = BitmapCacheOption.OnLoad  # no file lock
            bitmap.UriSource = Uri(preview.image_path)
            bitmap.EndInit()
            self.preview_table.Visibility = Visibility.Collapsed
            self.preview_text.Visibility = Visibility.Collapsed
            self.preview_image.Source = bitmap
        elif preview.kind == previews.TABLE and preview.table is not None:
            self.preview_image.Source = None
            self.preview_text.Visibility = Visibility.Collapsed
            self.preview_table.Content = self._table_grid(preview.table)
            self.preview_table.Visibility = Visibility.Visible
        else:
            self._show_preview_text(u'{}\n{}'.format(preview.text,
                                                     preview.reason))

    def _table_grid(self, table):
        grid = Grid()
        grid.Margin = Thickness(4)
        brush = self.FindResource('KlaBorderStrongBrush')
        columns = max(table.column_count, 1)
        for _ in range(columns):
            grid.ColumnDefinitions.Add(ColumnDefinition())
        offset = 0
        for section in (previews.HEADER, previews.BODY):
            rows = table.header_rows if section == previews.HEADER \
                else table.body_rows
            for _ in rows:
                grid.RowDefinitions.Add(RowDefinition())
            for row, column, cell in table.positioned(section):
                text = TextBlock()
                text.Text = cell.text
                text.FontSize = 11
                text.Margin = Thickness(4, 1, 4, 1)
                text.TextWrapping = TextWrapping.Wrap
                border = Border()
                border.BorderBrush = brush
                border.BorderThickness = Thickness(0.5)
                border.Child = text
                Grid.SetRow(border, offset + row)
                Grid.SetColumn(border, column)
                Grid.SetRowSpan(border, cell.row_span)
                Grid.SetColumnSpan(border, cell.column_span)
                grid.Children.Add(border)
            offset += len(rows)
        return grid

    # Actions ---------------------------------------------------------------

    def _update_actions(self):
        actions = self.model.actions()
        busy = bool(self._long_work)
        families = self.model.mode == wm.MODE_FAMILIES
        self.load_button.Visibility = Visibility.Visible if families \
            else Visibility.Collapsed
        self.place_button.Visibility = Visibility.Visible if families \
            else Visibility.Collapsed
        self.insert_button.Visibility = Visibility.Collapsed if families \
            else Visibility.Visible
        self.load_button.Content = actions['load_caption']
        self.insert_button.Content = actions['insert_caption']
        self.load_button.IsEnabled = actions['load'] and not busy
        self.place_button.IsEnabled = actions['place'] and not busy
        self.insert_button.IsEnabled = actions['insert'] and not busy
        self.refresh_button.IsEnabled = not busy
        self.folder_button.IsEnabled = not busy
        type_actions = not busy and self.model.selected is not None
        self.duplicate_type_button.IsEnabled = type_actions
        self.rename_type_button.IsEnabled = type_actions

    def favorite_clicked(self, sender, args):
        if self.model.toggle_favorite() is not None:
            self._show_rows()

    def load_clicked(self, sender, args):
        targets = self.model.targets()
        if targets:
            self._submit_long('Load', lambda app: self._load_all(targets),
                              self._load_done)

    def place_clicked(self, sender, args):
        item = self.model.selected
        if item is None or item.kind != FAMILY:
            return
        wanted = self.type_list.SelectedItem
        self._submit_long('Place', lambda app: self._load_and_place(
            item, wanted), self._load_done)

    def insert_clicked(self, sender, args):
        targets = self.model.targets()
        if targets:
            self._submit_long('Insert', lambda app: self._insert(targets),
                              self._insert_done)

    def _submit_long(self, label, run, done):
        if self._long_work:
            return
        self._set_busy(label)
        self._set_status(u'{}...'.format(label))
        self.queue.submit(label, run, done)

    # Loading (runs on Revit's thread) ----------------------------------------

    def _picked_types(self, item):
        """Catalog types to load, None for the whole family, [] to skip."""
        if item.source_kind != SOURCE_RFA:
            return None
        catalog_path = catalog_path_for(item.source_path)
        if not catalog_path:
            return None
        catalog = read_catalog(catalog_path)
        present = set(name.strip().lower()
                      for name in self._project_type_names(item))
        rows = []
        for entry in catalog.types:
            loaded = entry.name.strip().lower() in present
            rows.append(SelectionItem(
                entry.name, entry.name, entry.name,
                description='Already in this project' if loaded else '',
                enabled=not loaded))
        already = len([row for row in rows if not row.CanSelect])
        prompt = u'Types to load from {}'.format(item.name)
        if already:
            prompt += u' ({} of {} already in this project)'.format(
                already, len(rows))
        result = select_many(self._title, rows, owner=self, prompt=prompt)
        if result.action != 'accept':
            return []
        return list(result.value or [])

    def _project_type_names(self, item):
        """Type names the item's family already has in the project."""
        host = self.load_host
        try:
            name = loading.project_family_name(item)
            category = item.category or host.family_category(item)
            family_id = loading.find_loaded_family(
                name + '.rfa', category, host.project_families())
            if family_id is None:
                return []
            return [label for _, label in host.family_types(family_id)]
        except Exception:
            _log_error('project type names')
            return []

    def _ask_replace(self, family_label, in_use):
        result = choose_action(
            self._title,
            [ActionChoice(loading.KEEP_VALUES,
                          'Overwrite the existing version'),
             ActionChoice(loading.OVERWRITE_VALUES,
                          'Overwrite the existing version and its parameter '
                          'values')],
            prompt='Family Already Exists',
            content=(u'You are trying to load the family {}, which already '
                     u'exists in this project. What do you want to do?'
                     .format(family_label)),
            buttons=('cancel',), default=('button', 'cancel'),
            severity='warning', owner=self)
        if result.action == 'accept':
            return result.value['key']
        return loading.CANCEL

    def _ask_other_family(self, found):
        lines = [u'{}  (in {})'.format(name, ', '.join(families))
                 for name, families in sorted(found.items())]
        result = choose_action(
            self._title,
            [ActionChoice(loading.USE_EXISTING, 'Use the existing types',
                          'Nothing is loaded for these; the existing types '
                          'are used.'),
             ActionChoice(loading.LOAD_ANYWAY,
                          'Load anyway as a separate family')],
            prompt='Type Already Exists',
            content=(u'{} of the picked types already exist in another family '
                     u'of this category:\n{}'.format(len(lines),
                                                     '\n'.join(lines))),
            buttons=('cancel',), default=('command', loading.USE_EXISTING),
            severity='warning', owner=self)
        if result.action == 'accept':
            return result.value['key']
        return loading.CANCEL

    def _load_one(self, item):
        picked = self._picked_types(item)
        if picked == []:
            return None
        return loading.load_family(item, self.load_host, self._ask_replace,
                                   self._ask_other_family, picked)

    def _load_all(self, items):
        outcomes = []
        for item in items:
            outcome = self._load_one(item)
            if outcome is not None:
                outcomes.append(outcome)
                if outcome.status == loading.LOADED and \
                        self.model.store is not None:
                    self.model.store.record_recent(item.key, 'load')
        return outcomes, None

    def _load_and_place(self, item, wanted_type):
        outcome = self._load_one(item)
        if outcome is None or not outcome.can_place:
            return [outcome] if outcome else [], None
        types = outcome.placement_types
        chosen = next((t for t in types if wanted_type and
                       t.type_name.lower() == wanted_type.lower()), None)
        if chosen is None and len(types) == 1:
            chosen = types[0]
        if chosen is None:
            rows = [SelectionItem(index, t.label, t)
                    for index, t in enumerate(types)]
            result = select_one(self._title, rows, owner=self,
                                prompt='Type to place')
            if result.action != 'accept' or result.value is None:
                return [outcome], 'Placement cancelled.'
            chosen = result.value
        family_name, placement, view_type = self.load_host.placement_info(
            chosen.type_id)
        problem = loading.placement_problem(family_name, placement, view_type)
        if problem:
            return [outcome], problem
        self.Hide()
        try:
            placed = self.load_host.place(chosen.type_id)
        except Exception as error:
            return [outcome], u'Placement stopped: {}'.format(error)
        finally:
            self.Show()
        return [outcome], u'Placed {} of {}.'.format(placed, chosen.label)

    def _load_done(self, result, error):
        self._set_busy(None)
        if error is not None:
            self._set_status(u'Load failed: {}'.format(error))
            self._message(u'The family could not be loaded.', 'error',
                          details=u'{}'.format(error))
            return
        outcomes, note = result
        _log_activity('load', {'outcomes': [o.to_dict() for o in outcomes],
                               'note': note,
                               'failures': list(self.load_host.failures)})
        if self.model.store is not None:
            self.model.store.save()
        messages = [o.message for o in outcomes]
        if note:
            messages.append(note)
        text = u' '.join(messages) or 'Nothing was loaded.'
        self._set_status(text)
        failed = [o for o in outcomes if o.status == loading.FAILED]
        if failed or (note and 'cannot be placed' in note):
            self._message(text, 'warning')

    # Insert (runs on Revit's thread) -----------------------------------------

    def _insert(self, items):
        report = copying.copy_items(items, self.copy_host)
        if not report.rolled_back:
            self.copy_host.close_new_tabs(report.created_ids)
        return report

    def _insert_done(self, report, error):
        self._set_busy(None)
        if error is not None:
            self._set_status(u'Insert failed: {}'.format(error))
            self._message('Nothing was inserted.', 'error',
                          details=u'{}'.format(error))
            return
        _log_activity('insert', {'report': report.to_dict(),
                                 'warnings': list(self.copy_host.warnings)})
        self._set_status(u'{} ({} s)'.format(report.message, report.seconds))
        problems = [u'{}: {}'.format(r.item.name, r.error or '; '.join(
            r.notes)) for r in report.results if not r.ok or r.notes]
        if report.rolled_back or problems:
            self._message(report.message,
                          'error' if report.rolled_back else 'warning',
                          details='\n'.join(problems))

    # Types -------------------------------------------------------------------

    def duplicate_type_clicked(self, sender, args):
        self._type_action(duplicate=True)

    def rename_type_clicked(self, sender, args):
        self._type_action(duplicate=False)

    def _type_action(self, duplicate):
        item = self.model.selected
        type_name = self.type_list.SelectedItem
        if item is None or item.kind != FAMILY or not type_name:
            return
        self._submit_long('Duplicate type' if duplicate else 'Rename type',
                          lambda app: self._run_type_action(
                              item, type_name, duplicate),
                          self._type_done)

    def _run_type_action(self, item, type_name, duplicate):
        host = self.load_host
        name = loading.project_family_name(item)
        category = item.category or host.family_category(item)
        family_id = loading.find_loaded_family(
            name + '.rfa', category, host.project_families())
        if family_id is None:
            return u'Load {} first; types are changed in the project.'.format(
                name)
        types = dict((type_label.lower(), (type_id, type_label))
                     for type_id, type_label in host.family_types(family_id))
        match = types.get(type_name.lower())
        if match is None:
            return u'{} is not loaded yet. Load it first.'.format(type_name)
        type_id, current = match
        existing = [label for _, label in types.values()]
        if duplicate:
            default = loading.suggested_duplicate_name(current, existing)
            prompt = u'Name for the copy of {}'.format(current)
        else:
            default = current
            prompt = u'New name for {}'.format(current)
        result = ask_text(
            self._title, prompt, default=default, required=True,
            validator=lambda value: loading.type_name_problem(
                value, existing, None if duplicate else current) or None,
            owner=self)
        if result.action != 'accept':
            return 'Cancelled.'
        new_name = result.value.strip()
        if duplicate:
            host.duplicate_type(type_id, new_name)
            return u'Duplicated {} as {}.'.format(current, new_name)
        host.rename_type(type_id, new_name)
        return u'Renamed {} to {}.'.format(current, new_name)

    def _type_done(self, message, error):
        self._set_busy(None)
        if error is not None:
            self._set_status(u'The type was not changed: {}'.format(error))
            self._message('The type was not changed.', 'error',
                          details=u'{}'.format(error))
            return
        _log_activity('type', {'message': message})
        self._set_status(message)

    # Closing -----------------------------------------------------------------

    def _on_closing(self, sender, args):
        self._stop_requested = True
        self.queue.finish('Close', lambda app: self._cleanup())
        if self.model.store is not None:
            try:
                self.model.store.save()
            except Exception:
                pass

    def _cleanup(self):
        """Close the open libraries and remove preview images."""
        closed = self.pool.close_all()
        self.preview_store.clear()
        self.details_cache.save()
        return closed


for _name in ('folder_clicked', 'refresh_clicked', 'stop_clicked',
              'search_changed', 'mode_changed', 'filter_changed',
              'clear_filters_clicked', 'row_checked_changed',
              'check_all_clicked', 'uncheck_all_clicked',
              'results_selection_changed', 'results_double_click',
              'favorite_clicked', 'load_clicked', 'place_clicked',
              'insert_clicked', 'duplicate_type_clicked',
              'rename_type_clicked', '_on_closing', '_refresh_done',
              '_preview_done', '_load_done', '_insert_done', '_type_done'):
    setattr(FamilyStudioWindow, _name,
            _guarded(getattr(FamilyStudioWindow, _name)))
