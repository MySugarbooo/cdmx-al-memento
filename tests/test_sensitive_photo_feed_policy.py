"""Política de portada: no mostrar noticias sensibles sin fotografía admisible."""
import unittest
import update_news as news


class SensitivePhotoFeedPolicyTests(unittest.TestCase):
    def test_sensitive_story_without_admissible_photo_is_not_in_public_feed(self):
        article = {
            "title": "Vinculan a proceso a hombre por violación contra su hija en Álvaro Obregón",
            "category": "Seguridad",
            "url": "https://example.org/noticia",
            "local_url": "/noticias/?id=prueba&mes=2026-12",
        }
        self.assertEqual(news.build_homepage_feed([article]), [])


if __name__ == "__main__":
    unittest.main()
