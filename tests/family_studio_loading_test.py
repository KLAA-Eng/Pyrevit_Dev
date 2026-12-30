"""Tests for the host-independent family loading decisions (FSP-006 stage 3)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import loading  # noqa: E402
from family_studio.loading import (  # noqa: E402
    CANCEL, KEEP_VALUES, LOAD_ANYWAY, OVERWRITE_VALUES, USE_EXISTING,
    LoadCancelled, ReplaceDecision, load_family, suggested_duplicate_name,
    type_name_problem)
from family_studio.models import (  # noqa: E402
    FAMILY, SOURCE_RFA, SOURCE_RVT, LibraryItem)

FRAMING = 'Structural Framing'


def rfa(name='W Shapes', category=FRAMING):
    return LibraryItem(FAMILY, name, 'L:\\Steel\\{}.rfa'.format(name),
                       SOURCE_RFA, category=category)


class FakeProject(object):
    """A project with families and types, loading like Revit does."""

    def __init__(self):
        self.families = {}          # id -> (name, category)
        self.types = {}             # id -> (name, family_id)
        self.next_id = 100
        self.loads = []
        self.source_types = {}      # family name -> type names in the source
        self.renumber_on_replace = False
        self.identical = set()      # family names already loaded unchanged
        self.category_reads = 0

    def add_family(self, name, category, type_names):
        family_id = self._id()
        self.families[family_id] = (name, category)
        for type_name in type_names:
            self.types[self._id()] = (type_name, family_id)
        return family_id

    def _id(self):
        self.next_id += 1
        return self.next_id

    def family_category(self, item):
        self.category_reads += 1
        return FRAMING

    def project_families(self):
        return [(family_id, name, category)
                for family_id, (name, category) in self.families.items()]

    def project_types(self, category):
        rows = []
        for type_id, (type_name, family_id) in sorted(self.types.items()):
            family_name, family_category = self.families[family_id]
            if family_category == category:
                rows.append((type_id, type_name, family_id, family_name,
                             category))
        return rows

    def family_types(self, family_id):
        return [(type_id, type_name) for type_id, (type_name, owner)
                in sorted(self.types.items()) if owner == family_id]

    def load(self, item, type_names, decision):
        name = loading.project_family_name(item)
        self.loads.append((name, type_names))
        existing = [fid for fid, (fname, _) in self.families.items()
                    if fname.lower() == name.lower()]
        if existing and name in self.identical and type_names is None:
            return None
        if existing:
            proceed, _ = decision.decide(in_use=True)
            if not proceed:
                raise LoadCancelled()
            family_id = existing[0]
            if self.renumber_on_replace:
                new_id = self._id()
                self.families[new_id] = self.families.pop(family_id)
                for type_id, (type_name, owner) in list(self.types.items()):
                    if owner == family_id:
                        self.types[type_id] = (type_name, new_id)
                family_id = new_id
        else:
            family_id = self.add_family(name, item.category or FRAMING, [])
        names = type_names if type_names is not None else \
            self.source_types.get(name, ['Default'])
        have = set(t.lower() for t, owner in self.types.values()
                   if owner == family_id)
        for type_name in names:
            if type_name.lower() not in have:
                self.types[self._id()] = (type_name, family_id)
        return family_id


class Answers(object):
    def __init__(self, replace=KEEP_VALUES, other=USE_EXISTING):
        self.replace = replace
        self.other = other
        self.replace_asked = []
        self.other_asked = []

    def ask_replace(self, label, in_use):
        self.replace_asked.append((label, in_use))
        return self.replace

    def ask_other(self, found):
        self.other_asked.append(found)
        return self.other


def run(project, item, answers, picked=None):
    return load_family(item, project, answers.ask_replace, answers.ask_other,
                       picked_types=picked)


class LoadWholeFamilyTests(unittest.TestCase):
    def test_new_family_loads_and_offers_all_its_types(self):
        project = FakeProject()
        project.source_types['W Shapes'] = ['W12X26', 'W14X22']
        answers = Answers()

        outcome = run(project, rfa(), answers)

        self.assertEqual(outcome.status, loading.LOADED)
        self.assertEqual([t.label for t in outcome.placement_types],
                         ['W Shapes : W12X26', 'W Shapes : W14X22'])
        self.assertEqual(project.loads, [('W Shapes', None)])
        self.assertEqual(answers.replace_asked, [])
        self.assertTrue(outcome.can_place)

    def test_an_identical_loaded_family_is_reused_without_asking(self):
        project = FakeProject()
        project.add_family('W Shapes', FRAMING, ['W12X26'])
        project.identical.add('W Shapes')
        answers = Answers()

        outcome = run(project, rfa(), answers)

        self.assertEqual(outcome.status, loading.REUSED)
        self.assertEqual(answers.replace_asked, [])
        self.assertEqual([t.type_name for t in outcome.placement_types],
                         ['W12X26'])
        self.assertIn('already in the project', outcome.message)

    def test_replacing_asks_once_and_cancel_loads_nothing(self):
        project = FakeProject()
        project.add_family('W Shapes', FRAMING, ['W12X26'])
        answers = Answers(replace=CANCEL)

        outcome = run(project, rfa(), answers)

        self.assertEqual(outcome.status, loading.CANCELLED)
        self.assertEqual(outcome.placement_types, [])
        self.assertFalse(outcome.can_place)
        self.assertEqual(answers.replace_asked, [('W Shapes', True)])
        self.assertEqual(outcome.replace_answer, CANCEL)

    def test_a_family_of_another_category_is_not_the_one_reloaded(self):
        project = FakeProject()
        project.add_family('W Shapes', 'Detail Items', ['Old'])
        project.source_types['W Shapes'] = ['W12X26']

        outcome = run(project, rfa(), Answers(), picked=['W12X26'])

        self.assertEqual(outcome.reused_types, {})

    def test_category_is_read_from_the_source_only_when_unknown(self):
        project = FakeProject()
        run(project, rfa(category=''), Answers())
        run(project, rfa('C Shapes'), Answers())

        self.assertEqual(project.category_reads, 1)

    def test_a_library_family_uses_its_own_name(self):
        project = FakeProject()
        item = LibraryItem(FAMILY, 'Tag - Beam', 'L:\\Lib\\Steel.rvt',
                           SOURCE_RVT, identity='uid', category=FRAMING)

        outcome = run(project, item, Answers())

        self.assertEqual(outcome.family_name, 'Tag - Beam')
        self.assertEqual(project.loads, [('Tag - Beam', None)])

    def test_host_errors_become_a_failed_outcome(self):
        class Broken(FakeProject):
            def load(self, item, type_names, decision):
                raise RuntimeError('file is locked')

        outcome = run(Broken(), rfa(), Answers())

        self.assertEqual(outcome.status, loading.FAILED)
        self.assertIn('file is locked', outcome.message)


class LoadCatalogTypesTests(unittest.TestCase):
    def test_only_new_types_load_and_existing_ones_are_reused(self):
        project = FakeProject()
        project.add_family('W Shapes', FRAMING, ['W12X26'])
        answers = Answers()

        outcome = run(project, rfa(), answers,
                      picked=['W14X22', 'w12x26', 'W14x22'])

        self.assertEqual(project.loads, [('W Shapes', ['W14X22'])])
        self.assertEqual(outcome.reused_types, {'w12x26': 'W12X26'})
        self.assertEqual(outcome.loaded_types, ['W14X22'])
        self.assertEqual([t.type_name for t in outcome.placement_types],
                         ['W14X22', 'W12X26'])

    def test_all_picked_types_present_means_nothing_loads(self):
        project = FakeProject()
        project.add_family('W Shapes', FRAMING, ['W12X26'])
        answers = Answers()

        outcome = run(project, rfa(), answers, picked=['W12x26'])

        self.assertEqual(outcome.status, loading.REUSED)
        self.assertEqual(project.loads, [])
        self.assertEqual(answers.replace_asked, [])
        self.assertEqual([t.label for t in outcome.placement_types],
                         ['W Shapes : W12X26'])

    def test_reused_types_are_read_again_when_the_family_gets_a_new_id(self):
        project = FakeProject()
        project.add_family('W Shapes', FRAMING, ['W12X26'])
        project.renumber_on_replace = True

        outcome = run(project, rfa(), Answers(), picked=['W14X22', 'W12X26'])

        self.assertEqual(outcome.status, loading.LOADED)
        self.assertEqual([t.type_name for t in outcome.placement_types],
                         ['W14X22', 'W12X26'])
        family_types = dict(project.family_types(outcome.family_id))
        self.assertEqual(
            set(t.type_id for t in outcome.placement_types),
            set(family_types))

    def test_types_in_another_family_are_offered_instead(self):
        project = FakeProject()
        project.add_family('W Shapes - Copy', FRAMING, ['W6X16'])
        answers = Answers(other=USE_EXISTING)

        outcome = run(project, rfa(), answers, picked=['W6x16', 'W8X10'])

        self.assertEqual(answers.other_asked,
                         [{'W6x16': ['W Shapes - Copy']}])
        self.assertEqual(project.loads, [('W Shapes', ['W8X10'])])
        self.assertEqual([t.label for t in outcome.placement_types],
                         ['W Shapes - Copy : W6X16', 'W Shapes : W8X10'])
        self.assertEqual(outcome.other_family_answer, USE_EXISTING)

    def test_load_anyway_loads_a_separate_copy(self):
        project = FakeProject()
        project.add_family('W Shapes - Copy', FRAMING, ['W6X16'])

        outcome = run(project, rfa(), Answers(other=LOAD_ANYWAY),
                      picked=['W6x16'])

        self.assertEqual(project.loads, [('W Shapes', ['W6x16'])])
        self.assertEqual([t.label for t in outcome.placement_types],
                         ['W Shapes : W6x16'])

    def test_cancel_on_the_type_question_loads_nothing(self):
        project = FakeProject()
        project.add_family('W Shapes - Copy', FRAMING, ['W6X16'])

        outcome = run(project, rfa(), Answers(other=CANCEL),
                      picked=['W6x16', 'W8X10'])

        self.assertEqual(outcome.status, loading.CANCELLED)
        self.assertEqual(project.loads, [])

    def test_using_existing_for_every_pick_loads_nothing(self):
        project = FakeProject()
        project.add_family('W Shapes - Copy', FRAMING, ['W6X16'])

        outcome = run(project, rfa(), Answers(), picked=['W6x16'])

        self.assertEqual(outcome.status, loading.REUSED)
        self.assertEqual(project.loads, [])
        self.assertTrue(outcome.can_place)


class ReplaceDecisionTests(unittest.TestCase):
    def test_asks_once_and_reuses_the_answer(self):
        asked = []

        def ask(label, in_use):
            asked.append((label, in_use))
            return OVERWRITE_VALUES

        decision = ReplaceDecision(ask, 'W Shapes')

        self.assertEqual(decision.decide(True), (True, True))
        self.assertEqual(decision.decide(False), (True, True))
        self.assertEqual(asked, [('W Shapes', True)])

    def test_keep_values_and_cancel(self):
        keep = ReplaceDecision(lambda label, in_use: KEEP_VALUES, 'F')
        self.assertEqual(keep.decide(False), (True, False))
        cancel = ReplaceDecision(lambda label, in_use: CANCEL, 'F')
        self.assertEqual(cancel.decide(False), (False, False))
        self.assertTrue(cancel.cancelled)

    def test_closing_the_question_counts_as_cancel(self):
        decision = ReplaceDecision(lambda label, in_use: None, 'F')
        self.assertEqual(decision.decide(True), (False, False))
        self.assertTrue(decision.cancelled)


class TypeNameTests(unittest.TestCase):
    def test_valid_and_invalid_names(self):
        existing = ['W12X26', 'W14X22']
        self.assertEqual(type_name_problem('W16X31', existing), '')
        self.assertIn('Enter', type_name_problem('  ', existing))
        self.assertIn(': ;', type_name_problem('W12:26;', existing))
        self.assertIn('W12X26', type_name_problem('w12x26', existing))

    def test_renaming_may_change_only_the_case(self):
        self.assertEqual(type_name_problem('w12x26', ['W12X26'],
                                           current_name='W12X26'), '')

    def test_duplicate_name_suggestion(self):
        self.assertEqual(suggested_duplicate_name(
            'W12X26', ['W12X26', 'W12X26 copy1']), 'W12X26 copy2')


class PlacementTests(unittest.TestCase):
    def test_model_families_need_a_model_view(self):
        self.assertEqual(loading.placement_problem(
            'W Shapes', 'CurveDrivenStructural', 'FloorPlan'), '')
        message = loading.placement_problem(
            'W Shapes', 'CurveDrivenStructural', 'DraftingView')
        self.assertIn('W Shapes is a model family', message)
        self.assertIn('a drafting view', message)

    def test_detail_families_need_a_view_that_shows_details(self):
        self.assertEqual(loading.placement_problem(
            'Strap', 'ViewBased', 'DraftingView'), '')
        self.assertEqual(loading.placement_problem(
            'Strap', 'CurveBasedDetail', 'Section'), '')
        self.assertIn('cannot be placed in a 3D view',
                      loading.placement_problem('Strap', 'ViewBased',
                                                'ThreeD'))

    def test_unknown_views_are_named(self):
        self.assertIn('this view (Walkthrough)', loading.placement_problem(
            'W Shapes', 'OneLevelBased', 'Walkthrough'))


if __name__ == '__main__':
    unittest.main()
