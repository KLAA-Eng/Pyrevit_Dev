from __future__ import print_function

import io
import json
import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB_DIR = os.path.join(PROJECT_ROOT, 'lib')
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)


from beam_rxn_checker.capacity import (  # noqa: E402
    ASD,
    CAPACITY_KIPS,
    CONNECTION_TYPES,
    DOUBLE_ANGLE,
    DOUBLE_COPE,
    DOUBLE_COPE_LONG,
    LRFD,
    METHODS,
    NO_COPE,
    SHEAR_TAB,
    SINGLE_ANGLE,
    SINGLE_COPE,
    SMALLER_GIRDER,
    W_SIZES,
    capacity_kips,
    passes,
    size_index,
)


COPES = (NO_COPE, SINGLE_COPE, DOUBLE_COPE, DOUBLE_COPE_LONG)

# Independent pins taken from the Dynamo v1.02.0 code blocks:
# (method, connection, cope) -> (W8, W18, W36) capacities in kips.
PINNED = {
    (LRFD, SHEAR_TAB, NO_COPE): (20, 82, 157),
    (LRFD, SHEAR_TAB, SINGLE_COPE): (18, 80, 157),
    (LRFD, SHEAR_TAB, DOUBLE_COPE): (8, 80, 157),
    (LRFD, SHEAR_TAB, DOUBLE_COPE_LONG): (8, 52, 148),
    (LRFD, SINGLE_ANGLE, NO_COPE): (15, 70, 164),
    (LRFD, SINGLE_ANGLE, SINGLE_COPE): (15, 70, 164),
    (LRFD, SINGLE_ANGLE, DOUBLE_COPE): (9, 70, 164),
    (LRFD, DOUBLE_ANGLE, NO_COPE): (29, 116, 357),
    (LRFD, DOUBLE_ANGLE, SINGLE_COPE): (18, 90, 357),
    (LRFD, DOUBLE_ANGLE, DOUBLE_COPE): (8, 81, 357),
    (ASD, SHEAR_TAB, NO_COPE): (13, 54, 109),
    (ASD, SHEAR_TAB, SINGLE_COPE): (12, 53, 105),
    (ASD, SHEAR_TAB, DOUBLE_COPE): (5, 53, 105),
    (ASD, SHEAR_TAB, DOUBLE_COPE_LONG): (5, 35, 99),
    (ASD, SINGLE_ANGLE, NO_COPE): (10, 47, 109),
    (ASD, SINGLE_ANGLE, SINGLE_COPE): (10, 47, 109),
    (ASD, SINGLE_ANGLE, DOUBLE_COPE): (5, 47, 109),
    (ASD, DOUBLE_ANGLE, NO_COPE): (19, 77, 238),
    (ASD, DOUBLE_ANGLE, SINGLE_COPE): (12, 59, 238),
    (ASD, DOUBLE_ANGLE, DOUBLE_COPE): (5, 53, 238),
}

# Full rows for the default Dynamo case (LRFD shear tab) and its ASD twin.
LRFD_TAB_SINGLE_COPE = (18, 21, 40, 42, 61, 80, 84, 84, 104, 123, 142, 157, 0, 0)
ASD_DOUBLE_ANGLE_NO_COPE = (19, 22, 35, 40, 58, 77, 105, 138, 166, 190, 214, 238, 0, 0)


