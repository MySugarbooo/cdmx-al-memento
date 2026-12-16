"""Regresión de clasificación editorial para titulares presupuestarios."""
import unittest

from update_news import category_by_headline


class BudgetCategoryTests(unittest.TestCase):
    def test_budget_headlines_are_government_even_when_security_is_a_spending_area(self):
        headlines = [
            "¿A dónde irá el dinero de CDMX en 2027? Movilidad, seguridad y cuidados encabezan el gasto",
            "Avalan Presupuesto 2027 en CDMX: van 53 mil 417 millones de pesos para seguridad y 18 mil millones para agua",
            "Presupuesto de CDMX 2027: Congreso aprueba 325 mil 920 millones de pesos",
        ]
        for headline in headlines:
            with self.subTest(headline=headline):
                self.assertEqual(category_by_headline(headline, "Seguridad", "Medio"), "Gobierno")

    def test_security_incident_remains_security(self):
        self.assertEqual(
            category_by_headline("Detienen a presunto responsable de un homicidio en CDMX", "CDMX"),
            "Seguridad",
        )


if __name__ == "__main__":
    unittest.main()
