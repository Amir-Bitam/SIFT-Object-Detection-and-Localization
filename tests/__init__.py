"""Les exercices non commencés sont signalés séparément des erreurs réelles."""
import unittest


class Exercice(unittest.TestCase):
    def _callTestMethod(self, method):
        try:
            method()
        except NotImplementedError as e:
            self.skipTest(str(e))
