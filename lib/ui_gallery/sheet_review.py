"""Open the compiled, model-independent Sheet Review Gallery preview."""

import os


def show_sheet_review(extension_root, owner):
    from System import Activator, Environment
    from System.Reflection import Assembly

    runtime_major = Environment.Version.Major
    if runtime_major == 4:
        framework = 'net48'
    elif runtime_major >= 8:
        framework = 'net8.0-windows'
    else:
        raise RuntimeError('Sheet Review requires .NET Framework 4.8 or .NET 8 or later.')

    project_name = 'KLCode.Wpf.GalleryPilot'
    project_dir = os.path.join(extension_root, 'src', project_name)
    assembly_path = os.path.join(
        project_dir, 'bin', 'Debug', framework, project_name + '.dll')
    if not os.path.isfile(assembly_path):
        raise IOError(
            'Build ModernWpfGalleryPilot.sln in Debug in KLCodeWPF to prepare '
            'the Sheet Review preview. Expected: {}'.format(assembly_path))

    assembly = Assembly.LoadFrom(os.path.abspath(assembly_path))
    window_type = assembly.GetType(project_name + '.SheetReviewWindow', True)
    window = Activator.CreateInstance(window_type)
    window.Owner = owner
    window.ShowDialog()
