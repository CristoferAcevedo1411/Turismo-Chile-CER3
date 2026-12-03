from django.test import SimpleTestCase

from .templatetags.formato import clp


class FormatoClpTests(SimpleTestCase):
    def test_separa_miles_con_punto(self):
        self.assertEqual(clp(35000), "35.000")
        self.assertEqual(clp(1250000), "1.250.000")

    def test_numero_chico_queda_igual(self):
        self.assertEqual(clp(900), "900")