class CapacityScheduleTests(unittest.TestCase):
    def test_schedule_shape_covers_every_case(self):
        self.assertEqual(14, len(W_SIZES))
        for method in METHODS:
            for connection in CONNECTION_TYPES:
                self.assertEqual(set(COPES), set(CAPACITY_KIPS[method][connection]))
                for cope in COPES:
                    self.assertEqual(14, len(CAPACITY_KIPS[method][connection][cope]))

    def test_pinned_values_match_dynamo_code_blocks(self):
        w8, w18, w36 = 0, W_SIZES.index('W18'), W_SIZES.index('W36')
        for (method, connection, cope), expected in PINNED.items():
            actual = tuple(capacity_kips(method, connection, cope, i) for i in (w8, w18, w36))
            self.assertEqual(expected, actual, (method, connection, cope))

    def test_full_rows_for_representative_cases(self):
        self.assertEqual(LRFD_TAB_SINGLE_COPE, CAPACITY_KIPS[LRFD][SHEAR_TAB][SINGLE_COPE])
        self.assertEqual(ASD_DOUBLE_ANGLE_NO_COPE, CAPACITY_KIPS[ASD][DOUBLE_ANGLE][NO_COPE])

    def test_w40_and_w44_have_no_typical_capacity(self):
        for method in METHODS:
            for connection in CONNECTION_TYPES:
                for cope in COPES:
                    row = CAPACITY_KIPS[method][connection][cope]
                    self.assertEqual((0, 0), row[12:], (method, connection, cope))
                    self.assertTrue(all(value > 0 for value in row[:12]))

    def test_lrfd_is_never_below_asd(self):
        for connection in CONNECTION_TYPES:
            for cope in COPES:
                for lrfd, asd in zip(CAPACITY_KIPS[LRFD][connection][cope],
                                     CAPACITY_KIPS[ASD][connection][cope]):
                    self.assertGreaterEqual(lrfd, asd)

    def test_smaller_girder_has_zero_capacity(self):
        self.assertEqual(0, capacity_kips(LRFD, DOUBLE_ANGLE, SMALLER_GIRDER, 4))
        with self.assertRaises(IndexError):
            capacity_kips(LRFD, DOUBLE_ANGLE, SMALLER_GIRDER, 14)

    def test_invalid_lookups_raise(self):
        with self.assertRaises(KeyError):
            capacity_kips('LSD', SHEAR_TAB, NO_COPE, 0)
        with self.assertRaises(IndexError):
            capacity_kips(LRFD, SHEAR_TAB, NO_COPE, 14)
        with self.assertRaises(IndexError):
            capacity_kips(LRFD, SHEAR_TAB, NO_COPE, None)

    def test_pass_requires_capacity_strictly_above_reaction(self):
        self.assertTrue(passes(42, 41.99))
        self.assertFalse(passes(42, 42))
        self.assertFalse(passes(0, 0))

    def test_size_index_uses_first_case_insensitive_prefix(self):
        self.assertEqual(0, size_index('W8X10'))
        self.assertEqual(1, size_index('w10x12'))
        self.assertEqual(3, size_index('W14X22'))
        self.assertEqual(13, size_index('W44X230'))
        self.assertIsNone(size_index('W6X9'))
        self.assertIsNone(size_index('HSS6X6X1/4'))
        self.assertIsNone(size_index(''))
        self.assertIsNone(size_index(None))


def _extract_dynamo_schedule(path):
    """Evaluate the graph's nested List Create table into a plain dict."""
    graph = json.load(io.open(path, encoding='utf-8-sig'))
    nodes = dict((node['Id'], node) for node in graph['Nodes'])
    output_owner = {}
    input_owner = {}
    for node in graph['Nodes']:
        for index, port in enumerate(node.get('Outputs', [])):
            output_owner[port['Id']] = (node['Id'], index)
        for index, port in enumerate(node.get('Inputs', [])):
            input_owner[port['Id']] = (node['Id'], index)
    feeds = {}
    for connector in graph['Connectors']:
        feeds[input_owner[connector['End']]] = output_owner[connector['Start']]

    def is_list(node_id, size):
        node = nodes[node_id]
        return 'CreateList' in node['ConcreteType'] and len(node['Inputs']) == size

    def evaluate(node_id, output_index):
        node = nodes[node_id]
        if 'CreateList' in node['ConcreteType']:
            return [evaluate(*feeds[(node_id, i)]) for i in range(len(node['Inputs']))]
        lines = [line.strip() for line in node['Code'].split(';') if line.strip()]
        return int(lines[output_index])

    roots = [node_id for node_id in nodes
             if is_list(node_id, 2) and all(
                 (node_id, i) in feeds and is_list(feeds[(node_id, i)][0], 3) for i in range(2))]
    if len(roots) != 1:
        raise AssertionError('Expected one capacity table, found {}'.format(len(roots)))
    return evaluate(roots[0], 0)


class DynamoSourceCrossCheckTests(unittest.TestCase):
    """Re-extract the schedule from source graphs when they are available.

    Set ``KLA_BEAM_RXN_DYN`` to one or more ``.dyn`` paths separated by
    ``os.pathsep``. The test is skipped otherwise because the graphs are not
    stored in this repository.
    """

    def test_schedule_matches_source_graphs(self):
        paths = [path for path in os.environ.get('KLA_BEAM_RXN_DYN', '').split(os.pathsep) if path]
        if not paths:
            self.skipTest('KLA_BEAM_RXN_DYN is not set')
        for path in paths:
            table = _extract_dynamo_schedule(path)
            for method_index, method in enumerate(METHODS):
                for connection_index, connection in enumerate(CONNECTION_TYPES):
                    rows = table[method_index][connection_index]
                    for cope in COPES:
                        self.assertEqual(list(CAPACITY_KIPS[method][connection][cope]),
                                         rows[cope], (path, method, connection, cope))
                    self.assertEqual([0] * 14, rows[SMALLER_GIRDER], path)


if __name__ == '__main__':
    unittest.main()
