"""Loading a family into the project (FSP-006 stage 3).

Host-independent decisions for Load and Place, proven in FSP-002 test 05:

- Types already in the project are reused, never loaded again (technique 8).
- The project family a source would reload is found by Revit's own rule,
  same name and category (technique 9).
- Replacing an existing family definition asks native Revit's three
  choices once per operation, Cancel by default; Cancel ends the whole
  operation and nothing loads (technique 10).
- A picked type that already exists in another family of the same category
  is offered instead of loading a second copy (technique 12).
- Placement lists show Family : Type in pick order.

Revit work goes through a host object (see ``load_family``); the Revit
implementation is ``revit_loading.RevitLoadHost``.
"""
import time

from family_studio.models import SOURCE_RFA
from family_studio.naming import unique_copy_name
from family_studio.type_catalog import (
    family_name_for_file, find_loaded_family, find_types_in_other_families,
    partition_new_types)

# Answers to "Family Already Exists" (native Revit's choices).
KEEP_VALUES = 'overwrite version'
OVERWRITE_VALUES = 'overwrite version and parameter values'
CANCEL = 'cancel'

# Answers to "Type Already Exists" in another family.
USE_EXISTING = 'use existing'
LOAD_ANYWAY = 'load anyway'

# Outcome statuses.
LOADED = 'loaded'
REUSED = 'reused'
CANCELLED = 'cancelled'
FAILED = 'failed'

# Characters Revit does not accept in a type name.
INVALID_NAME_CHARACTERS = '\\:{}[]|;<>?`~'


class LoadCancelled(Exception):
    """Raised by a host when the user cancelled during the load."""


class ReplaceDecision(object):
    """Asks "Family Already Exists" at most once per load operation.

    Revit calls ``IFamilyLoadOptions`` once per loaded type, so the first
    answer is reused for the rest of the operation.

    Args:
        ask: ``ask(family_label, in_use)`` returning ``KEEP_VALUES``,
            ``OVERWRITE_VALUES``, or ``CANCEL``.
        family_label: Family name for the question.
    """

    def __init__(self, ask, family_label):
        self._ask = ask
        self.family_label = family_label
        self.answer = None
        self.in_use = None

    def decide(self, in_use):
        """Return ``(proceed, overwrite_parameter_values)`` for Revit."""
        if self.answer is None:
            self.in_use = bool(in_use)
            answer = self._ask(self.family_label, self.in_use)
            self.answer = answer if answer in (KEEP_VALUES, OVERWRITE_VALUES) \
                else CANCEL
        return self.answer != CANCEL, self.answer == OVERWRITE_VALUES

    @property
    def cancelled(self):
        return self.answer == CANCEL


class PlacementType(object):
    """A type offered for placement after a load."""

    def __init__(self, type_id, family_name, type_name):
        self.type_id = type_id
        self.family_name = family_name
        self.type_name = type_name

    @property
    def label(self):
        return u'{} : {}'.format(self.family_name, self.type_name)

    def __repr__(self):
        return 'PlacementType({!r})'.format(self.label)


class LoadOutcome(object):
    """What one Load did.

    Attributes:
        status: ``LOADED``, ``REUSED``, ``CANCELLED``, or ``FAILED``.
        family_name: Family name in the project.
        family_id: Project family id after the load, or None.
        placement_types: ``PlacementType`` list in pick order.
        loaded_types: Type names loaded from the source.
        reused_types: ``{picked name: existing project name}`` in the family.
        other_family_types: ``{picked name: [family names]}`` found in
            other families of the category.
        other_family_answer: ``USE_EXISTING``, ``LOAD_ANYWAY``, ``CANCEL``,
            or None when not asked.
        replace_answer: Answer to "Family Already Exists", or None.
        message: Text for the status bar.
        seconds: Time taken.
    """

    def __init__(self, status, family_name, message=''):
        self.status = status
        self.family_name = family_name
        self.family_id = None
        self.placement_types = []
        self.loaded_types = []
        self.reused_types = {}
        self.other_family_types = {}
        self.other_family_answer = None
        self.replace_answer = None
        self.message = message
        self.seconds = 0.0

    @property
    def can_place(self):
        return self.status in (LOADED, REUSED) and bool(self.placement_types)

    def to_dict(self):
        return {
            'status': self.status,
            'family_name': self.family_name,
            'placement_types': [t.label for t in self.placement_types],
            'loaded_types': list(self.loaded_types),
            'reused_types': dict(self.reused_types),
            'other_family_types': dict(self.other_family_types),
            'other_family_answer': self.other_family_answer,
            'replace_answer': self.replace_answer,
            'message': self.message,
            'seconds': self.seconds,
        }


