# Sheet Summary

Open a Revit project and choose **Drawing Review Lab → Review → Sheet
Summary**. The pyRevit output window shows how many model sheets and placeholder
sheets are in the project. It lists each model sheet's number and name in text
order by sheet number. A project with only placeholders shows the placeholder
count and an empty model sheet list.

Shift-click **Sheet Summary** to choose whether to include the list. Yes
includes it, No shows only the counts, and Cancel preserves the prior choice.
The choice is saved in the local pyRevit user profile. The list is enabled
by default.

The button can run with a family or no open document, in which case it asks you
to use a project document. The command only reads sheet information. Select
the [tab index](../../README.md) to find other examples or read the
[technical contract](SPEC.md).
