"""Launcher metadata for the DevSandbox UI Gallery.

The gallery uses these stable identifiers to open known dialog families with
sample data.  Keeping the list host-independent allows it to be tested outside
of Revit and prevents filesystem XAML discovery from becoming executable.
"""
from __future__ import unicode_literals

from .template_data import TEMPLATE_FILES
from .dialog_data import DIALOG_FILES, DIALOG_FAMILIES


_LAUNCHERS = (
    {
        'id': 'kla-compiled-alert',
        'category': 'Compiled add-in',
        'title': 'KL&A compiled alert',
        'relative_path': 'src/KLCode.Wpf/Views/KlaAlertWindow.xaml',
        'called_by': ('KLCode.FamilyStudio.Revit.Commands.FamilyStudioCommand; '
                      'KLA.ModelStartupImporter.Revit.StartupImportCommand'),
        'description': 'Shared compiled-WPF alert used by the Family Studio and Startup Importer add-ins.',
        'uses_seed_data': False,
        'sample_data_label': 'Compiled Revit host required',
        'can_launch': False,
    },
    {
        'id': 'kla-duplicate-sheets',
        'category': 'KL&A custom',
        'title': 'Duplicate sheets',
        'relative_path': 'lib/GUI/DuplicateSheets.xaml',
        'called_by': 'KL&A Tools.tab/03 Core Tools.panel/duplicate_sheets.pushbutton/script.py',
        'description': 'Sheet duplication form with fictional selections.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'kla-family-studio',
        'category': 'Compiled add-in',
        'title': 'Family Studio',
        'relative_path': ('src/KLCode.FamilyStudio/Revit/KLCode.FamilyStudio.Revit/'
                          'Views/FamilyStudioWindow.xaml'),
        'called_by': 'KLCode.FamilyStudio.Revit.Commands.FamilyStudioCommand',
        'description': 'Compiled Revit family-browser workspace with search, results, and batch loading.',
        'uses_seed_data': False,
        'sample_data_label': 'Compiled Revit host required',
        'can_launch': False,
    },
    {
        'id': 'kla-find-replace-sheets',
        'category': 'KL&A custom',
        'title': 'Find and replace sheets',
        'relative_path': 'lib/GUI/dialogs/RenameDialog.xaml',
        'called_by': 'KL&A Tools.tab/03 Core Tools.panel/Rename.pulldown/FindReplace_Sheets.pushbutton/script.py',
        'description': 'Sheet rename form with fictional names and numbers.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'kla-find-replace-views',
        'category': 'KL&A custom',
        'title': 'Find and replace views',
        'relative_path': 'lib/GUI/dialogs/RenameDialog.xaml',
        'called_by': 'KL&A Tools.tab/03 Core Tools.panel/Rename.pulldown/FindReplace - Views.pushbutton/script.py',
        'description': 'View rename form with fictional drawing names.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'kla-keynotes-edit-record',
        'category': 'KL&A custom',
        'title': 'Manage Keynotes record editor',
        'relative_path': 'KL&A Tools.tab/03 Core Tools.panel/Manage Keynotes.pushbutton/EditRecord.xaml',
        'called_by': 'Manage Keynotes.pushbutton/script.py EditRecordWindow',
        'description': 'Edits a category or keynote in the active keynote table.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'kla-keynotes-manager',
        'category': 'KL&A custom',
        'title': 'Manage Keynotes',
        'relative_path': 'KL&A Tools.tab/03 Core Tools.panel/Manage Keynotes.pushbutton/KeynoteManagerWindow.xaml',
        'called_by': 'Manage Keynotes.pushbutton/script.py KeynoteManagerWindow',
        'description': 'Browses and edits the linked keynote table for the active project.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'kla-keynotes-paste-preview',
        'category': 'KL&A custom',
        'title': 'Manage Keynotes paste preview',
        'relative_path': 'KL&A Tools.tab/03 Core Tools.panel/Manage Keynotes.pushbutton/PastePreview.xaml',
        'called_by': 'Manage Keynotes.pushbutton/script.py PastePreviewWindow',
        'description': 'Reviews pending pasted records in the active keynote table.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'kla-startup-importer-blocking-issues',
        'category': 'Compiled add-in',
        'title': 'Startup Importer blocking issues',
        'relative_path': ('src/KLA.ModelStartupImporter/KLA.ModelStartupImporter.UI/'
                          'Views/BlockingIssuesWindow.xaml'),
        'called_by': 'KLA.ModelStartupImporter.Revit.StartupImportCommand',
        'description': 'Compiled review dialog for import-blocking issues.',
        'uses_seed_data': False,
        'sample_data_label': 'Compiled Revit host required',
        'can_launch': False,
    },
    {
        'id': 'kla-startup-importer-review',
        'category': 'Compiled add-in',
        'title': 'Startup Importer review',
        'relative_path': ('src/KLA.ModelStartupImporter/KLA.ModelStartupImporter.UI/'
                          'Views/StartupImportReviewWindow.xaml'),
        'called_by': 'KLA.ModelStartupImporter.Revit.StartupImportCommand',
        'description': 'Compiled import-review dialog shown before model changes are committed.',
        'uses_seed_data': False,
        'sample_data_label': 'Compiled Revit host required',
        'can_launch': False,
    },
    {
        'id': 'kla-startup-importer-source-picker',
        'category': 'Compiled add-in',
        'title': 'Startup Importer source picker',
        'relative_path': ('src/KLA.ModelStartupImporter/KLA.ModelStartupImporter.UI/'
                          'Views/StartupSourcePickerWindow.xaml'),
        'called_by': 'KLA.ModelStartupImporter.Revit.StartupImportCommand',
        'description': 'Compiled source-selection dialog for the Startup Importer workflow.',
        'uses_seed_data': False,
        'sample_data_label': 'Compiled Revit host required',
        'can_launch': False,
    },
    {
        'id': 'kla-steel-psf',
        'category': 'KL&A custom',
        'title': 'Steel PSF story selection',
        'relative_path': 'KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Steel PSF.pushbutton/SteelPsfDialog.xaml',
        'called_by': 'KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Steel PSF.pushbutton/script.py',
        'description': 'DevSandbox branded story selector with sample levels.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'kla-view-range',
        'category': 'KL&A custom',
        'title': 'View range editor',
        'relative_path': 'KL&A Tools.tab/03 Core Tools.panel/ViewRange.pushbutton/MainWindow.xaml',
        'called_by': 'KL&A Tools.tab/03 Core Tools.panel/ViewRange.pushbutton/script.py',
        'description': 'View range form with fictional levels and elevations.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-alert',
        'category': 'pyRevit standard',
        'title': 'Alert',
        'relative_path': '',
        'called_by': 'pyrevit.forms.alert()',
        'description': 'Standard pyRevit notification dialog.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-ask-for-color',
        'category': 'pyRevit standard',
        'title': 'Color picker',
        'relative_path': '',
        'called_by': 'pyrevit.forms.ask_for_color()',
        'description': 'Standard pyRevit color picker used by palette workflows.',
        'uses_seed_data': False,
        'sample_data_label': 'Host picker',
        'can_launch': True,
    },
    {
        'id': 'pyrevit-ask-for-string',
        'category': 'pyRevit standard',
        'title': 'Text input',
        'relative_path': '',
        'called_by': 'pyrevit.forms.ask_for_string()',
        'description': 'Standard pyRevit single-value text prompt.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-command-switch',
        'category': 'pyRevit standard',
        'title': 'Command switch',
        'relative_path': '',
        'called_by': 'pyrevit.forms.CommandSwitchWindow.show()',
        'description': 'Standard pyRevit action picker with sample commands.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-pick-file',
        'category': 'pyRevit standard',
        'title': 'File picker',
        'relative_path': '',
        'called_by': 'pyrevit.forms.pick_file()',
        'description': 'Standard pyRevit file picker used by workbook and RVT import prompts.',
        'uses_seed_data': False,
        'sample_data_label': 'Host picker',
        'can_launch': True,
    },
    {
        'id': 'pyrevit-pick-folder',
        'category': 'pyRevit standard',
        'title': 'Folder picker',
        'relative_path': '',
        'called_by': 'pyrevit.forms.pick_folder()',
        'description': 'Standard pyRevit folder picker used by export and folder creation prompts.',
        'uses_seed_data': False,
        'sample_data_label': 'Host picker',
        'can_launch': True,
    },
    {
        'id': 'pyrevit-progress-bar',
        'category': 'pyRevit standard',
        'title': 'Progress bar',
        'relative_path': '',
        'called_by': 'pyrevit.forms.ProgressBar()',
        'description': 'Standard pyRevit progress window with sample progress updates.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-select-list',
        'category': 'pyRevit standard',
        'title': 'List selection (multi-select)',
        'relative_path': '',
        'called_by': 'pyrevit.forms.SelectFromList.show(multiselect=True)',
        'description': 'Standard pyRevit list selector with seeded names.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-select-list-single',
        'category': 'pyRevit standard',
        'title': 'List selection (single-select)',
        'relative_path': '',
        'called_by': 'pyrevit.forms.SelectFromList.show(multiselect=False)',
        'description': 'Standard pyRevit single-choice list with seeded names.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-select-open-docs',
        'category': 'pyRevit standard',
        'title': 'Open document selector',
        'relative_path': '',
        'called_by': 'pyrevit.forms.select_open_docs()',
        'description': 'Standard pyRevit selector for currently open Revit documents.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'pyrevit-select-parameters',
        'category': 'pyRevit standard',
        'title': 'Parameter selector',
        'relative_path': '',
        'called_by': 'pyrevit.forms.select_parameters()',
        'description': 'Standard pyRevit parameter selector that requires Revit elements.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'pyrevit-select-revisions',
        'category': 'pyRevit standard',
        'title': 'Revision selector',
        'relative_path': '',
        'called_by': 'pyrevit.forms.select_revisions()',
        'description': 'Standard pyRevit selector backed by active-model revisions.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'pyrevit-select-sheets',
        'category': 'pyRevit standard',
        'title': 'Sheet selector',
        'relative_path': '',
        'called_by': 'pyrevit.forms.select_sheets()',
        'description': 'Standard pyRevit selector backed by active-model sheets.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'pyrevit-select-views',
        'category': 'pyRevit standard',
        'title': 'View selector',
        'relative_path': '',
        'called_by': 'pyrevit.forms.select_views()',
        'description': 'Standard pyRevit selector backed by active-model views.',
        'uses_seed_data': False,
        'sample_data_label': 'Host/model data required',
        'can_launch': False,
    },
    {
        'id': 'pyrevit-show-balloon',
        'category': 'pyRevit standard',
        'title': 'Balloon notification',
        'relative_path': '',
        'called_by': 'pyrevit.forms.show_balloon()',
        'description': 'Standard pyRevit balloon notification with a sample message.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'pyrevit-warning-bar',
        'category': 'pyRevit standard',
        'title': 'Warning bar',
        'relative_path': '',
        'called_by': 'pyrevit.forms.WarningBar()',
        'description': 'Standard pyRevit selection warning bar used during interactive picks.',
        'uses_seed_data': False,
        'sample_data_label': 'Interactive pick required',
        'can_launch': False,
    },
    {
        'id': 'ui-gallery',
        'category': 'DevSandbox',
        'title': 'UI Gallery',
        'relative_path': 'KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/Gallery.xaml',
        'called_by': 'KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/script.py',
        'description': 'This gallery window, opened as a nested safe preview.',
        'uses_seed_data': True,
        'can_launch': True,
    },
    {
        'id': 'ui-gallery-shared-range-controls',
        'category': 'DevSandbox',
        'title': 'Shared NumberBox, Slider and ProgressBar',
        'relative_path': 'KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/fixtures/SharedRangeControls.xaml',
        'called_by': 'UI Gallery shared style smoke check',
        'description': 'Try numeric entry, a stepped Slider, and both ProgressBar modes with fictional sheet-review values.',
        'uses_seed_data': False,
        'sample_data_label': 'Fictional values in XAML',
        'can_launch': True,
    },
    {
        'id': 'ui-gallery-preview-fixture',
        'category': 'DevSandbox',
        'title': 'UI Gallery preview fixture',
        'relative_path': 'KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/fixtures/PreviewFixture.xaml',
        'called_by': 'tests/ui_gallery_catalog_test.py fixture allowlist',
        'description': 'Safe test fixture for catalog preview checks.',
        'uses_seed_data': False,
        'sample_data_label': 'Static fixture',
        'can_launch': True,
    },
)