def project_family_name(item):
    """The name the family has (or will have) in the project."""
    if item.source_kind == SOURCE_RFA:
        return family_name_for_file(item.source_path)
    return item.name


def load_family(item, host, ask_replace, ask_other_family, picked_types=None,
                clock=time.time):
    """Load ``item`` (a family) into the project and list types to place.

    Args:
        item: A family ``LibraryItem`` from an ``.rfa`` or a library ``.rvt``.
        host: Revit adapter with:
            ``family_category(item)`` the category name of the source family;
            ``project_families()`` -> ``[(family_id, name, category)]``;
            ``project_types(category)`` ->
            ``[(type_id, type_name, family_id, family_name, category)]``;
            ``family_types(family_id)`` -> ``[(type_id, type_name)]``;
            ``load(item, type_names, decision)`` loads in one named
            transaction and returns the loaded family id, or None when Revit
            loaded nothing because an identical family is present. It
            raises ``LoadCancelled`` (after rolling back) when
            ``decision.cancelled``. ``type_names`` None loads the whole
            family.
        ask_replace: ``ask(family_label, in_use)``, see ``ReplaceDecision``.
        ask_other_family: ``ask(found)`` where ``found`` is
            ``{picked name: [family names]}``; returns ``USE_EXISTING``,
            ``LOAD_ANYWAY``, or ``CANCEL``.
        picked_types: Type names picked from a type catalog, in pick order,
            or None to load the whole family.

    Returns:
        ``LoadOutcome``.
    """
    started = clock()
    name = project_family_name(item)
    outcome = LoadOutcome(LOADED, name)
    try:
        _load(item, host, ask_replace, ask_other_family, picked_types,
              outcome)
    except LoadCancelled:
        outcome.status = CANCELLED
        outcome.placement_types = []
        outcome.message = 'Load cancelled. Nothing was loaded.'
    except Exception as error:
        outcome.status = FAILED
        outcome.placement_types = []
        outcome.message = u'{} could not be loaded: {}'.format(name, error)
    outcome.seconds = round(clock() - started, 3)
    return outcome


def _load(item, host, ask_replace, ask_other_family, picked_types, outcome):
    name = outcome.family_name
    category = item.category or host.family_category(item)
    families = list(host.project_families())
    family_id = find_loaded_family(name + '.rfa', category, families)
    existing = dict((type_name, type_id) for type_id, type_name
                    in (host.family_types(family_id)
                        if family_id is not None else []))
    picked = _unique(picked_types) if picked_types is not None else None
    chosen = {}                     # picked name -> PlacementType

    to_load = None                  # None: the whole family
    if picked is not None:
        to_load, already = partition_new_types(picked, existing.keys())
        outcome.reused_types = already
        if to_load:
            found = find_types_in_other_families(
                to_load, category, host.project_types(category), family_id)
            if found:
                outcome.other_family_types = dict(
                    (picked_name, [family for _, family in matches])
                    for picked_name, matches in found.items())
                answer = ask_other_family(outcome.other_family_types)
                outcome.other_family_answer = answer
                if answer == USE_EXISTING:
                    for picked_name, matches in found.items():
                        type_id, family_name = matches[0]
                        chosen[picked_name] = PlacementType(
                            type_id, family_name,
                            _matching_name(host, type_id, picked_name,
                                           category))
                    to_load = [n for n in to_load if n not in found]
                elif answer != LOAD_ANYWAY:
                    raise LoadCancelled()

    loaded_id = None
    if to_load is None or to_load:
        decision = ReplaceDecision(ask_replace, name)
        try:
            loaded_id = host.load(item, to_load, decision)
        finally:
            # Recorded even when the host raises LoadCancelled.
            outcome.replace_answer = decision.answer
        if decision.cancelled:
            raise LoadCancelled()
        outcome.loaded_types = list(to_load or [])
    else:
        outcome.status = REUSED

    # Replacing a definition can give the family a new id (FSP-002, 2024),
    # so find it again and re-read its types.
    if loaded_id is None:
        loaded_id = find_loaded_family(name + '.rfa', category,
                                       host.project_families())
        if outcome.status == LOADED and not outcome.loaded_types \
                and family_id is not None:
            outcome.status = REUSED  # identical family already loaded
    outcome.family_id = loaded_id
    current = list(host.family_types(loaded_id)) if loaded_id is not None \
        else []
    by_lower = dict((type_name.strip().lower(), (type_id, type_name))
                    for type_id, type_name in current)

    if picked is None:
        outcome.placement_types = [PlacementType(type_id, name, type_name)
                                   for type_id, type_name in current]
    else:
        for picked_name in picked:
            if picked_name in chosen:
                outcome.placement_types.append(chosen[picked_name])
                continue
            match = by_lower.get(picked_name.strip().lower())
            if match is not None:
                outcome.placement_types.append(
                    PlacementType(match[0], name, match[1]))
    outcome.message = _message(outcome)


