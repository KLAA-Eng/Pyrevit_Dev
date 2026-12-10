import ast
import os
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _dialog_methods(source_path, class_name):
    """Load the host-independent selection event methods from the GUI source."""
    with open(source_path, 'r', encoding='utf-8', errors='replace') as source_file:
        module = ast.parse(source_file.read(), source_path)
    dialog = next(node for node in module.body
                  if isinstance(node, ast.ClassDef) and node.name == class_name)
    methods = [node for node in dialog.body
               if isinstance(node, ast.FunctionDef)
               and node.name == 'button_run']
    namespace = {}
    exec(compile(ast.Module(body=methods, type_ignores=[]), source_path, 'exec'),
         namespace)
    return namespace


class ListDialogActionTests(unittest.TestCase):
    def test_duplicate_action_closes_before_invoking_the_model_callback(self):
        path = os.path.join(PROJECT_ROOT, 'lib', 'GUI', 'DuplicateSheets.py')
        methods = _dialog_methods(path, 'DuplicateSheets')
        actions = []
        dialog = type('Dialog', (), {})()
        dialog.Close = lambda: actions.append('close')
        dialog._run_handler = lambda: actions.append('run')
        methods['button_run'](dialog, None, None)
        self.assertEqual(['close', 'run'], actions)


if __name__ == '__main__':
    unittest.main()