def _with_sample_data_label(launcher):
    row = dict(launcher)
    if 'sample_data_label' not in row:
        if row.get('uses_seed_data'):
            row['sample_data_label'] = 'Seeded sample data'
        else:
            row['sample_data_label'] = 'Catalog only'
    return row


def gallery_launchers():
    """Return independent launcher dictionaries ordered by identifier."""
    templates = [dict(id=identity, category='Template', title='Template - ' + identity.split('-')[1].title(),
                      relative_path='lib/GUI/_templates/' + filename,
                      called_by='UI Gallery reference template',
                      description='Shared {} reference with fictional data and local actions.'.format(identity.split('-')[1]),
                      uses_seed_data=True, can_launch=True)
                 for identity, filename in TEMPLATE_FILES.items()]
    dialogs = [dict(id=identity, category='Shared dialog', title=title,
                    relative_path='lib/GUI/dialogs/' + DIALOG_FILES[choices[0][0]],
                    variants=[dict(id=key, label=label) for key, label in choices],
                    called_by='Shared dialog API; see the discovered tool callers',
                    description='Shared production dialog with fictional preview data and explicit results. Tool callers are discovered from source.',
                    uses_seed_data=True, can_launch=True)
               for identity, title, choices in DIALOG_FAMILIES]
    return [_with_sample_data_label(launcher)
            for launcher in sorted(list(_LAUNCHERS) + templates + dialogs, key=lambda item: item['id'])]


def launcher_by_id(launcher_id):
    """Return a launcher definition for an exact identifier, if available."""
    for launcher in gallery_launchers():
        if launcher['id'] == launcher_id:
            return _with_sample_data_label(launcher)
    return None