def _matching_name(host, type_id, picked_name, category):
    for row in host.project_types(category):
        if row[0] == type_id:
            return row[1]
    return picked_name


def _unique(names):
    seen = set()
    result = []
    for name in names:
        key = name.strip().lower()
        if key not in seen:
            seen.add(key)
            result.append(name)
    return result


def _message(outcome):
    if outcome.status == REUSED:
        return u'{} is already in the project; nothing was loaded.'.format(
            outcome.family_name)
    if outcome.loaded_types:
        count = len(outcome.loaded_types)
        return u'Loaded {} type{} of {}.'.format(
            count, '' if count == 1 else 's', outcome.family_name)
    return u'Loaded {}.'.format(outcome.family_name)


def type_name_problem(new_name, existing_names, current_name=None):
    """Why ``new_name`` cannot be used for a type, or '' when it can.

    Type names must be non-empty, avoid the characters Revit rejects, and
    be unique within the family ignoring case. ``current_name`` is the
    type's own name when renaming, which it may keep with a case change.
    """
    name = (new_name or '').strip()
    if not name:
        return 'Enter a type name.'
    bad = sorted(set(c for c in name if c in INVALID_NAME_CHARACTERS))
    if bad:
        return u'Type names cannot contain {}'.format(' '.join(bad))
    own = (current_name or '').strip().lower()
    for existing in existing_names:
        folded = existing.strip().lower()
        if folded == name.lower() and folded != own:
            return u'The family already has a type named {}.'.format(existing)
    return ''


def suggested_duplicate_name(type_name, existing_names):
    """A free name for a duplicate, such as "W12X26 copy1"."""
    return unique_copy_name(type_name, existing_names)


# Placement ------------------------------------------------------------------

# Revit FamilyPlacementType names for families drawn in a view.
VIEW_PLACEMENTS = ('ViewBased', 'CurveBasedDetail')

# Views where model families can be placed (Revit ViewType names).
MODEL_VIEWS = ('FloorPlan', 'CeilingPlan', 'EngineeringPlan', 'AreaPlan',
               'Section', 'Elevation', 'ThreeD', 'Detail')

# Views where detail and annotation families can be placed.
DETAIL_VIEWS = ('FloorPlan', 'CeilingPlan', 'EngineeringPlan', 'AreaPlan',
                'Section', 'Elevation', 'Detail', 'DraftingView', 'Legend')

VIEW_LABELS = {
    'ThreeD': 'a 3D view', 'DraftingView': 'a drafting view',
    'Legend': 'a legend', 'DrawingSheet': 'a sheet', 'Schedule': 'a schedule',
    'FloorPlan': 'a floor plan', 'CeilingPlan': 'a ceiling plan',
    'EngineeringPlan': 'a structural plan', 'Section': 'a section',
    'Elevation': 'an elevation', 'Detail': 'a detail view',
}


def placement_problem(family_label, placement_type, view_type):
    """Why the active view cannot host the family, or '' when it can.

    FSP-002 found that placing a beam from a view that cannot host it makes
    Revit say "The command to place an instance of this family is
    disabled". Checking first lets the window explain what to do instead.

    Args:
        family_label: Family name for the message.
        placement_type: Revit ``FamilyPlacementType`` name.
        view_type: Revit ``ViewType`` name of the active view.
    """
    view_label = VIEW_LABELS.get(view_type, u'this view ({})'.format(view_type))
    if placement_type in VIEW_PLACEMENTS:
        if view_type in DETAIL_VIEWS:
            return ''
        return (u'{} is drawn in a view and cannot be placed in {}. Open a '
                u'plan, section, elevation, or drafting view, then try again.'
                .format(family_label, view_label))
    if view_type in MODEL_VIEWS:
        return ''
    return (u'{} is a model family and cannot be placed in {}. Open a plan, '
            u'section, elevation, or 3D view, then try again.'
            .format(family_label, view_label))
