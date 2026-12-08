import unittest
from update_news import category_by_headline
from scripts.notas_locales import _photo_score

class FeedRegressionTests(unittest.TestCase):
    def test_tlalpan_public_spaces_not_metro(self):
        title = "LLEGA A TLALPAN MÁS SALUD Y ESPACIOS PÚBLICOS, UTOPÍAS Y TRANSPORTE"
        self.assertEqual(category_by_headline(title, "Metro", "CDMX"), "Gobierno")
    def test_air_alert_not_cultura(self):
        title = "Activan de nuevo alerta ambiental por ozono en Ciudad de México y su zona metropolitana"
        self.assertEqual(category_by_headline(title, "Cultura", "Aristegui Noticias"), "Medio Ambiente")
    def test_incongruent_photos_are_rejected(self):
        self.assertLess(_photo_score({"title":"Captan Riña entre Comerciantes y Policía en Calles del Centro de CDMX"}, {"topic":"Graduación de la Policía de la Ciudad de México"}), 0)
        self.assertLess(_photo_score({"title":"Activan de nuevo alerta ambiental por ozono en Ciudad de México"}, {"topic":"Catedral Metropolitana y Sagrario, Ciudad de México"}), 0)
        self.assertLess(_photo_score({"title":"LLEGA A TLALPAN MÁS SALUD Y ESPACIOS PÚBLICOS, UTOPÍAS Y TRANSPORTE"}, {"topic":"Animales Bosque de Tlalpan 09"}), 0)
        self.assertLess(_photo_score({"title":"Captan Riña entre Comerciantes y Policía en Calles del Centro de CDMX"}, {"topic":"Graduación de la Policía de la Ciudad de México -i---i- (36372132204)"}), 0)

if __name__ == "__main__":
    unittest.main()
