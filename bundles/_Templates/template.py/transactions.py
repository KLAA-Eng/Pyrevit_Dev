# -*- coding: utf-8 -*-
__title__   = "Samples - Transactions"
__version__ = "v1.0"
__doc__     = """Version = 1.0
Date    = 06.15.2024
Status: Stable
_____________________________________________________________________
Description:
Examples for standard transactions, error handling, context managers,
subtransactions, and transaction groups.

_____________________________________________________________________
How-To:
1. Choose one transaction pattern and supply the model operation.
2. Test changes and rollback behavior in a disposable project.

_____________________________________________________________________
Last Updates:
- [06.15.2024] v1.0 - Source version recorded in the LearnRevitAPI snippet."""


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from Autodesk.Revit.DB import *

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
# ==================================================================
# Variables
# ------------------------------------------------------------------

app    = __revit__.Application
uidoc  = __revit__.ActiveUIDocument
doc    = __revit__.ActiveUIDocument.Document #type:Document


# ╔╦╗╦═╗╔═╗╔╗╔╔═╗╔═╗╔═╗╔╦╗╦╔═╗╔╗╔  ╔═╗╔═╗╔╦╗╔═╗╦  ╔═╗╔═╗
#  ║ ╠╦╝╠═╣║║║╚═╗╠═╣║   ║ ║║ ║║║║  ╚═╗╠═╣║║║╠═╝║  ║╣ ╚═╗
#  ╩ ╩╚═╩ ╩╝╚╝╚═╝╩ ╩╚═╝ ╩ ╩╚═╝╝╚╝  ╚═╝╩ ╩╩ ╩╩  ╩═╝╚═╝╚═╝
# ==================================================================
# Transaction samples
# ------------------------------------------------------------------

#🟠 Regular Transaction
t = Transaction(doc, 'Change-Name')
t.Start()

# Changes Here...

t.Commit()

#--------------------------------------------------
#🟠 Regular Transaction + Try/Except
t = Transaction(doc, 'Change-Name')
t.Start()
try:

    # Changes Here...
    t.Commit()
except:
    t.RollBack()

#--------------------------------------------------
#🟠 Regular Transaction as Context-Manager
with Transaction(doc, 'Change-Name') as t:
    t.Start()

    #Changes Here

    t.Commit()

#--------------------------------------------------
#🟠 Sub-Transactions can only exist inside regular Transaction
t = Transaction(doc, 'Change-Name')
t.Start()

# Changes Can be Here...

st1 = SubTransaction(doc)
st1.Start()

# Changes Can be Here...
st1.Commit()

# Changes Can be Here...
st2 = SubTransaction(doc)
st2.Start()

# Changes Can be Here...
st2.Commit()

t.Commit()

#--------------------------------------------------
#🟠 TransactionGroup - Combine Multiple Transactions

tg = TransactionGroup(doc, "Change-Name")
tg.Start()

t1 = Transaction(doc, 'Change A')
t1.Start()

# Changes here
t1.Commit()

t2 = Transaction(doc, 'Change B')
t2.Start()

# Changes here
t2.Commit()

tg.Assimilate() # Combine All Transacitons into one

