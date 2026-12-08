"""Regression tests for the typed scientific JSON receipts."""

import unittest

from task import load_exact_receipt


class ReceiptTests(unittest.TestCase):
    def test_types_and_large_decimal_precision(self):
        for left, right in (
            ('{"nested":[true]}', '{"nested":[1]}'),
            ('{"nested":[false]}', '{"nested":[0]}'),
            ("[1]", "[1.0]"),
            ("9007199254740992.0", "9007199254740993.0"),
            ('["integer","1"]', "1"),
        ):
            with self.subTest(left=left, right=right):
                self.assertNotEqual(load_exact_receipt(left), load_exact_receipt(right))

    def test_reject_ambiguous_objects_and_nonfinite_constants(self):
        for text in ('{"x":{"a":1,"a":1}}', "NaN", "Infinity", "-Infinity"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                load_exact_receipt(text)

    def test_key_order_whitespace_and_equivalent_decimals(self):
        left = ' { "a": [1, 2.00], "b": null } '
        right = '{"b":null,"a":[1,2e0]}'
        self.assertEqual(load_exact_receipt(left), load_exact_receipt(right))
        self.assertNotEqual(load_exact_receipt("[1]"), load_exact_receipt("[2]"))
