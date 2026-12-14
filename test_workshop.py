import unittest
from workshop import review


class Workshop(unittest.TestCase):
    def test_reasoning(self):
        answers = "match difference time scope source pid+time".split()
        self.assertEqual(review(answers, "tr")["score"], 6)
        answers[-1] = "time+difference"
        case = review(answers, "en")["cases"][-1]
        self.assertEqual(case["missed"], ["pid"])
        self.assertEqual(case["extra"], ["difference"])

    def test_invalid(self):
        for choices in [[], ["other"]*6]:
            with self.assertRaises(ValueError):
                review(choices, "tr")
