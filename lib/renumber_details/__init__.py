"""Host-independent helpers for the Renumber Details command.

`layout` orders viewport rectangles per the KL&A detail-sheet reading order.
`numbering` turns an ordered list into a collision-safe Detail Number plan.
Neither module imports Revit, so both run under CPython tests and IronPython.
"""
