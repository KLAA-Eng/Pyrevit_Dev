# LearnRevitAPI snippets

These examples come from the linked LearnRevitAPI records in Notion, with
the repository's snippet headers, inline tooltips, and section spacing.
Use pyRevit with IronPython as the reference environment. Choose the
example you need and adapt it to a disposable command with its required
inputs and companion files.

The Obsidian `wiki.Code-Snippets / pyRevit Bundles` vault and the
[Notion Bundle Field Guide](https://app.notion.com/p/40d5b7f93e0c81cd87ebd4078e305d2c)
provide bundle context. Erik Frits wrote the source examples.
[LearnRevitAPI reuse terms](https://learnrevitapi.com/terms/)

| Topic and sample | Host and effect | Topic references |
| --- | --- | --- |
| [Script starter](pyRevit_Template.py) | Active Revit document. Sets up command context and prints the source-location shortcut. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/pyrevit-template/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c80e4b15cc0eef8c911fb) |
| [Filtered collection, views, and sheets](Filtered_Element_Collector.py) | Active Revit project. Contains three collector blocks and two views-and-sheets blocks. Some examples create views or change view graphics. | [Collector source](https://learnrevitapi.com/resources/code-samples/filtered-element-collector/) · [Collector in Notion](https://app.notion.com/p/3cd5b7f93e0c80b1b94df75b79164546) · [Views and sheets source](https://learnrevitapi.com/resources/code-samples/view-sheets/) · [Views and sheets in Notion](https://app.notion.com/p/3cd5b7f93e0c802b9df2c8705eef41c7) |
| [Selection](API_Selection.py) | Interactive Revit session. Demonstrates picking elements and points, filtering selections, and setting the UI selection. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/selection/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c808c8c28f4cf2c213ee6) |
| [Parameters](API_Parameters.py) | Active document and suitable elements. Covers finding, reading, writing, and inspecting parameters. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/parameters/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c809da2c8d23f2b82a866) |
| [Transactions](API_Transactions.py) | Writable disposable project. Shows transactions, error handling, context managers, subtransactions, and transaction groups. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/transactions/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c80a5b1b1eadb409f8522) |
| [Element creation](Create_Elements.py) | Writable disposable project. Shows how to create detail lines, rooms and tags, text notes, beams, and filled regions. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/create-elements/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c80e7a682d3de63fe0309) |
| [C# to Python](C%23_to_Python.py) | Active project. Contains side-by-side code for translating C# Revit API patterns and model operations into Python. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/translate-c-sharp/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c805fb189f238f138ef40) |
| [WPF form](WPF_Form.py) | pyRevit IronPython on Revit's UI thread. Loads the sibling [XAML](wpf_form.xaml) and demonstrates form controls and events. | [LearnRevitAPI](https://learnrevitapi.com/resources/code-samples/wpf/) · [Notion record](https://app.notion.com/p/3cd5b7f93e0c805fb920f4246ede0c63) |

## Trying the examples

Use a disposable project for examples that write parameters, create elements
or views, or change graphics. Supply the document, selection, and other inputs
the selected block expects. Keep `wpf_form.xaml` beside `WPF_Form.py` so the
sample can find it.

The files are reference examples. Validation covers syntax and file links.
