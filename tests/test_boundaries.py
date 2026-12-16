import unittest

from patchproof import candidates, mutate


class BoundaryTests(unittest.TestCase):
    def test_all_supported_operators(self):
        for old, new in [('>', '>='), ('>=', '>'), ('<', '<='), ('<=', '<')]:
            with self.subTest(old=old):
                code = f"value = amount {old} 500\n"
                [candidate] = candidates("", code)
                self.assertEqual(mutate(code, candidate), f"value = amount {new} 500\n")
                self.assertEqual(candidate.probe, "amount = 500")

    def test_unicode_ast_offsets(self):
        code = "ücret = sepet >= 500  # ş\n"
        [candidate] = candidates("", code)
        self.assertEqual(mutate(code, candidate), "ücret = sepet > 500  # ş\n")

    def test_other_conditions_and_same_text_not_modified(self):
        self.assertEqual(candidates("", 'text = "x >= 500"\n# x <= 3\na = 0 < x < 3\nb = x == 4\nc = x >= True\n'), [])

    def test_multiple_candidates_on_one_line(self):
        code = "flag = cost >= 500 and size < 20\n"
        first, second = candidates("", code)
        self.assertEqual(mutate(code, first), "flag = cost > 500 and size < 20\n")
        self.assertEqual(mutate(code, second), "flag = cost >= 500 and size <= 20\n")
