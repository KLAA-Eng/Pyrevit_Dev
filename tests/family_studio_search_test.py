"""Tests for the Family Studio search and filter engine (FSP-005)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import search  # noqa: E402
from family_studio.models import (  # noqa: E402
    DRAFTING_VIEW, FAMILY, LEGEND, SCHEDULE, SHEET, SOURCE_RFA, SOURCE_RVT,
    LibraryItem)
from family_studio.scanner import DuplicateInfo  # noqa: E402
from family_studio.search import (  # noqa: E402
    FACET_CATEGORY, FACET_KIND, FACET_SOURCE, FACET_TAG, FACET_VERSION,
    SearchIndex, SearchQuery, tokenize)

LIB = 'L:\\Library\\2026'
DETAILS = LIB + '\\Details_2026.rvt'
W_SHAPES = LIB + '\\Steel\\W Shapes.rfa'
W_COPY = LIB + '\\Steel\\W Shapes - Copy.rfa'
C_SHAPES = LIB + '\\Steel\\C Shapes.rfa'


def family(path, category, types=(), parameters=None, version=2026):
    name = os.path.splitext(path.split('\\')[-1])[0]
    return LibraryItem(FAMILY, name, path, SOURCE_RFA, category=category,
                       type_names=types, parameters=parameters,
                       saved_version=version)


def view(kind, name, category='', version=2026, path=DETAILS):
    return LibraryItem(kind, name, path, SOURCE_RVT, identity=name,
                       category=category, saved_version=version)


def sample_items():
    return [
        family(W_SHAPES, 'Structural Framing', ['W12X26', 'W14X22', 'W8X10'],
               {'Nominal Weight': '26 lbf/ft', 'Width': ''}),
        family(W_COPY, 'Structural Framing', ['W12X26', 'W6X16']),
        family(C_SHAPES, 'Structural Framing', ['C10X15.3']),
        family(LIB + '\\Details\\Arrow.rfa', 'Detail Items', ['Standard'],
               version=2024),
        view(DRAFTING_VIEW, 'TYP FOOTING DETAIL'),
        view(LEGEND, 'STEEL TAGS'),
        view(SCHEDULE, 'BEAM SCHEDULE'),
        view(SHEET, 'S-501 - STEEL DETAILS'),
    ]


def names(result):
    return [row.item.name for row in result.rows]


class TokenizeTests(unittest.TestCase):
    def test_words_are_lower_cased_and_deduplicated(self):
        self.assertEqual(tokenize('  W12  Beam w12 '), ['w12', 'beam'])

    def test_quotes_keep_a_phrase_together(self):
        self.assertEqual(tokenize('"W  Shapes" w12'), ['w shapes', 'w12'])

    def test_unmatched_quote_runs_to_the_end(self):
        self.assertEqual(tokenize('steel "typ foot'), ['steel', 'typ foot'])

    def test_blank_text_has_no_words(self):
        self.assertEqual(tokenize(None), [])
        self.assertEqual(tokenize(' "" '), [])


class TextMatchTests(unittest.TestCase):
    def setUp(self):
        self.index = SearchIndex(sample_items())

    def run_query(self, text, **filters):
        return self.index.search(SearchQuery(text, **filters))

    def test_no_text_returns_everything_sorted_by_name(self):
        result = self.run_query('')

        self.assertEqual(result.total, 8)
        self.assertEqual(names(result)[0], 'Arrow')

    def test_a_type_name_finds_its_family_and_reports_why(self):
        result = self.run_query('w14x22')

        self.assertEqual(names(result), ['W Shapes'])
        self.assertEqual(result.rows[0].hits, [('type', 'W14X22')])

    def test_every_word_must_match(self):
        self.assertEqual(names(self.run_query('steel tags')), ['STEEL TAGS'])
        self.assertEqual(names(self.run_query('steel nothing')), [])

    def test_words_may_match_different_fields(self):
        result = self.run_query('framing w6x16')

        self.assertEqual(names(result), ['W Shapes - Copy'])
        self.assertEqual(result.rows[0].hits,
                         [('category', 'Structural Framing'),
                          ('type', 'W6X16')])

    def test_parameter_names_and_values_match(self):
        self.assertEqual(names(self.run_query('nominal')), ['W Shapes'])
        result = self.run_query('26 lbf')
        self.assertEqual(names(result), ['W Shapes'])
        self.assertIn(('parameter', 'Nominal Weight: 26 lbf/ft'),
                      result.rows[0].hits)

    def test_tags_match_without_a_rebuild(self):
        tags = {}
        key = sample_items()[3].key
        query = SearchQuery('favorite-arrow')

        self.assertEqual(names(self.index.search(query, tags.get)), [])
        tags[key] = ['Favorite-Arrow']
        result = self.index.search(query, tags_for=tags.get)

        self.assertEqual(names(result), ['Arrow'])
        self.assertEqual(result.rows[0].hits, [('tag', 'Favorite-Arrow')])

    def test_name_matches_rank_ahead_of_other_fields(self):
        items = [family(LIB + '\\Beam Clip.rfa', 'Detail Items'),
                 family(LIB + '\\Clip.rfa', 'Detail Items'),
                 family(LIB + '\\Angle.rfa', 'Detail Items', ['Clip Angle']),
                 family(LIB + '\\Paper Clip.rfa', 'Detail Items')]

        result = SearchIndex(items).search(SearchQuery('clip'))

        self.assertEqual(names(result),
                         ['Clip', 'Beam Clip', 'Paper Clip', 'Angle'])
        self.assertEqual([row.rank for row in result.rows], [
            search.RANK_NAME_EXACT, search.RANK_NAME_CONTAINS,
            search.RANK_NAME_CONTAINS, search.RANK_OTHER_FIELD])

    def test_name_prefix_ranks_ahead_of_contains(self):
        items = [family(LIB + '\\Steel Beam.rfa', 'Detail Items'),
                 family(LIB + '\\Beam Seat.rfa', 'Detail Items')]

        result = SearchIndex(items).search(SearchQuery('beam'))

        self.assertEqual(names(result), ['Beam Seat', 'Steel Beam'])

    def test_quoted_phrase_must_appear_together(self):
        self.assertEqual(names(self.run_query('"steel details"')),
                         ['S-501 - STEEL DETAILS'])
        self.assertEqual(names(self.run_query('"details steel"')), [])

    def test_same_name_sorts_by_source_file(self):
        items = [view(LEGEND, 'KEY', path=LIB + '\\b.rvt'),
                 view(LEGEND, 'KEY', path=LIB + '\\A.rvt')]

        result = SearchIndex(items).search(SearchQuery('key'))

        self.assertEqual([row.item.source_name for row in result.rows],
                         ['A.rvt', 'b.rvt'])


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.items = sample_items()
        self.index = SearchIndex(self.items)

    def test_values_in_one_facet_combine_with_or(self):
        result = self.index.search(SearchQuery(kinds=[LEGEND, SCHEDULE]))

        self.assertEqual(names(result), ['BEAM SCHEDULE', 'STEEL TAGS'])

    def test_different_facets_combine_with_and(self):
        result = self.index.search(SearchQuery(
            kinds=[FAMILY], categories=['detail items']))

        self.assertEqual(names(result), ['Arrow'])

    def test_source_and_version_filters(self):
        self.assertEqual(
            names(self.index.search(SearchQuery(sources=[DETAILS.upper()]))),
            ['BEAM SCHEDULE', 'S-501 - STEEL DETAILS', 'STEEL TAGS',
             'TYP FOOTING DETAIL'])
        self.assertEqual(
            names(self.index.search(SearchQuery(versions=[2024]))),
            ['Arrow'])

    def test_type_and_parameter_filters_ignore_case(self):
        self.assertEqual(
            names(self.index.search(SearchQuery(type_name='w12x26'))),
            ['W Shapes', 'W Shapes - Copy'])
        self.assertEqual(
            names(self.index.search(SearchQuery(parameter_name='WIDTH'))),
            ['W Shapes'])

    def test_tag_filter(self):
        tags = {self.items[4].key: ['Typical'], self.items[5].key: ['typical']}

        result = self.index.search(SearchQuery(tags=['TYPICAL']),
                                   tags_for=tags.get)

        self.assertEqual(names(result), ['STEEL TAGS', 'TYP FOOTING DETAIL'])

    def test_favorites_only(self):
        favorites = set([self.items[2].key])

        result = self.index.search(SearchQuery(favorites_only=True),
                                   is_favorite=lambda key: key in favorites)

        self.assertEqual(names(result), ['C Shapes'])
        self.assertTrue(result.rows[0].favorite)

    def test_duplicates_only_uses_scanner_signals(self):
        duplicates = {W_SHAPES: DuplicateInfo(2, 1),
                      W_COPY.lower(): DuplicateInfo(2, 1),
                      C_SHAPES: DuplicateInfo(1, 1)}
        index = SearchIndex(self.items, duplicates)

        result = index.search(SearchQuery(duplicates_only=True))

        self.assertEqual(names(result), ['W Shapes', 'W Shapes - Copy'])
        self.assertEqual(result.rows[0].duplicate_label,
                         'Exact copy (2 paths)')

    def test_rows_without_duplicate_signals_have_an_empty_label(self):
        result = self.index.search(SearchQuery('arrow'))

        self.assertIsNone(result.rows[0].duplicate)
        self.assertEqual(result.rows[0].duplicate_label, '')


class FacetCountTests(unittest.TestCase):
    def setUp(self):
        self.index = SearchIndex(sample_items())

    def test_counts_without_filters(self):
        facets = self.index.search(SearchQuery()).facets

        self.assertEqual(facets[FACET_KIND], [
            (FAMILY, 4), (DRAFTING_VIEW, 1), (LEGEND, 1), (SCHEDULE, 1),
            (SHEET, 1)])
        self.assertEqual(facets[FACET_CATEGORY],
                         [('Detail Items', 1), ('Structural Framing', 3)])
        self.assertEqual(facets[FACET_VERSION], [(2026, 7), (2024, 1)])
        self.assertEqual(facets[FACET_TAG], [])
        self.assertEqual(len(facets[FACET_SOURCE]), 5)

    def test_a_facet_ignores_its_own_choice_but_applies_the_others(self):
        facets = self.index.search(SearchQuery(
            kinds=[FAMILY], categories=['Structural Framing'])).facets

        # Kind counts apply the category filter only.
        self.assertEqual(facets[FACET_KIND], [(FAMILY, 3)])
        # Category counts apply the kind filter only.
        self.assertEqual(facets[FACET_CATEGORY],
                         [('Detail Items', 1), ('Structural Framing', 3)])

    def test_counts_follow_the_text(self):
        facets = self.index.search(SearchQuery('steel')).facets

        self.assertEqual(facets[FACET_KIND], [(LEGEND, 1), (SHEET, 1)])

    def test_a_chosen_value_stays_listed_with_zero(self):
        facets = self.index.search(SearchQuery(
            'steel', kinds=[SCHEDULE])).facets

        self.assertIn((SCHEDULE, 0), facets[FACET_KIND])

    def test_tag_counts_ignore_case(self):
        items = sample_items()
        tags = {items[0].key: ['Steel'], items[1].key: ['STEEL'],
                items[2].key: ['Light']}

        facets = SearchIndex(items).search(
            SearchQuery(), tags_for=tags.get).facets

        self.assertEqual(facets[FACET_TAG], [('Light', 1), ('Steel', 2)])


class LimitTests(unittest.TestCase):
    def test_results_are_capped_and_report_the_total(self):
        items = [family(LIB + '\\Part {:03d}.rfa'.format(number),
                        'Detail Items') for number in range(30)]

        result = SearchIndex(items).search(SearchQuery('part', limit=10))

        self.assertEqual(len(result.rows), 10)
        self.assertEqual(result.total, 30)
        self.assertTrue(result.truncated)
        self.assertEqual(names(result)[0], 'Part 000')

    def test_facet_counts_cover_every_match_not_just_the_shown_rows(self):
        items = [family(LIB + '\\Part {:03d}.rfa'.format(number),
                        'Detail Items') for number in range(30)]

        result = SearchIndex(items).search(SearchQuery(limit=5))

        self.assertEqual(result.facets[FACET_KIND], [(FAMILY, 30)])

    def test_limit_must_be_positive(self):
        with self.assertRaises(ValueError):
            SearchQuery(limit=0)


class ScaleTests(unittest.TestCase):
    def test_a_library_sized_catalog_searches_quickly(self):
        import time
        items = []
        for number in range(1500):
            items.append(family(
                LIB + '\\Fam {:04d}.rfa'.format(number), 'Detail Items',
                ['Type {}'.format(index) for index in range(20)],
                {'Width': '{} in'.format(number)}))
        index = SearchIndex(items)

        started = time.time()
        result = index.search(SearchQuery('type 19 fam'))
        elapsed = time.time() - started

        self.assertEqual(result.total, 1500)
        self.assertLess(elapsed, 1.0)


if __name__ == '__main__':
    unittest.main()
