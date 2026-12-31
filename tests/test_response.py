import unittest

from examples.voltage import response_uv


class ResponseTests(unittest.TestCase):
    def test_spike_does_not_dominate_response(self):
        self.assertEqual(response_uv(baseline=[2, 4, 6], stimulus=[7, 8, 500]), 4)

    def test_signed_response_with_even_window(self):
        self.assertEqual(response_uv(baseline=[2, 4], stimulus=[-1, 1]), -3)

    def test_no_imputation(self):
        for window in ([], [float("inf")], [1, float("nan")]):
            with self.subTest(window=window), self.assertRaises(ValueError):
                response_uv(baseline=window, stimulus=[0])
