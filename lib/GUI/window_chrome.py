"""Opt-in WPF shell loader with no import-time pyRevit or document dependency.

The caller owns data, showing the window, accept/cancel semantics, modeless
lifetime, and Revit operations. This module shares only presentation.
"""
from __future__ import unicode_literals

import os

from GUI.window_metadata import WindowMetadata

COMPONENTS_XAML = os.path.join(os.path.dirname(__file__), 'Resources', 'KLCodeComponents.xaml')
_DICTIONARIES = {}


def access_text(text):
    """Escape a tool-supplied Label or Button caption.

    Both draw text as AccessText, which reads "_" as an Alt-shortcut marker and hides it; "__" shows one underscore.
    """
    return text.replace('_', '__') if text else text


def revit_window_handle():
    """Resolve Revit's owner handle when running inside the host."""
    try:
        from pyrevit.api import AdWindows
    except ImportError:
        return None
    return AdWindows.ComponentManager.ApplicationWindow


def shared_resources(xaml_path=COMPONENTS_XAML):
    """One parsed ResourceDictionary per process for the shared chain.

    Every window merges the same instance (WPF allows a dictionary in several
    MergedDictionaries), so the foundation, tokens and icons parse once instead
    of once per window; Recall's content control shares it with its window.
    """
    from System import Uri
    from System.Windows import ResourceDictionary

    if xaml_path not in _DICTIONARIES:
        resources = ResourceDictionary()
        resources.Source = Uri(xaml_path)
        _DICTIONARIES[xaml_path] = resources
    return _DICTIONARIES[xaml_path]


def load_window(window, xaml_path, title, version=None, navigate=None, close_handler=None):
    """Load a body with shared chrome; do not show it or change DataContext.

    ``navigate`` receives an absolute URI; Gallery supplies a local simulation.
    Ordinary callers omit it to use the same OS navigation as legacy windows.
    """
    try:
        import wpf
    except ImportError:
        # The same engine fallback the dialog adapters use; a bare import made it dead for them.
        from pyrevit.framework import wpf

    window.Resources.MergedDictionaries.Add(shared_resources())
    host_loader = getattr(window, 'load_xaml', None)
    if callable(host_loader):
        host_loader(xaml_path)
    else:
        wpf.LoadComponent(window, xaml_path)
    chrome = WindowChrome(window, WindowMetadata(title, version), navigate, close_handler)
    window._kla_chrome = chrome
    return chrome


def fit_window_height(window):
    """Fit a chromeless shared-shell window within caller height limits.

    Call after content, expansion or width changes. A bounded window with a
    star-row ScrollViewer keeps long content accessible once MaxHeight is hit.
    """
    from math import ceil
    from System.Windows import Size

    width = window.Width if window.Width == window.Width else float('inf')
    window.Content.Measure(Size(width, float('inf')))
    height = max(window.MinHeight, min(window.MaxHeight, ceil(window.Content.DesiredSize.Height)))
    window.Height = height
    return height


class WindowChrome(object):
    """Bind klcWindowShell named parts without workflow inheritance."""
    def __init__(self, window, metadata, navigate, close_handler=None):
        self.window = window
        self.navigate = navigate
        self.close_handler = close_handler
        self.shell = window.window_shell
        self.shell.Tag = metadata
        window.Title = metadata.Title
        self.shell.ApplyTemplate()
        template = self.shell.Template
        self.header = template.FindName('klcShell_Header', self.shell)
        self.title = template.FindName('klcHeader_title', self.shell)
        self.close_button = template.FindName('klcHeader_close', self.shell)
        self.close_button.ContentTemplate = window.FindResource('klcCloseCaption')
        self.body = template.FindName('klcShell_Body', self.shell)
        self.footer = template.FindName('klcShell_Footer', self.shell)
        self.version = template.FindName('klcFooter_version', self.shell)
        self.prototype = template.FindName('klcFooter_prototype', self.shell)
        self.outreach = template.FindName('klcFooter_outreach', self.shell)
        self.close_button.Click += self._close
        window.PreviewKeyDown += self._key
        self.header.MouseLeftButtonDown += self._drag
        self.prototype.RequestNavigate += self._navigate
        self.outreach.RequestNavigate += self._navigate

    def _close(self, sender, args):
        if self.close_handler is not None:
            self.close_handler(sender, args)
        else:
            self.window.Close()

    def hide_footer(self):
        """Omit this window's footer and row without changing the shared template."""
        from System.Windows import GridLength, Visibility
        from System.Windows.Controls import Grid
        from System.Windows.Media import VisualTreeHelper

        self.footer.Visibility = Visibility.Collapsed
        # The footer row has no name; collapse the row the footer grid occupies.
        grid = VisualTreeHelper.GetParent(self.footer)
        grid.RowDefinitions[Grid.GetRow(self.footer)].Height = GridLength(0)

    def detach_escape(self):
        """Let the window route Escape itself (Action Choice keeps Cancel and Close distinct)."""
        self.window.PreviewKeyDown -= self._key

    def _key(self, sender, args):
        """Escape follows the same close policy as the header Close button."""
        from System.Windows.Input import Key
        if args.Key == Key.Escape:
            args.Handled = True
            self._close(sender, args)

    def _drag(self, sender, args):
        from System.Windows.Input import MouseButtonState
        if args.LeftButton == MouseButtonState.Pressed:
            self.window.DragMove()
            args.Handled = True

    def _navigate(self, sender, args):
        args.Handled = True
        uri = args.Uri.AbsoluteUri
        if self.navigate is not None:
            self.navigate(uri)
        else:
            from System.Diagnostics.Process import Start
            Start(uri)
