"""Check transcript feasibility and fixed-budget certificates."""

import unittest

from catalog import feasible_rows, native_certificates


class CertificateTests(unittest.TestCase):

    def test_transcript_blanks_absent_replies_and_allowance(self):
        display = (("x", 1), ("y", 2), (None, 2))
        self.assertEqual(feasible_rows(display, [(0, "x"), (1, None)]), (0, 2))
        self.assertEqual(feasible_rows(display, [(0, "x"), (1, 1)]), (0,))
        self.assertEqual(feasible_rows(display, [(0, "x"), (1, 1)], allowance=1), (0, 2))
        self.assertEqual(feasible_rows(display, [(0, "x"), (1, 9)]), ())
        with self.assertRaises(ValueError):
            feasible_rows(display, [(0, "x"), (0, "x")])

    def test_budget_and_target_reply_availability(self):
        display = (("x", 1), ("y", 1), ("x", 2))
        self.assertEqual(native_certificates(display, display, 0), (False, False, False))
        self.assertEqual(native_certificates(display, display, 1), (False, True, True))
        self.assertEqual(native_certificates(display, display, 2), (True, True, True))
        replies = ((None, 1), *display[1:])
        self.assertEqual(native_certificates(display, replies, 2), (False, True, True))

    def test_row_erasure_preserves_target_identity_and_replies(self):
        display = (("x", 1), ("y", 1), ("x", 2))
        for bits in range(8):
            with self.subTest(bits=bits):
                masked = tuple((None, None) if bits & (1 << i) else row
                               for i, row in enumerate(display))
                expected = tuple(bits in (0, 1 << i) for i in range(3))
                self.assertEqual(native_certificates(masked, display, 2), expected)

    def test_fixed_set_substitution_guarantee(self):
        display = (("a", "a", "a"), ("b", "b", "b"))
        self.assertEqual(native_certificates(display, display, 2, substitutions=1), (False, False))
        self.assertEqual(native_certificates(display, display, 3, substitutions=1), (True, True))
        self.assertEqual(feasible_rows(display, [(0, "b"), (1, "a"), (2, "a")], 1), (0,))
        with self.assertRaises(ValueError):
            native_certificates(display, tuple(reversed(display)), 3)


if __name__ == "__main__":
    unittest.main()
