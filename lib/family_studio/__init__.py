"""Host-independent core for the Family Studio pyRevit command.

Modules in this package must not import Revit, pyRevit, or WPF so they can be
unit-tested outside Revit. They must stay compatible with IronPython 2.7 (the
command engine) and CPython 3 (the test runner).
"""
