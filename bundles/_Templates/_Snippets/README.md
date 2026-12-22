# Original pyRevit snippets

These examples are small enough to read on their own. Use pyRevit 7.0 with
IronPython as the reference environment. This folder is a source library.
To try a sample later, copy its code into a disposable command and supply the
entry point and sibling files the sample needs.

The Obsidian `wiki.Code-Snippets / pyRevit Bundles` vault and its
[Notion Bundle Field Guide](https://app.notion.com/p/40d5b7f93e0c81cd87ebd4078e305d2c)
provided bundle context. The LearnRevitAPI topic pages and the Notion records
below provide the topic map. The example implementations here are original.
[LearnRevitAPI reuse terms](https://learnrevitapi.com/terms/)

| Topic and sample | Host and effect | Topic references |
| --- | --- | --- |
| [Script starter](script_starter.py) | Command entry point in pyRevit, or standalone IronPython. Prints one line. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/pyrevit-template/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c80e4b15cc0eef8c911fb) |
| [Filtered collection](filtered_collection.py) | Active project. Orders levels by elevation from the project origin and reports values in feet. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/filtered-element-collector/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c80b1b94df75b79164546) |
| [Selection](selection.py) | Interactive Revit command with a document. Picks an element, reports its category, and exits on Escape. No model write. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/selection/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c808c8c28f4cf2c213ee6) |
| [Views and sheets](views_and_sheets.py) | Active project. Reads non-placeholder sheets and counts placed views. The API count excludes placed schedules. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/view-sheets/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c802b9df2c8705eef41c7) |
| [Parameters](parameters.py) | One selected element. Reads the built-in text Mark if present. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/parameters/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c809da2c8d23f2b82a866) |
| [Transactions](transactions.py) | Writable disposable project and one selected element with an editable Mark. Temporarily sets the Mark and always requests rollback. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/transactions/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c80a5b1b1eadb409f8522) |
| [Element creation](create_elements.py) | Writable disposable project and explicit confirmation. Creates one model line and its sketch plane in a transaction. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/create-elements/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c80e7a682d3de63fe0309) |
| [C# to Python](translation.py) | Active project. Counts viewports in Python and shows the equivalent [C# method](translation.cs) for a caller with `RevitAPI.dll`. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/translate-c-sharp/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c805fb189f238f138ef40) |
| [WPF form](wpf_form.py) | pyRevit IronPython on Revit's UI thread. Opens the sibling [XAML](wpf_form.xaml) as a dismissible window. No model write. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/wpf/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c805fb920f4246ede0c63) |

## Model changes

Use a disposable project for the transaction and creation samples. The
transaction sample demonstrates `Start()` and `RollBack()`. The creation
sample commits after both the sketch plane and line exist, and requests
rollback if a failure leaves the transaction started. Review the returned
transaction status before reporting success. If you decline creation, the
transaction never starts.
[Autodesk transaction classes](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API/files/Revit_API_Developers_Guide/Basic_Interaction_with_Revit_Elements/Transactions/Revit_API_Revit_API_Developers_Guide_Basic_Interaction_with_Revit_Elements_Transactions_Transaction_Classes_html.html)

The read-only selection and model-query samples use an active Revit UI or DB
document as shown above. The WPF sample needs both the Python and XAML files
side by side and uses the Revit window as owner.
[pyRevit WPFWindow reference](https://docs.pyrevitlabs.io/latest/reference/pyrevit/forms/_ipy/#pyrevit.forms._ipy.WPFWindow)

Syntax and file checks are static. Live Revit execution of these standalone
examples remains pending.
