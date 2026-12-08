"""Regression tests for the census checked across language implementations."""

import unittest

from tools.compare_languages import collect, expected_rows


def table(columns):
    result = []
    for (width, alphabet), dimension in expected_rows().items():
        fields = [width, alphabet]
        if columns == 4:
            fields.append(6 * 12 ** (width - 1))
        result.append(" ".join(map(str, [*fields, dimension])))
    return result


class CensusOutputTest(unittest.TestCase):
    def test_reordered_tables_from_both_executables(self):
        for columns in (3, 4):
            rows = "\r\n".join(reversed(table(columns))) + "\r\n"
            self.assertEqual(collect(rows, columns), expected_rows())

    def test_damage_mixed_into_an_otherwise_complete_table(self):
        for columns in (3, 4):
            rows = table(columns)
            for bad in ("diagnostic", "3 4 damaged", "", rows[0][:-1] + "x",
                        rows[0], rows[0].rsplit(" ", 1)[0]):
                with self.subTest(columns=columns, bad=bad), self.assertRaises(ValueError):
                    collect("\n".join([*rows[:2], bad, *rows[2:]]), columns)

    def test_reject_semantic_corruption(self):
        rows = table(4)
        for mutation in (rows[1:], ["9000000 2 1 1", *rows[1:]],
                         ["3 2 865 1", *rows[1:]], ["3 2 864 0", *rows[1:]]):
            with self.subTest(first=mutation[0]), self.assertRaises(ValueError):
                collect("\n".join(mutation), 4)
