import os

from pyrevit import forms


xaml_file = os.path.join(os.path.dirname(__file__), "wpf_form.xaml")
dialog = forms.WPFWindow(xaml_file, handle_esc=False)
dialog.show_dialog()
