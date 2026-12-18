"""Garantiza noticias leíbles aquí, fotografías únicas y atribución responsable."""
import json
import unittest
from pathlib import Path
from scripts.notas_locales import assign_photos, local_link, summarize, is_sensitive_media, RADIO_FORMULA_CASA_ECOLOGICA_SOURCE_URL, INFOBAE_MARIA_LEON_CONCERT_SOURCE_URL, AICM_FLIGHT_SUSPENSION_SOURCE_URL, LA_RAZON_GARBAGE_ZOCALO_SOURCE_URL, INFOBAE_GARBAGE_ZOCALO_SOURCE_URL
from scripts.notas_locales import AEROMEXICO_MONTEGO_BAY_ROUTE_SOURCE_URL
from scripts.build_article_seo import article_id, render
from update_news import clear_sensitive_context_photos, category_by_headline, standardize, photo_needs_refresh, CAPITAL_CDMX_CARE_BUDGET_SOURCE_URL, prioritize_photo_refresh, build_homepage_feed, archive_record_key, dedupe_homepage_events, INFOBAE_AIR_QUALITY_20261115_SOURCE_URL, BILLBOARD_KAROL_G_CDMX_SOURCE_URL, ELCONGRESISTA_BUEN_FIN_CDMX_SOURCE_URL, TV_AZTECA_HOY_NO_CIRCULA_20261116_SOURCE_URL, DIARIO_MORELOS_MEXICO_ACAPULCO_TRAFFIC_SOURCE_URL, DEBATE_RUTA_MAIZ_SOURCE_URL

ROOT=Path(__file__).resolve().parents[1]

class LocalNewsTests(unittest.TestCase):
    def test_esto_49ers_fans_story_corrects_source_summary_and_representative_photo(self):
        result = standardize({
            "title": "“Son nuestros chavos por siempre”: Afición de los 49ers en CDMX hablan de los Cowboys y los compara con Cruz Azul",
            "url": "https://news.google.com/rss/articles/esto-49ers-fans-20261115",
            "source": "El Sol de México",
            # El RSS entrega la fecha de publicación UTC, no el campo date.
            "published_at": "2026-11-16T02:32:46Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "ESTO")
        self.assertEqual(result["source_url"], "https://oem.com.mx/esto/futbol-americano/aficionados-de-san-francisco-49ers-en-cdmx-hablan-de-la-rivalidad-contra-dallas-cowboys-33151840")
        self.assertIn("21 triunfos y 19 derrotas", result["brief"]["lead"])
        self.assertIn("ESTO", result["brief"]["method"])
        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_futbol_americano_nfl")
        self.assertEqual(result["photo"]["author"], "Torsten Bolten, AFpix.de")
        self.assertEqual(result["photo"]["license"], "CC BY-SA 3.0")
        article_html = render(result, article_id(result))
        self.assertIn('href="https://oem.com.mx/esto/futbol-americano/aficionados-de-san-francisco-49ers-en-cdmx-hablan-de-la-rivalidad-contra-dallas-cowboys-33151840"', article_html)
        self.assertIn("Ver fuente original", article_html)

    def test_la_prensa_financial_inclusion_story_corrects_google_news_source_and_links_original(self):
        source_url = "https://oem.com.mx/la-prensa/finanzas/cuatro-alcaldias-concentran-77-4-por-ciento-del-valor-economico-de-cdmx-33177847"
        result = standardize({
            "title": "Cuatro alcaldías concentran 77.4 por ciento del valor económico de CDMX - La Prensa",
            "url": "https://news.google.com/rss/articles/la-prensa-financial-inclusion-20261117?oc=5",
            "source": "El Sol de México",
            "date": "2026-11-17",
            "published_at": "2026-11-17T19:14:55Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "La Prensa")
        self.assertEqual(result["source_url"], source_url)
        self.assertIn("77.4%", result["brief"]["lead"])
        self.assertIn("Miguel Hidalgo", result["brief"]["lead"])
        self.assertIn("Milpa Alta", result["brief"]["lead"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertIn("Fuente: La Prensa", page)
        self.assertNotIn("Fuente: El Sol de México", page)

    def test_la_prensa_nancy_nunez_budget_story_corrects_source_link_and_summary(self):
        source_url = "https://oem.com.mx/la-prensa/metropoli/nancy-nunez-pide-casi-3-mil-millones-de-pesos-para-azcapotzalco-en-2027-33182113"
        rss_url = "https://news.google.com/rss/articles/nancy-nunez-azcapotzalco-budget-20261117?oc=5"
        result = standardize({
            "title": "Nancy Núñez pide casi 3 mil millones de pesos para Azcapotzalco en 2027",
            "url": rss_url,
            "source": "El Sol de México",
            "date": "2026-11-17",
            "published_at": "2026-11-17T23:37:30Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "La Prensa")
        self.assertEqual(result["source_url"], source_url)
        self.assertIn("2,957.88 millones", result["brief"]["lead"])
        self.assertIn("24%", result["brief"]["lead"])
        self.assertIn("2,648.84 millones", result["brief"]["context"])
        self.assertIn("no una asignación aprobada", result["brief"]["pending"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertIn("Fuente: La Prensa", page)
        self.assertNotIn("Fuente: El Sol de México", page)
        self.assertNotIn(rss_url, page)

    def test_reportur_cdmx_yucatan_tourism_uses_verified_summary_direct_source_and_hotel_context_photo(self):
        source_url = "https://www.reportur.com/agencias/2026/11/18/cdmx-y-yucatan-mejoraran-su-imagen-y-diversificaran-mercados/"
        result = standardize({
            "title": "CDMX y Yucatán mejorarán su imagen y diversificarán mercados",
            "url": "https://news.google.com/rss/articles/reportur-cdmx-yucatan-tourism-20261118?oc=5",
            "source": "REPORTUR.com",
            "date": "2026-11-18",
            "published_at": "2026-11-18T09:19:24Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], source_url)
        self.assertIn("carta de intención", result["brief"]["lead"])
        self.assertIn("Darío Flota", result["brief"]["lead"])
        self.assertIn("Jennie Shrem", result["brief"]["lead"])
        self.assertIn("principal mercado emisor", result["brief"]["context"])
        self.assertIn("no informa un presupuesto asignado", result["brief"]["pending"])
        self.assertIn("Guadalajara, Jalisco", result["location"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_hotel_corporativo_cdmx")
        self.assertEqual(result["photo"]["author"], "Jeff Reuben")
        self.assertEqual(result["photo"]["license"], "CC BY-SA 4.0")
        self.assertIn("no del acuerdo CDMX-Yucatán", result["photo"]["topic"])
        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertIn("Ver fuente original", page)
        self.assertIn("Jeff Reuben", page)

    def test_capital_cdmx_magdalena_sports_parade_uses_original_source_and_confirmed_route(self):
        source_url = "https://capital-cdmx.org/mas-de-1500-deportistas-participan-en-desfile-por-la-revolucion-mexicana-en-magdalena-contreras/"
        result = standardize({
            "title": "Más de 1,500 deportistas participan en desfile por la Revolución Mexicana en Magdalena Contreras",
            "url": "https://news.google.com/rss/articles/capital-cdmx-sports-parade-20261117?oc=5",
            "source": "Capital CDMX",
            "date": "2026-11-17",
            "published_at": "2026-11-17T18:47:39Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], source_url)
        self.assertEqual(result["borough"], "La Magdalena Contreras")
        self.assertIn("Campo Contreras", result["location"])
        self.assertIn("Deportivo 1° de Mayo", result["location"])
        self.assertIn("7:30", result["brief"]["lead"])
        self.assertIn("16 disciplinas", result["brief"]["lead"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn(source_url, page)

    def test_maya_security_meeting_uses_tecámac_location_summary_and_direct_source(self):
        source_url = "https://mayacomunicacion.com.mx/cdmx-se-suma-al-frente-interestatal-de-seguridad-del-centro-del-pais/"
        rss_url = "https://news.google.com/rss/articles/maya-security-meeting-20261116?oc=5"
        result = standardize({
            "title": "CDMX se suma al frente interestatal de seguridad del centro del país",
            "url": rss_url,
            "source": "Maya Comunicación",
            "date": "2026-11-16",
            "published_at": "2026-11-17T02:00:00Z",
            "category": "Seguridad",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], source_url)
        self.assertEqual(result["category"], "Seguridad")
        self.assertEqual(result["borough"], "")
        self.assertIn("Tecámac, Estado de México", result["location"])
        self.assertIn("Tecámac, Estado de México", result["brief"]["lead"])
        self.assertIn("ocho entidades", result["brief"]["context"])
        self.assertIn("Pablo Vázquez", result["brief"]["context"])
        self.assertIn("acuerdos específicos", result["brief"]["pending"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertNotIn(rss_url, page)

    def test_infobae_laura_zapata_thalia_uses_direct_source_summary_and_relevant_archival_photo(self):
        source_url = "https://www.infobae.com/mexico/2026/11/17/laura-zapata-defiende-a-thalia-tras-criticas-por-cantar-con-karol-g-en-cdmx/"
        rss_url = "https://news.google.com/rss/articles/laura-zapata-thalia-20261117"
        result = standardize({
            "title": "Laura Zapata defiende a Thalía tras críticas por cantar con Karol G en CDMX",
            "url": rss_url,
            "source": "Infobae",
            "date": "2026-11-17",
            "published_at": "2026-11-17T13:01:00Z",
            "category": "Cultura",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], source_url)
        self.assertEqual(result["category"], "Cultura")
        self.assertEqual(result["borough"], "Iztacalco")
        self.assertIn("Estadio GNP Seguros", result["location"])
        self.assertIn("tres canciones", result["brief"]["lead"])
        self.assertIn("65,000", result["brief"]["context"])
        self.assertIn("no documenta el concierto de CDMX", result["brief"]["method"])

        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_thalia_vina_1997")
        self.assertEqual(result["photo"]["author"], "Festival Viña del mar")
        self.assertEqual(result["photo"]["license"], "CC BY 3.0")
        self.assertEqual(result["photo"]["licenseUrl"], "https://creativecommons.org/licenses/by/3.0/")
        self.assertTrue(result["photo"]["url"].startswith("https://upload.wikimedia.org/wikipedia/commons/"))
        self.assertIn("retrato de archivo", result["photo"]["topic"])

        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertIn("Festival Viña del mar", page)
        self.assertIn("CC BY 3.0", page)
        self.assertNotIn(rss_url, page)

    def test_voxpopuli_belinda_story_uses_direct_source_summary_and_belinda_archival_photo(self):
        source_url = "https://voxpopulinoticias.com.mx/2026/11/belinda-recuerda-su-infancia-tras-cantar-con-karol-g-en-cdmx/"
        rss_url = "https://news.google.com/rss/articles/belinda-karol-g-20261117?oc=5"
        result = standardize({
            "title": "Belinda recuerda su infancia tras cantar con Karol G en CDMX",
            "url": rss_url,
            "source": "Vox Populi",
            "date": "2026-11-17",
            "published_at": "2026-11-17T13:48:14Z",
            "category": "Cultura",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], source_url)
        self.assertEqual(result["category"], "Cultura")
        self.assertEqual(result["borough"], "")
        self.assertIn("Estadio GNP Seguros", result["location"])
        self.assertIn("trencita", result["brief"]["lead"])
        self.assertIn("segunda noche", result["brief"]["context"])
        self.assertIn("Bella Traición", result["brief"]["context"])
        self.assertIn("Luz Sin Gravedad", result["brief"]["context"])
        self.assertIn("no aporta una cifra de asistencia", result["brief"]["pending"])
        self.assertIn("foto de archivo", result["brief"]["method"])
        self.assertEqual(result["description"], result["brief"]["lead"])

        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_belinda_2021")
        self.assertEqual(result["photo"]["author"], "Axioma Films")
        self.assertEqual(result["photo"]["license"], "CC BY-SA 3.0")
        self.assertEqual(result["photo"]["licenseUrl"], "https://creativecommons.org/licenses/by-sa/3.0/")
        self.assertIn("retrato de archivo", result["photo"]["topic"])
        self.assertNotIn("Karol G", result["photo"]["topic"])
        self.assertNotIn("concierto", result["photo"]["topic"].casefold())

        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertIn("Ver fuente original", page)
        self.assertIn("Axioma Films", page)
        self.assertIn("CC BY-SA 3.0", page)
        self.assertNotIn(rss_url, page)

    def test_infobae_karol_g_health_rumor_is_neutralized_and_linked_directly(self):
        source_url = "https://www.infobae.com/mexico/2026/11/16/que-le-paso-a-karol-g-filtran-la-supuesta-enfermedad-que-la-habria-obligado-a-posponer-su-concierto-en-la-cdmx/"
        result = standardize({
            "title": "Qué le pasó a Karol G: filtran la supuesta enfermedad que la habría obligado a posponer su concierto en la CDMX",
            "url": "https://news.google.com/rss/articles/karol-g-health-rumor-20261115",
            "source": "Infobae",
            "date": "2026-11-15",
            "published_at": "2026-11-16T03:26:00Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["title"], "Karol G reprograma su concierto en CDMX por motivos de salud; será el 17 de noviembre")
        self.assertEqual(result["source_url"], source_url)
        self.assertEqual(result["category"], "Cultura")
        self.assertIn("OCESA y ENSO", result["brief"]["lead"])
        self.assertIn("no identifica un diagnóstico", result["brief"]["lead"])
        self.assertIn("no está confirmada", result["brief"]["pending"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertNotIn(result["url"], page)

    def test_infobae_karol_g_rss_cancel_headline_uses_original_source_and_foro_sol_photo(self):
        source_url = "https://www.infobae.com/mexico/2026/11/15/karol-g-en-cdmx-reprograma-su-concierto-de-hoy-domingo-15-de-noviembre-por-motivos-de-salud/"
        rss_url = "https://news.google.com/rss/articles/karol-g-cancelled-20261115?oc=5"
        result = standardize({
            "title": "Karol G cancela concierto en CDMX hoy: qué le pasó, reembolso y boletos para la nueva fecha en el Estadio GNP",
            "url": rss_url,
            "source": "Infobae",
            "date": "2026-11-15",
            "published_at": "2026-11-16T00:39:04Z",
            "category": "Cultura",
            "photo": {
                "id": "contexto_concierto_palacio_deportes_2009",
                "kind": "representativa",
                "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fd/PalaciodelosDeportes_Concierto.jpg/960px-PalaciodelosDeportes_Concierto.jpg",
                "category": "Cultura",
                "topic": "Concierto de Kings of Leon en el Palacio de los Deportes, CDMX (octubre de 2009); foto de archivo representativa, no documenta eventos de la noticia.",
                "keywords": ["concierto", "música en vivo", "Palacio de los Deportes", "Ciudad de México", "escenario", "público"],
                "author": "ProtoplasmaKid",
                "license": "CC BY-SA 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
                "source": "https://commons.wikimedia.org/wiki/File:PalaciodelosDeportes_Concierto.jpg",
            },
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["title"], "Karol G reprograma su concierto en CDMX por motivos de salud; será el 17 de noviembre")
        self.assertEqual(result["source_url"], source_url)
        self.assertEqual(result["category"], "Cultura")
        self.assertIn("OCESA y ENSO", result["brief"]["lead"])
        self.assertIn("no identifica un diagnóstico", result["brief"]["lead"])
        self.assertIn("no divulga un diagnóstico", result["brief"]["pending"])
        self.assertNotIn("influenza", result["brief"]["pending"].lower())
        self.assertEqual(result["description"], result["brief"]["lead"])
        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_concierto_foro_sol_2023")
        self.assertEqual(result["photo"]["author"], "Nanahuatl")
        self.assertEqual(result["photo"]["license"], "CC BY-SA 4.0")
        page = render(result, article_id(result))
        self.assertIn(source_url, page)
        self.assertNotIn(rss_url, page)

    def test_infobae_air_quality_uses_time_scoped_summary_direct_source_and_imeca_photo(self):
        result = standardize({
            "title": "Así está la calidad del aire de la CDMX y Edomex este 15 de noviembre",
            "url": "https://news.google.com/rss/articles/infobae-air-quality-20261115?oc=5",
            "source": "Infobae",
            "date": "2026-11-15",
            "published_at": "2026-11-15T21:30:00Z",
            "category": "Medio Ambiente",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], INFOBAE_AIR_QUALITY_20261115_SOURCE_URL)
        self.assertIn("15:00", result["brief"]["lead"])
        self.assertIn("Mala", result["brief"]["lead"])
        self.assertIn("Alto", result["brief"]["lead"])
        self.assertIn("16 estaciones", result["brief"]["lead"])
        self.assertIn("13 del Edomex", result["brief"]["lead"])
        self.assertIn("no una medición vigente", result["brief"]["pending"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_imeca_calidad_aire_cdmx")
        self.assertEqual(result["photo"]["author"], "(WT-en) Fabz at English Wikivoyage")
        self.assertEqual(result["photo"]["license"], "CC BY-SA 1.0")
        page = render(result, article_id(result))
        self.assertIn(INFOBAE_AIR_QUALITY_20261115_SOURCE_URL, page)
        self.assertNotIn(result["url"], page)

    def test_billboard_karol_g_story_uses_direct_source_neutral_summary_and_same_venue_context_photo(self):
        result = standardize({
            "title": "Karol G posterga tercer concierto en Ciudad de México ‘por motivos de salud’: Aquí la nueva fecha",
            "url": "https://news.google.com/rss/articles/karol-g-billboard-20261115?oc=5",
            "source": "Billboard",
            "date": "2026-11-15",
            "published_at": "2026-11-16T02:48:17Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], BILLBOARD_KAROL_G_CDMX_SOURCE_URL)
        self.assertEqual(result["category"], "Cultura")
        self.assertIn("OCESA", result["brief"]["lead"])
        self.assertIn("17 de noviembre", result["brief"]["lead"])
        self.assertIn("no especificó un diagnóstico", result["brief"]["lead"])
        self.assertIn("Ticketmaster", result["brief"]["context"])
        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_concierto_foro_sol_2023")
        self.assertEqual(result["photo"]["author"], "Nanahuatl")
        self.assertEqual(result["photo"]["license"], "CC BY-SA 4.0")
        page = render(result, article_id(result))
        self.assertIn(BILLBOARD_KAROL_G_CDMX_SOURCE_URL, page)
        self.assertNotIn(result["url"], page)

    def test_elcongresista_buen_fin_story_flags_wrong_authority_and_uses_zocalo_context_photo(self):
        result = standardize({
            "title": "Gobierno de la CDMX asegura movilidad fluida durante El Buen Fin",
            "url": "https://news.google.com/rss/articles/elcongresista-buen-fin-20261115?oc=5",
            "source": "El Congresista",
            "date": "2026-11-15",
            "published_at": "2026-11-16T04:49:00Z",
            "category": "Gobierno",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], ELCONGRESISTA_BUEN_FIN_CDMX_SOURCE_URL)
        self.assertIn("Pepe Chedraui", result["brief"]["lead"])
        self.assertIn("Clara Brugada", result["brief"]["lead"])
        self.assertIn("Puebla", result["brief"]["lead"])
        self.assertIn("asistencia de IA", result["brief"]["context"])
        self.assertIn("https://jefadegobierno.cdmx.gob.mx/", result["brief"]["method"])
        self.assertIn("https://pueblacapital.gob.mx/noticias/capital-imparable/encabeza-pepe-chedraui-encendido-por-fiestas-patrias", result["brief"]["method"])
        self.assertIn("No se confirma el despliegue", result["brief"]["pending"])
        self.assertEqual(result["borough"], "Cuauhtémoc")
        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "commons_149171771")
        self.assertEqual(result["photo"]["author"], "ProtoplasmaKid")
        self.assertEqual(result["photo"]["license"], "CC BY-SA 4.0")
        page = render(result, article_id(result))
        self.assertIn(ELCONGRESISTA_BUEN_FIN_CDMX_SOURCE_URL, page)
        self.assertNotIn(result["url"], page)

    def test_tvazteca_hoy_no_circula_story_uses_specific_summary_source_and_traffic_photo(self):
        result = standardize({
            "title": "¿Sales de paseo por el puente? Checa si tu automóvil puede circular en CDMX y Edomex",
            "url": "https://news.google.com/rss/articles/tvazteca-hoy-no-circula-20261116?oc=5",
            "source": "TV Azteca",
            "date": "2026-11-15",
            "published_at": "2026-11-16T01:45:24Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], TV_AZTECA_HOY_NO_CIRCULA_20261116_SOURCE_URL)
        self.assertEqual(result["category"], "Movilidad")
        self.assertIn("16 de noviembre de 2026", result["brief"]["lead"])
        self.assertIn("engomado amarillo", result["brief"]["lead"])
        self.assertIn("5 o 6", result["brief"]["lead"])
        self.assertIn("holograma 1 o 2", result["brief"]["lead"])
        self.assertIn("05:00 a 22:00", result["brief"]["lead"])
        self.assertIn("18 municipios", result["brief"]["lead"])
        assign_photos([result])
        self.assertEqual(result["photo"]["id"], "contexto_trafico_eje_central")
        self.assertEqual(result["photo"]["author"], "Sergio Estrada Flores")
        self.assertEqual(result["photo"]["license"], "CC BY 4.0")
        page = render(result, article_id(result))
        self.assertIn(TV_AZTECA_HOY_NO_CIRCULA_20261116_SOURCE_URL, page)
        self.assertNotIn(result["url"], page)

    def make(self,i,category):
        return {"title":f"El Metro de CDMX reporta avance de la línea {i} de transporte",
                "url":"https://news.google.com/rss/articles/sample"+str(i),
                "source":"Periódico de prueba","date":"2026-10-13",
                "category":category,"borough":""}

    def test_la_razon_garbage_uses_direct_source_and_cuauhtemoc_location(self):
        result = standardize({
            "title": "Asisten más de 90 mil personas a concierto de Garbage en el Zócalo de la CDMX",
            "url": "https://news.google.com/rss/articles/la-razon-garbage?oc=5",
            "source": "La Razón de México",
            "date": "2026-11-15",
            "published_at": "2026-11-15T06:19:54Z",
            "category": "Cultura",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["borough"], "Cuauhtémoc")
        self.assertEqual(
            result["location"],
            "Zócalo (Plaza de la Constitución), alcaldía Cuauhtémoc, Ciudad de México",
        )
        self.assertEqual(result["source_url"], LA_RAZON_GARBAGE_ZOCALO_SOURCE_URL)
        self.assertIn("más de 90 mil personas", result["brief"]["lead"])
        self.assertIn("Paulina Villarreal", result["brief"]["context"])
        self.assertIn("SEDEMA", result["brief"]["method"])

    def test_news_schedule_runs_are_queued_separately_from_pull_requests(self):
        workflow = (ROOT / ".github" / "workflows" / "news.yml").read_text(encoding="utf-8")
        self.assertIn(
            "group: noticias-cdmx-al-memento-${{ github.event_name == 'pull_request' && github.head_ref || 'main' }}",
            workflow,
        )
        self.assertIn("  queue: max\n  cancel-in-progress: false", workflow)

    def test_codigoqro_ignacio_detention_separates_crime_and_arrest_locations(self):
        article = {
            "title": 'Detienen en Querétaro a Ignacio "N", prófugo por abuso sexual en CDMX',
            "url": "https://news.google.com/rss/articles/codigoqro-ignacio-detention-20261114",
            "source": "CódigoQro",
            "date": "2026-11-14",
            "published_at": "2026-11-14T18:53:00Z",
            "category": "Seguridad",
            "borough": "",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["borough"], "Cuauhtémoc")
        self.assertEqual(
            result["location"],
            "Cuauhtémoc, Ciudad de México (hechos investigados en 2016); "
            "detención en Querétaro, Querétaro",
        )
        self.assertIn("1 de noviembre de 2016", result["brief"]["lead"])
        self.assertIn("capital queretana", result["brief"]["lead"])
        self.assertIn("El Queretano", result["brief"]["method"])
        self.assertIn("https://elqueretano.info/subterraneo/detienen-en-queretaro-a-hombre-acusado-de-abuso-sexual-en-cdmx/", result["brief"]["method"])
        self.assertIn("no permite afirmar culpabilidad", result["brief"]["pending"])
        self.assertTrue(is_sensitive_media(result))
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertIn("Sin fotografía verificada del hecho", rendered)

    def test_huixtla_migrant_caravan_is_external_and_rejects_wheelchair_basketball_photo(self):
        article = {
            "title": "Caravana migrante ‘Dios con nosotros’ llega a Huixtla: Más de 500 personas avanzan por Chiapas rumbo a CDMX",
            "url": "https://news.google.com/rss/articles/migrant-huixtla-regression",
            "source": "El Financiero",
            "date": "2026-11-12",
            "published_at": "2026-11-12T21:20:44Z",
            "category": "CDMX",
            "borough": "",
            "photo": {
                "id": "contexto_baloncesto_silla_ruedas",
                "kind": "representativa",
                "url": "https://upload.wikimedia.org/wikipedia/commons/e/e0/2010_World_Wheelchair_Basketball_Championship_Mexico_and_UK.jpg",
                "category": "CDMX",
                "topic": "Partido de baloncesto en silla de ruedas entre México y Gran Bretaña; Campeonato Mundial 2010, Birmingham, Reino Unido",
                "keywords": ["deporte adaptado", "baloncesto en silla de ruedas", "México"],
                "author": "2010 World Wheelchair Basketball Championship",
                "license": "CC BY 2.0",
                "licenseUrl": "https://creativecommons.org/licenses/by/2.0/",
                "source": "https://commons.wikimedia.org/wiki/File:2010_World_Wheelchair_Basketball_Championship_Mexico_and_UK.jpg",
            },
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["location"], "Huixtla, Chiapas (fuera de CDMX)")
        self.assertEqual(result["borough"], "")
        self.assertEqual(result["category"], "CDMX")
        self.assertIn("Huixtla, Chiapas", result["brief"]["lead"])
        self.assertIn("destino del recorrido", result["brief"]["lead"])
        self.assertIn("fuera de CDMX", result["brief"]["context"])
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertNotIn('<figure class="article-photo">', rendered)

    def test_el_morenito_fatal_trailer_crash_is_mobility_and_has_no_context_photo(self):
        article = {
            "title": "\"El Morenito\" muere tras ser arrastrado varios metros por un tráiler, en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/el-morenito-trailer-regression",
            "source": "El Gráfico",
            "date": "2026-11-12",
            "published_at": "2026-11-12T15:24:00Z",
            "category": "CDMX",
            "borough": "Venustiano Carranza",
            "photo": {
                "id": "commons_old_cdmx_streets",
                "kind": "representativa",
                "url": "/assets/fotos/archivo_cdmx_001.jpg",
                "category": "CDMX",
                "topic": "Ciudad de México, calles y plazas 1986 07",
                "author": "Autor de prueba",
                "license": "CC BY-SA 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Ciudad_de_Mexico_calles_y_plazas.jpg",
            },
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Movilidad")
        self.assertEqual(result["borough"], "Venustiano Carranza")
        self.assertTrue(is_sensitive_media(result))
        self.assertIn("avenida del Taller", result["brief"]["lead"])
        self.assertIn("Lorenzo Boturini", result["brief"]["lead"])
        self.assertEqual(
            result["source_url"],
            "https://www.elgrafico.mx/la-roja/2026/11/12/el-morenito-muere-tras-ser-arrastrado-varios-metros-por-un-trailer-en-venustiano-carranza/?outputType=amp",
        )
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertIn("Sin fotografía verificada del hecho", rendered)
        self.assertNotIn('<figure class="article-photo">', rendered)

    def test_security_mobility_and_intercity_train_categories_are_specific(self):
        cases = (
            ("Caen tres secuestradores en la alcaldía Venustiano Carranza", "CDMX", "Seguridad"),
            ("Policías de la CDMX rescataron a un hombre secuestrado en La Merced", "Metro", "Seguridad"),
            ("Caen 35.6% los delitos contra empresas y comercios en CDMX, presume Pablo Vázquez", "CDMX", "Seguridad"),
            ("\"El Morenito\" muere tras ser arrastrado varios metros por un tráiler, en Venustiano Carranza", "CDMX", "Movilidad"),
            ("Llega a México el primer tren de la ruta CDMX-Pachuca; tendrá capacidad para 893 pasajeros", "CDMX", "Movilidad"),
        )
        for title, feed_category, expected in cases:
            with self.subTest(title=title):
                self.assertEqual(category_by_headline(title, feed_category), expected)

    def test_coyotepec_highway_crash_is_external_and_has_no_unrelated_photo(self):
        article = {
            "title": "Fuerte Accidente de 3 Autobuses y Tractocamión en la México-Querétaro: Cierran Hacia CDMX",
            "url": "https://news.google.com/rss/articles/CBMi5AFBVV95cUxPaHl6T3o0cHRKSWoxRDh3ZXNDNmtjNE5PWWtxWjFaX2hVczAzazVJMFlodzR1elFyeGtoQVhMUEo0a29FbkRSTFF3dDhCZFBQa3U0SkNiMmR2SEthZTEzaWxTMFktVTlBZ1BiUUpNdDBMNEctVm1LcElyWjlKQjdrZFEzc1JHdXU1LUZFdmdzRkZqbDAwZ1IxbFg2bGVieUN6UVdpd1JRODhuRHBMUTJfR3FKSzk4eEZyQUNWY1lkNWpJZWNHZXN6VEREUXNpT3ExNjQyaGk2aG5oaWZGMnJNQWNqQ2U?oc=5",
            "source": "N+",
            "date": "2026-11-12",
            "published_at": "2026-11-12T15:41:49Z",
            "category": "Movilidad",
            "borough": "",
            "photo": {
                "id": "commons_155112880",
                "kind": "representativa",
                "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/44/Estaci%C3%B3n_Moctezuma_de_la_L%C3%ADnea_12_del_Troleb%C3%BAs_de_la_Ciudad_de_M%C3%A9xico.jpg/960px-Estaci%C3%B3n_Moctezuma_de_la_L%C3%ADnea_12_del_Troleb%C3%BAs_de_la_Ciudad_de_M%C3%A9xico.jpg",
                "category": "Movilidad",
                "topic": "Estación Moctezuma de la Línea 12 del Trolebús de la Ciudad de México",
                "author": "ProtoplasmaKid",
                "license": "CC BY-SA 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Moctezuma_de_la_L%C3%ADnea_12_del_Troleb%C3%BAs_de_la_Ciudad_de_M%C3%A9xico.jpg"
            }
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["location"], "Coyotepec, Estado de México (fuera de CDMX)")
        self.assertEqual(result["borough"], "")
        self.assertTrue(is_sensitive_media(result))
        self.assertIn("Coyotepec", result["brief"]["lead"])
        self.assertIn("27 personas lesionadas", result["brief"]["lead"])
        self.assertNotIn("en la capital", result["brief"]["lead"].casefold())
        self.assertIn("fuera de la capital", result["brief"]["context"])
        assign_photos([result])
        self.assertNotIn("photo", result)
        self.assertTrue(result["sensitive_media"])

    def test_san_juan_del_rio_autopista57_is_mobility_and_has_no_police_photo(self):
        article = {
            "title": "Toma precauciones si viajas a la CDMX, autopista 57 está detenida",
            "url": "https://news.google.com/rss/articles/CBMiwAFBVV95cUxPUW96UDJITEFHWWhYTThWclZlQmh1cGcyUW5lTngtRzNTcmJ5M0pjaUZRN1RHbDZOZmRVblQ4NjNfN09PWXpHSHFOX3RRcTBvOE5PZEtxU2NfVXFqWDBqb0d2anpFa2dIb1lUdm9tazFOSGJyWElIRFRnbkQzamdXdUc3YW5uMjd3dkNxVFRRNDVYTDBfV291VDJZbzU5TTk4UnF3aVhwRGR0TkRPSmhNdC1QeHhoRTFmdnlpdHQ3clk?oc=5",
            "source": "El Sol de México",
            "date": "2026-11-12",
            "published_at": "2026-11-12T17:19:57Z",
            "category": "CDMX",
            "borough": "",
            "photo": {
                "id": "archivo_seguridad_005",
                "kind": "representativa",
                "url": "/assets/fotos/archivo_seguridad_005.jpg",
                "category": "Seguridad",
                "topic": "Jeep policia cdmx",
                "author": "Gobierno de la Ciudad de México",
                "license": "CC BY-SA 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by/4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Jeep_policia_cdmx.jpg",
            },
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Movilidad")
        self.assertEqual(result["location"], "San Juan del Río, Querétaro (fuera de CDMX)")
        self.assertEqual(result["borough"], "")
        self.assertEqual(result["source"], "El Sol de San Juan del Río")
        self.assertEqual(result["source_url"], "https://oem.com.mx/elsoldesanjuandelrio/policiaca/toma-precauciones-si-viajas-a-la-cdmx-autopista-57-esta-detenida-33095499")
        self.assertEqual(result["local_url"], "/noticias/?id=b37ba45fa2fa424b73bd&mes=2026-11")
        self.assertIn("Mario Luna / Diario de Querétaro", result["brief"]["lead"])
        self.assertIn("El Sol de San Juan del Río", result["brief"]["method"])
        self.assertIn("fuera de la Ciudad de México", result["brief"]["context"])
        self.assertNotIn("kilómetros", result["brief"]["lead"].casefold())
        self.assertTrue(is_sensitive_media(result))
        assign_photos([result])
        self.assertNotIn("photo", result)
        self.assertTrue(result["sensitive_media"])
        rendered = render(result, article_id(result))
        self.assertIn('href="https://oem.com.mx/elsoldesanjuandelrio/policiaca/toma-precauciones-si-viajas-a-la-cdmx-autopista-57-esta-detenida-33095499"', rendered)
        self.assertIn("Fuente: El Sol de San Juan del Río", rendered)
        self.assertNotIn("Fuente: El Sol de México", rendered)

    def test_sensitive_animal_abuse_titles_never_receive_context_photos(self):
        titles = (
            "Detienen a presunto abusador sexual de animales en situación de calle en CDMX",
            "Detienen a otro presunto maltratador de animales en Tlalpan",
            "Detienen a acusado de maltrato animal en Tlalpan",
            "Detienen a hombre acusado de maltratar perros en CDMX tras recibir golpiza de vecinos en Tlalpan",
        )
        for index, title in enumerate(titles):
            with self.subTest(title=title):
                article = {
                    "title": title,
                    "url": f"https://news.google.com/rss/articles/animal-sensitive-{index}",
                    "source": "Medio de prueba",
                    "date": "2026-11-12",
                    "category": "CDMX",
                    "borough": "",
                    "photo": {
                        "id": f"animal-context-{index}",
                        "kind": "representativa",
                        "url": "/assets/fotos/archivo_seguridad_005.jpg",
                        "category": "Seguridad",
                        "topic": "Animales Bosque de Tlalpan",
                        "author": "Autor de prueba",
                        "license": "CC BY-SA 4.0",
                        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
                        "source": "https://commons.wikimedia.org/wiki/File:Animales_Bosque_de_Tlalpan.jpg",
                    },
                }
                result = standardize(article)
                self.assertIsNotNone(result)
                self.assertTrue(is_sensitive_media(result))
                assign_photos([result])
                self.assertNotIn("photo", result)
                self.assertTrue(result["sensitive_media"])
                rendered = render(result, article_id(result))
                self.assertIn("Sin fotografía verificada del hecho", rendered)
                self.assertNotIn('<figure class="article-photo">', rendered)

    def test_crime_headlines_override_inherited_metro_and_cdmx_categories(self):
        cases = (
            (
                "Detienen a presunto abusador sexual de animales en situación de calle en CDMX",
                "Metro",
            ),
            ("Detienen a otro presunto maltratador de animales en Tlalpan", "CDMX"),
            ("Detienen a acusado de maltrato animal en Tlalpan", "CDMX"),
            (
                "Pasajeros denuncian robos durante viajes solicitados por aplicación en CDMX",
                "Metro",
            ),
            (
                "Policías de la CDMX rescataron a un hombre secuestrado en Venustiano Carranza",
                "Metro",
            ),
            (
                "Cae sujeto señalado por asaltos violentos contra mujeres en Magdalena Contreras",
                "CDMX",
            ),
        )
        for title, feed_category in cases:
            with self.subTest(title=title):
                self.assertEqual(
                    category_by_headline(title, feed_category, "Infobae"),
                    "Seguridad",
                )

    def test_motorcycle_collision_using_chocar_is_mobility(self):
        title = "Mueren dos motociclistas tras chocar contra una camioneta en Venustiano Carranza"
        self.assertEqual(category_by_headline(title, "CDMX"), "Movilidad")

    def test_imagen_tlalpan_dog_rescue_is_security_and_not_a_detention(self):
        article = {
            "title": "Vecinos rescatan a perrita de presunto abuso sexual por un hombre en Tlalpan, CDMX",
            "url": "https://news.google.com/rss/articles/CBMi2AFBVV95cUxNUEQ2cV9wblUya0JiMGd0ZWotSk4xakZoa3ZzUHJkYlgwcVpJbzFQZkI0R29TVURoTF9WM2VSN2xqTng4RlhCV3dsaEpPeDg1ZWsyc0NNcnh4R29HSHF3Sm5FcnJiUFZCYkhiZklGMTlSb1VoSGFEVVNDLTU0ZEp2UjUyamNjMU1TTlk1ZHBGZnVHMkFCck1mVDhRTmZSbG03eS1mNXlmOFcxRFNVQU5tVW9XYmVLc2NURUdKYlJnVmFzb2xkUzZuZ3loN0xkZl94QVJMb3BzS3U?oc=5",
            "source": "Imagen Televisión",
            "date": "2026-11-12",
            "published_at": "2026-11-12T21:07:53Z",
            "category": "CDMX",
            "borough": "Tlalpan",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Seguridad")
        self.assertEqual(result["borough"], "Tlalpan")
        self.assertIn("Tlalpan", result["location"])
        self.assertIn("vecinos rescataron a una perrita", result["brief"]["lead"])
        self.assertIn("no informa de una detención", result["brief"]["lead"])
        self.assertNotIn("detuvo a un hombre", result["brief"]["lead"])
        self.assertTrue(is_sensitive_media(result))
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertIn("Sin fotografía verificada del hecho", rendered)
        self.assertNotIn('<figure class="article-photo">', rendered)

    def test_infobae_animal_case_uses_confirmed_tlalpan_location_and_source(self):
        article = {
            "title": "Detienen a presunto abusador sexual de animales en situación de calle en CDMX: activistas piden que las investigaciones lleguen a fondo",
            "url": "https://news.google.com/rss/articles/CBMiiAJBVV95cUxPSXVkQ1ZPWkZMSDVzVml6NXNfTGFpVnFCaVFWc0dBMGEwaWFVSjJ0SHlUc1VTemtjeXUzYkJiQWd2eEw3a2ZIMEFWay1hdGVCaFhPU3pkYzNJb3BMemNlZkhUSVlHWUJyRUJRNkZ2ZGRESVBsZVNCREdNSG5VVUZ5RjBZZXlqMjQwSEs0ZjBZdmFDQml2YXctNDE1NkJlcm1DWG9GY1FVZWszaXVRVVRxeS1hYWFSanBEVkZ3SDRDWUljY1F1NU93RjZoTlZaU2VJdUVacDItc0FyNF9halpOTFgyRm1HNnlrNlB4NEtybmttWGZ0RnZUVkstZkM3ZEYxVlliakNOX1bSAaMCQVVfeXFMTWViNFhLekl3bHBQbmxGYmlQTFpVcGJCOXdDMy1wdl8wNlJnTjFXTXJtRWhwR0NWb2k1UDRmWUhxa1VGMm5HcjNmZjlKZUw3YUtPZFJ1Vmswd3Uwdk0tMkxKbGxNZ0t1b3VqX2N0VGdlMU1RNlZYQXhrRTJPaE5sTUVpTFBsLXAwZ2pUVkl5YmxZS3VwbDhGeTE3OUFrWDRtc3I0aGptSWJhbk14d0ZFZjJTVHVxY3Z4TWZnUXJHMzFEN3Q3VWxCeHBjUFNmVmkxaFdoaWlGWXdmSFk4bFNzdlpjQ1AzZW92T3FncGVDUVhEVkFaeVloUEV0NndRalNqWXNZMWRNWlEtcUNFTDRQRWxEbjlFSjlwaDZsZm1kQnBJTTBF?oc=5",
            "source": "Infobae",
            "date": "2026-11-12",
            "published_at": "2026-11-12T19:57:00Z",
            "category": "Metro",
            "borough": "",
            "photo": {
                "id": "animal-context-infobae",
                "kind": "representativa",
                "url": "/assets/fotos/archivo_seguridad_005.jpg",
                "category": "Alcaldías",
                "topic": "Animales Bosque de Tlalpan",
                "author": "Autor de prueba",
                "license": "CC BY-SA 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Animales_Bosque_de_Tlalpan.jpg",
            },
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Seguridad")
        self.assertEqual(result["borough"], "Tlalpan")
        self.assertIn("Tlalpan", result["location"])
        self.assertEqual(result["source_url"], "https://www.infobae.com/mexico/2026/11/12/detienen-a-presunto-abusador-sexual-de-animales-en-situacion-de-calle-en-cdmx-activistas-piden-que-las-investigaciones-lleguen-a-fondo/")
        self.assertEqual(result["local_url"], "/noticias/?id=086a68086514ac4b9e44&mes=2026-11")
        self.assertIn("Pedregal de San Nicolás", result["brief"]["lead"])
        self.assertTrue(is_sensitive_media(result))
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertIn('href="https://www.infobae.com/mexico/2026/11/12/detienen-a-presunto-abusador-sexual-de-animales-en-situacion-de-calle-en-cdmx-activistas-piden-que-las-investigaciones-lleguen-a-fondo/"', rendered)
        self.assertIn("Fuente: Infobae", rendered)
        self.assertIn("Sin fotografía verificada del hecho", rendered)

    def test_la_prensa_animal_case_corrects_source_and_preserves_article_key(self):
        article = {
            "title": "Detienen a otro presunto maltratador de animales en Tlalpan",
            "url": "https://news.google.com/rss/articles/CBMiqwFBVV95cUxQazczY2xhczU2emVhMzZobG9lNGNYWm0zcHJWR19GLUJTT2s4UnRVd0lFemJ4OV9WLWdtcTNKcms1SV9DZ0VZZjlCdUhLSGdFYjN3elBRX3dGcktMRmpzckdUbnRGdXFkUGlqUURPeTVKN1p2SDU0X1JtazhwMWFNMVRtNUE5QkNUZHBKSkRDdVJYX2xTNlFDdXN0clRsMjBzMHlONGVLZmoxeVk?oc=5",
            "source": "El Sol de México",
            "date": "2026-11-12",
            "published_at": "2026-11-12T17:21:11Z",
            "category": "CDMX",
            "borough": "Tlalpan",
            "photo": {
                "id": "animal-context-la-prensa",
                "kind": "representativa",
                "url": "/assets/fotos/archivo_seguridad_005.jpg",
                "category": "Alcaldías",
                "topic": "Animales Bosque de Tlalpan",
                "author": "Autor de prueba",
                "license": "CC BY-SA 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Animales_Bosque_de_Tlalpan.jpg",
            },
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Seguridad")
        self.assertEqual(result["source"], "La Prensa")
        self.assertEqual(result["source_url"], "https://oem.com.mx/la-prensa/policiaca/detienen-a-otro-presunto-maltratador-de-animales-en-tlalpan-33095643")
        self.assertEqual(result["local_url"], "/noticias/?id=00c19362c5f0468f82b1&mes=2026-11")
        self.assertIn("Ministerio Público", result["brief"]["lead"])
        self.assertTrue(is_sensitive_media(result))
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertIn('href="https://oem.com.mx/la-prensa/policiaca/detienen-a-otro-presunto-maltratador-de-animales-en-tlalpan-33095643"', rendered)
        self.assertIn("Fuente: La Prensa", rendered)
        self.assertIn("Sin fotografía verificada del hecho", rendered)


    def test_la_prensa_vc_motorcycle_crash_corrects_source_and_preserves_article_key(self):
        article = {
            "title": "Mueren dos motociclistas tras chocar contra una camioneta en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/CBMixwFBVV95cUxNYlEtZER2b0lMSXRrLTNzYTdweEk1ZTRSdm5xX2dtWFFIU04tUWRya0VtNWd0UUJiVndhM2V3UzJlYjJ3Z192Yks0b0ZNSnBvbXJiZmlUeGw5V2FKczRETC11VWtQSk5Oc1FHdFVDUTZFMExlZUhFQVdlN1ZtSElsMjNKVEtQZGt2S2Rvd2J2WUFtMkdmZUNUZENQbVpQWWxockk2MmRNTFZJMmF2elYzc05NNHpSN3RKYXdPMkhGblVYV2t1NEs4?oc=5",
            "source": "El Sol de México",
            "date": "2026-11-14",
            "published_at": "2026-11-14T07:32:35Z",
            "category": "Movilidad",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "La Prensa")
        self.assertEqual(result["source_url"], "https://oem.com.mx/la-prensa/policiaca/mueren-dos-motociclistas-tras-chocar-contra-una-camioneta-en-venustiano-carranza-33118910")
        self.assertEqual(result["date"], "2026-11-13")
        self.assertIsNone(result["published_at"])
        self.assertEqual(result["local_url"], "/noticias/?id=48ad03698ec605252a33&mes=2026-11")
        self.assertEqual(result["url"], article["url"])
        self.assertIn("La Prensa", result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn('href="https://oem.com.mx/la-prensa/policiaca/mueren-dos-motociclistas-tras-chocar-contra-una-camioneta-en-venustiano-carranza-33118910"', page)
        self.assertIn("Fuente: La Prensa", page)
        self.assertNotIn("Fuente: El Sol de México", page)
        self.assertNotIn('href="' + article["url"] + '"', page)

    def test_same_vc_drug_seizure_is_grouped_in_homepage_but_both_sources_remain_in_archive(self):
        el_universal = standardize({
            "title": "Caen tres sujetos con 15 kilos de marihuana y 655 dosis de cocaína en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/vc-drug-el-universal",
            "source": "El Universal",
            "date": "2026-11-14",
            "published_at": "2026-11-14T20:45:33Z",
            "category": "Seguridad",
        })
        milenio = standardize({
            "title": "Caen tres hombres con 15 kilos de mariguana y más de 650 dosis de cocaína en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/vc-drug-milenio",
            "source": "MILENIO",
            "date": "2026-11-14",
            "published_at": "2026-11-14T19:59:00Z",
            "category": "Seguridad",
        })
        self.assertIsNotNone(el_universal)
        self.assertIsNotNone(milenio)
        self.assertEqual(el_universal["borough"], "Venustiano Carranza")
        self.assertNotEqual(archive_record_key(el_universal), archive_record_key(milenio))
        visible = dedupe_homepage_events([el_universal, milenio])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["source"], "El Universal")
        self.assertEqual(visible[0]["local_url"], el_universal["local_url"])

        different = standardize({
            "title": "Caen tres sujetos con 15 kilos de marihuana y 3 mil dosis de cocaína en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/vc-different-drug-seizure",
            "source": "N+",
            "date": "2026-11-14",
            "published_at": "2026-11-14T18:00:00Z",
            "category": "Seguridad",
        })
        self.assertIsNotNone(different)
        self.assertEqual(len(dedupe_homepage_events([el_universal, different])), 2)

    def test_same_november_14_protest_agenda_is_grouped_but_both_sources_remain_in_archive(self):
        tv_azteca = standardize({
            "title": "Marchas CDMX EN VIVO sábado 14 de noviembre: rutas y cierres",
            "url": "https://news.google.com/rss/articles/protests-tv-azteca",
            "source": "TV Azteca",
            "date": "2026-11-14",
            "published_at": "2026-11-14T21:07:43Z",
            "category": "Movilidad",
        })
        sociedad = standardize({
            "title": "Movilizaciones en la Cdmx | Tres protestas y actividades este sábado 14 de noviembre",
            "url": "https://news.google.com/rss/articles/protests-sociedad-noticias",
            "source": "Sociedad Noticias",
            "date": "2026-11-14",
            "published_at": "2026-11-14T15:01:09Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(tv_azteca)
        self.assertIsNotNone(sociedad)
        self.assertNotEqual(archive_record_key(tv_azteca), archive_record_key(sociedad))
        visible = dedupe_homepage_events([tv_azteca, sociedad])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["source"], "TV Azteca")
        self.assertEqual(visible[0]["local_url"], tv_azteca["local_url"])

        # TV Azteca puede cambiar el titular RSS sin cambiar la URL ni la agenda cubierta.
        legacy_title = standardize({
            "title": "¿Vas a salir hoy? Marchas y concentraciones en la CDMX este sábado 14 de noviembre: horarios y puntos afectados",
            "url": "https://news.google.com/rss/articles/protests-tv-azteca-legacy-title",
            "source": "TV Azteca",
            "date": "2026-11-14",
            "published_at": "2026-11-14T20:00:00Z",
            "category": "Movilidad",
        })
        self.assertIsNotNone(legacy_title)
        self.assertEqual(len(dedupe_homepage_events([legacy_title, sociedad])), 1)

        different = standardize({
            "title": "Marcha de trabajadores en Tlalpan este sábado 14 de noviembre",
            "url": "https://news.google.com/rss/articles/protests-distinct-event",
            "source": "TV Azteca",
            "date": "2026-11-14",
            "published_at": "2026-11-14T14:00:00Z",
            "category": "Movilidad",
        })
        self.assertIsNotNone(different)
        self.assertEqual(len(dedupe_homepage_events([tv_azteca, different])), 2)

    def test_same_november_16_metro_holiday_schedule_is_grouped_but_all_sources_remain_in_archive(self):
        claro = standardize({
            "title": "Metro de la CDMX cambiará horario el lunes 16 de noviembre: ¿cómo queda y por qué razón?",
            "url": "https://news.google.com/rss/articles/metro-holiday-claro-sports",
            "source": "Claro Sports",
            "date": "2026-11-14",
            "published_at": "2026-11-14T19:32:50Z",
            "category": "Metro",
        })
        record = standardize({
            "title": "Metro CDMX abrirá más tarde el lunes 16 de noviembre: conoce los horarios",
            "url": "https://news.google.com/rss/articles/metro-holiday-record",
            "source": "Récord",
            "date": "2026-11-14",
            "published_at": "2026-11-14T21:39:00Z",
            "category": "Metro",
        })
        yahoo = standardize({
            "title": "¡Toma previsiones! Metro CDMX tendrá horario especial este lunes por aniversario de la Revolución Mexicana",
            "url": "https://news.google.com/rss/articles/metro-holiday-yahoo",
            "source": "Yahoo",
            "date": "2026-11-14",
            "published_at": "2026-11-14T17:04:09Z",
            "category": "Metro",
        })
        self.assertIsNotNone(claro)
        self.assertIsNotNone(record)
        self.assertIsNotNone(yahoo)
        self.assertNotEqual(archive_record_key(claro), archive_record_key(record))
        self.assertNotEqual(archive_record_key(claro), archive_record_key(yahoo))
        self.assertNotEqual(archive_record_key(record), archive_record_key(yahoo))
        visible = dedupe_homepage_events([record, claro, yahoo])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["source"], "Récord")
        self.assertEqual(visible[0]["local_url"], record["local_url"])

        different = standardize({
            "title": "Metro reporta retrasos en la Línea 3 este sábado 14 de noviembre",
            "url": "https://news.google.com/rss/articles/metro-distinct-incident",
            "source": "Claro Sports",
            "date": "2026-11-14",
            "published_at": "2026-11-14T18:00:00Z",
            "category": "Metro",
        })
        self.assertIsNotNone(different)
        self.assertEqual(len(dedupe_homepage_events([claro, different])), 2)

    def test_same_vc_motorcycle_crash_is_grouped_in_feed_but_both_sources_remain_in_archive(self):
        la_prensa = standardize({
            "title": "Mueren dos motociclistas tras chocar contra una camioneta en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/CBMixwFBVV95cUxNYlEtZER2b0lMSXRrLTNzYTdweEk1ZTRSdm5xX2dtWFFIU04tUWRya0VtNWd0UUJiVndhM2V3UzJlYjJ3Z192Yks0b0ZNSnBvbXJiZmlUeGw5V2FKczRETC11VWtQSk5Oc1FHdFVDUTZFMExlZUhFQVdlN1ZtSElsMjNKVEtQZGt2S2Rvd2J2WUFtMkdmZUNUZENQbVpQWWxockk2MmRNTFZJMmF2elYzc05NNHpSN3RKYXdPMkhGblVYV2t1NEs4?oc=5",
            "source": "El Sol de México",
            "date": "2026-11-13",
            "published_at": "2026-11-13T23:36:46Z",
            "category": "Movilidad",
        })
        reforma = standardize({
            "title": "Mueren dos motociclistas tras choque en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/CBMimAFBVV95cUxPQzFHR0VkdE44UVRiczk3U1d1RkI1WHZtODNqVm5jVno2c2dOLUotQjlEOE1MZFlQcFR0Z1pmT0tZc3FERlBmMGZINmx0SFNXejRpOGVwbi1TUGJIZFdhM0hHZk9ieGR0eTVBczJDQk1yOFRUdXEzUjhmbUtzRHhyM0c2T0xoN1NXVVltbUp1NGFhTHh5Z0Vsbw?oc=5",
            "source": "Reforma",
            "date": "2026-11-13",
            "published_at": "2026-11-13T19:57:37Z",
            "category": "Movilidad",
        })
        self.assertIsNotNone(la_prensa)
        self.assertIsNotNone(reforma)
        self.assertNotEqual(archive_record_key(la_prensa), archive_record_key(reforma))
        visible = dedupe_homepage_events([la_prensa, reforma])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["source"], "La Prensa")
        self.assertEqual(visible[0]["local_url"], la_prensa["local_url"])


    def test_sociedad_noticias_vc_motorcycle_crash_uses_direct_source_and_groups_same_event(self):
        la_prensa = standardize({
            "title": "Mueren dos motociclistas tras chocar contra una camioneta en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/CBMixwFBVV95cUxNYlEtZER2b0lMSXRrLTNzYTdweEk1ZTRSdm5xX2dtWFFIU04tUWRya0VtNWd0UUJiVndhM2V3UzJlYjJ3Z192Yks0b0ZNSnBvbXJiZmlUeGw5V2FKczRETC11VWtQSk5Oc1FHdFVDUTZFMExlZUhFQVdlN1ZtSElsMjNKVEtQZGt2S2Rvd2J2WUFtMkdmZUNUZENQbVpQWWxockk2MmRNTFZJMmF2elYzc05NNHpSN3RKYXdPMkhGblVYV2t1NEs4?oc=5",
            "source": "El Sol de México",
            "date": "2026-11-14",
            "published_at": "2026-11-14T07:32:35Z",
            "category": "Movilidad",
        })
        sociedad = standardize({
            "title": "Mueren dos motociclistas tras accidente vial en Venustiano Carranza",
            "url": "https://news.google.com/rss/articles/CBMirgFBVV95cUxOZVBoNlhsbWF2c3pfT1BvcFM2N05mT1FnSDZYWGZ2dEV5OC1PWGlWazFiWjZ0STMzUmtMZnFWaVR0QjhVN0dOcnlwQkRIX3BldU1lMmZxd0l5NG5fUFVycHhTeWV2UUlyMW9Wc3RhZU91bzJYNnhIai1Ic0U2RGtyYVNLRFFSalcyN2lwSVBiTEVzN3lGNm1oVXlRSUlyREhNUXhOZF8xMFhnVEJZX1E?oc=5",
            "source": "Sociedad Noticias",
            "date": "2026-11-14",
            "published_at": "2026-11-14T07:30:00Z",
            "category": "Movilidad",
        })
        self.assertIsNotNone(la_prensa)
        self.assertIsNotNone(sociedad)
        self.assertEqual(sociedad["source"], "Sociedad Noticias")
        self.assertEqual(
            sociedad["source_url"],
            "https://sociedad-noticias.com/2026/11/14/mueren-dos-motociclistas-tras-accidente-vial-en-venustiano-carranza/",
        )
        self.assertNotEqual(archive_record_key(la_prensa), archive_record_key(sociedad))
        page = render(sociedad, article_id(sociedad))
        self.assertIn("Fuente: Sociedad Noticias", page)
        self.assertIn(
            'href="https://sociedad-noticias.com/2026/11/14/mueren-dos-motociclistas-tras-accidente-vial-en-venustiano-carranza/"',
            page,
        )
        visible = dedupe_homepage_events([sociedad, la_prensa])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["source"], "Sociedad Noticias")
        self.assertEqual(visible[0]["local_url"], sociedad["local_url"])

    def test_nplus_azcapotzalco_double_homicide_has_direct_sources_and_groups_only_same_event(self):
        detailed = standardize({
            "title": "Asesinan a Un Hombre y Un Niño de 10 Años en Alcaldía Azcapotzalco, en la CDMX",
            "url": "https://news.google.com/rss/articles/CBMi1wFBVV95cUxPNHNFbmNKaEdxNUp5UzNjZFl3LUpxcHB2SjVJTDFtYUN4NHd1YnUxNFMzWHJEZGdrTmNIU2tRQWZnd3g3UVVkXzhodkZEa0hQbTQ3VGQyY0tWSFVNaEhOb1k5OXlZYXhlZkJGd0hYclNsWFNILVdBQ3BQUEVGM0VlN042am1pR0FCZGlfMU9jTGJ3VFFIWm13d1dEMmUxeXRFc09KY0lIU0dfcGdhaVg1NEVPdFpyeWdlQTdLeEJ1N0hiYzhBbkM3TVNKWk9kNTFUSnRPcFdqVQ?oc=5",
            "source": "N+",
            "date": "2026-11-13",
            "published_at": "2026-11-14T05:34:04Z",
            "category": "Seguridad",
        })
        video = standardize({
            "title": "Asesinan a Balazos a un Hombre y a un Menor de 10 años en Azcapotzalco",
            "url": "https://news.google.com/rss/articles/CBMivwFBVV95cUxQai1pMndqWE85ZU9UQ0Jscm1lbWNBRHd4VUY3cEFVYXJZbGladFZKVklpNUctR1RKZ3JGUTNhLTdTNENyVnFiVFRjd2tJalNvSjFaaVNVVTdkMmhyOEhIc3dQdFFIS3NUZVA4WXdjcTZWb1hxUU5EUEpfUFllLVJYZGZqRzZJUDBoUVd4WGxYZFVqY2owVjZPYVI4MmxzaFlNWks5YjR5czlnRW0ySW1aQ3E0RTFadkR2MHZJaG5mQQ?oc=5",
            "source": "N+",
            "date": "2026-11-13",
            "published_at": "2026-11-14T05:00:44Z",
            "category": "Seguridad",
        })
        self.assertIsNotNone(detailed)
        self.assertIsNotNone(video)
        self.assertEqual(detailed["date"], "2026-11-13")
        self.assertEqual(video["date"], "2026-11-13")
        self.assertEqual(detailed["local_url"], "/noticias/?id=0a3abec9941a9ad3518e&mes=2026-11")
        self.assertEqual(video["local_url"], "/noticias/?id=773453000efee780c489&mes=2026-11")
        self.assertEqual(
            detailed["source_url"],
            "https://www.nmas.com.mx/ciudad-de-mexico/seguridad/asesinatos/asesinan-a-un-hombre-y-un-nino-de-10-anos-en-alcaldia-azcapotzalco-en-la-cdmx/",
        )
        self.assertEqual(
            video["source_url"],
            "https://www.nmas.com.mx/ciudad-de-mexico/seguridad/asesinan-a-balazos-a-un-hombre-y-a-un-menor-de-10-anos-en-azcapotzalco/",
        )
        self.assertNotEqual(archive_record_key(detailed), archive_record_key(video))
        self.assertIn(detailed["source_url"], render(detailed, article_id(detailed)))
        self.assertIn(video["source_url"], render(video, article_id(video)))

        # Las dos publicaciones describen el ataque del 13 de noviembre en Nueva El Rosario.
        visible = dedupe_homepage_events([detailed, video])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["local_url"], detailed["local_url"])
        self.assertEqual(visible[0]["source_url"], detailed["source_url"])

        # Otro homicidio en Azcapotzalco no debe fusionarse por compartir alcaldía y fecha.
        other = standardize({
            "title": "Asesinan a un hombre en calles de Azcapotzalco",
            "url": "https://news.google.com/rss/articles/azcapotzalco-distinct-homicide",
            "source": "N+",
            "date": "2026-11-13",
            "published_at": "2026-11-14T06:00:00Z",
            "category": "Seguridad",
        })
        self.assertIsNotNone(other)
        self.assertEqual(len(dedupe_homepage_events([detailed, other])), 2)

    def test_ahora_noticias_tlalpan_perrita_rescue_corrects_source_and_preserves_article_key(self):
        article = {
            "title": "Rescatan a perrita por presunto maltrato animal en Tlalpan - Ahora Noticias",
            "url": "https://news.google.com/rss/articles/CBMiO0FVX3lxTE83LU0ycVNDdWx4c21jdE9Yd09VU3J4bnFOb3NibWFNOTZ3VVluN2FZbE5EaUVmMVVZZFZR?oc=5",
            "source": "Howl.Link",
            "date": "2026-11-13",
            "published_at": "2026-11-13T22:51:52Z",
            "category": "Seguridad",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "Ahora Noticias")
        self.assertEqual(result["title"], "Rescatan a perrita por presunto maltrato animal en Tlalpan")
        self.assertEqual(result["source_url"], "https://ahoranoticias.com.mx/nacional/rescatan-a-perrita-por-presunto-maltrato-animal-en-tlalpan/")
        self.assertEqual(result["local_url"], "/noticias/?id=b06fd20ab5be9a500323&mes=2026-11")
        self.assertEqual(result["url"], article["url"])
        self.assertTrue(is_sensitive_media(result))
        self.assertIn("Ahora Noticias", result["brief"]["lead"])
        assign_photos([result])
        self.assertNotIn("photo", result)
        page = render(result, article_id(result))
        self.assertIn('href="https://ahoranoticias.com.mx/nacional/rescatan-a-perrita-por-presunto-maltrato-animal-en-tlalpan/"', page)
        self.assertIn("Fuente: Ahora Noticias", page)
        self.assertNotIn("Fuente: Howl.Link", page)
        self.assertIn("Sin fotografía verificada del hecho", page)

    def test_same_tlalpan_perrita_rescue_is_grouped_in_feed_but_both_sources_remain_in_archive(self):
        ahora_noticias = standardize({
            "title": "Rescatan a perrita por presunto maltrato animal en Tlalpan - Ahora Noticias",
            "url": "https://news.google.com/rss/articles/CBMiO0FVX3lxTE83LU0ycVNDdWx4c21jdE9Yd09VU3J4bnFOb3NibWFNOTZ3VVluN2FZbE5EaUVmMVVZZFZR?oc=5",
            "source": "Howl.Link",
            "date": "2026-11-13",
            "published_at": "2026-11-13T22:51:52Z",
            "category": "Seguridad",
        })
        ahora_tabasco = standardize({
            "title": "Rescatan a perrita por presunto maltrato animal en Tlalpan",
            "url": "https://news.google.com/rss/articles/CBMijAFBVV95cUxQWnROOWFRQXVfLVczeGoyNURMSFpjT2RNRk84RmEzTlVMSWQxY2ktRTVLOE10TGhndXB6Z0tvZ3YxeVRFblNYLTVkOGJueFFXSmlTeTh5MWJUUVV3V09ITEJ1SWRSUnFDTjZjd2VWeHFXZzMyVlhfWUw2SzZRbk9pRmJhNnQ0UlFYbHJiXw?oc=5",
            "source": "Ahora Tabasco Noticias",
            "date": "2026-11-13",
            "published_at": "2026-11-13T21:52:41Z",
            "category": "Seguridad",
        })
        self.assertIsNotNone(ahora_noticias)
        self.assertIsNotNone(ahora_tabasco)
        self.assertNotEqual(archive_record_key(ahora_noticias), archive_record_key(ahora_tabasco))
        visible = dedupe_homepage_events([ahora_noticias, ahora_tabasco])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["source"], "Ahora Noticias")
        self.assertEqual(visible[0]["local_url"], ahora_noticias["local_url"])

    def test_distinct_real_photos_for_sixty_news(self):
        groups=["CDMX","Metro","Seguridad","Movilidad","Cultura","Gobierno"]
        items=[self.make(i,groups[i%len(groups)]) for i in range(60)]
        stats=assign_photos(items)
        self.assertGreaterEqual(stats["available"],60)
        self.assertEqual(stats["assigned"],60)
        self.assertEqual(stats["unique"],60)
        for item in items:
            photo=item["photo"]
            self.assertTrue(photo["author"])
            self.assertTrue(photo["license"])
            self.assertIn("https://commons.wikimedia.org/wiki/File:",photo["source"])
            self.assertTrue(photo["url"].startswith(("/assets/","https://thumb.wikimedia.org","https://upload.wikimedia.org")))

    def test_local_link_based_on_original_url(self):
        article=self.make(1,"Metro")
        link=local_link(article)
        self.assertRegex(link,r"^/noticias/\?id=[a-f0-9]{20}&mes=2026-10$")
        self.assertEqual(link,local_link(article))
        self.assertNotEqual(link,local_link(self.make(2,"Metro")))

    def test_sources_are_named_and_facts_not_invented(self):
        article=self.make(1,"Metro")
        brief=summarize(article)
        self.assertIn("Periódico de prueba",brief["lead"])
        self.assertIn("Metro",brief["lead"])
        self.assertIn("deben comprobarse",brief["pending"])
        self.assertIn("titular",brief["method"])
        self.assertNotIn("entrevistamos",brief["lead"])

    def test_diario_morelos_mexico_acapulco_traffic_uses_direct_source_and_confirmed_points(self):
        article = {
            "title": "Reportan tráfico intenso en la México-Acapulco rumbo a CDMX; estos son los puntos afectados",
            "url": "https://news.google.com/rss/articles/diario-morelos-mexico-acapulco-20261116",
            "source": "Diario de Morelos",
            "date": "2026-11-16",
            "published_at": "2026-11-16T21:53:03Z",
            "category": "CDMX",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Movilidad")
        self.assertEqual(result["borough"], "")
        self.assertIn("Autopista México-Acapulco", result["location"])
        self.assertEqual(result["source_url"], DIARIO_MORELOS_MEXICO_ACAPULCO_TRAFFIC_SOURCE_URL)
        for point in ("km 19", "km 24", "km 47", "km 53", "km 100", "caseta Tlalpan"):
            self.assertIn(point, result["brief"]["lead"])
        self.assertIn("15:53", result["brief"]["lead"])
        self.assertIn("ni reporta cierres totales", result["brief"]["pending"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn(DIARIO_MORELOS_MEXICO_ACAPULCO_TRAFFIC_SOURCE_URL, page)
        self.assertNotIn(result["url"], page)


    def test_debate_ruta_maiz_uses_direct_source_tlalpan_and_mobility_summary(self):
        article = {
            "title": "Inauguran Ruta del Maíz en CDMX: conectará Topilejo con La Joya por 4 pesos",
            "url": "https://news.google.com/rss/articles/debate-ruta-maiz-20261116",
            "source": "Debate",
            "date": "2026-11-16",
            "category": "Gobierno",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], DEBATE_RUTA_MAIZ_SOURCE_URL)
        self.assertEqual(result["category"], "Movilidad")
        self.assertEqual(result["borough"], "Tlalpan")
        self.assertEqual(result["location"], "San Miguel Topilejo–La Joya, alcaldía Tlalpan, Ciudad de México")
        self.assertIn("15 autobuses", result["brief"]["lead"])
        self.assertIn("10 a 15 minutos", result["brief"]["lead"])
        self.assertIn("Línea 1 del Metrobús", result["brief"]["lead"])
        self.assertIn("04:30 a 00:00", result["brief"]["pending"])
        self.assertEqual(result["description"], result["brief"]["lead"])
        page = render(result, article_id(result))
        self.assertIn(DEBATE_RUTA_MAIZ_SOURCE_URL, page)
        self.assertNotIn(result["url"], page)

    def test_tv_azteca_liveblog_does_not_misattribute_google_news_headline(self):
        article = {
            "title": "Explosión de gas en local de Azcapotzalco: Baches, socavones y otras afectaciones en CDMX hoy",
            "url": "https://news.google.com/rss/articles/example-tvazteca-liveblog",
            "source": "TV Azteca",
            "date": "2026-11-11",
            "category": "Seguridad",
            "borough": "Azcapotzalco",
        }
        brief = summarize(article)
        self.assertIn("Google News muestra el encabezado", brief["lead"])
        self.assertIn("Accidentes, afectaciones y percances en CDMX | EN VIVO", brief["lead"])
        self.assertIn("actualización del 11 de noviembre de 2026 a las 20:17", brief["lead"])
        self.assertIn("explosión por acumulación de gas", brief["lead"])
        self.assertNotIn("el titular publicado es", brief["lead"].casefold())
        self.assertIn("otros percances viales", brief["context"])
        self.assertIn("no constituye verificación independiente", brief["method"])

    def test_fatal_microbus_headline_is_not_described_as_unknown_outcome(self):
        article = {
            "title": "Microbús Atropella y Mata a un Hombre en Situación de Calle en Azcapotzalco",
            "url": "https://news.google.com/rss/articles/example-fatal-microbus",
            "source": "N+", "date": "2026-11-01",
            "category": "Movilidad", "borough": "Azcapotzalco",
        }
        lead = summarize(article)["lead"]
        self.assertIn("un microbús", lead)
        self.assertIn("El propio titular señala un fallecimiento", lead)
        self.assertNotIn("no permite determinar", lead)
        article["title"] = "Choque entre dos vehículos en Azcapotzalco"
        self.assertIn("no permite determinar", summarize(article)["lead"])

    def test_plural_motorcycle_collision_headlines_report_multiple_fatalities(self):
        titles = (
            "Mueren dos motociclistas tras chocar contra una camioneta en Venustiano Carranza",
            "Mueren dos motociclistas tras choque en Venustiano Carranza",
        )
        for title in titles:
            with self.subTest(title=title):
                article = {
                    "title": title,
                    "url": "https://news.google.com/rss/articles/example-plural-fatal-motorcycle",
                    "source": "El Sol de México",
                    "date": "2026-11-13",
                    "category": "Movilidad",
                    "borough": "Venustiano Carranza",
                }
                lead = summarize(article)["lead"]
                self.assertIn("un hecho vial relacionado con una motocicleta", lead)
                self.assertIn("más de un fallecimiento", lead)
                self.assertNotIn("no permite determinar", lead)

    def test_metrobús_only_headline_is_not_summarized_as_metro(self):
        article = {
            "title": "Estado de las estaciones del Metrobús en esta última hora del 11 de noviembre",
            "url": "https://news.google.com/rss/articles/example-metrobus-only",
            "source": "Infobae", "date": "2026-11-11",
            "category": "Movilidad", "borough": "",
        }
        lead = summarize(article)["lead"]
        self.assertIn("servicio del Metrobús de Ciudad de México", lead)
        self.assertNotIn("Metro de Ciudad de México", lead)

    def test_combined_transit_headline_names_each_service(self):
        article = {
            "title": "¿Hay atrasos en Metro CDMX, Metrobús y Tren Suburbano? Estado del servicio hoy",
            "url": "https://news.google.com/rss/articles/example-multiple-transit",
            "source": "Eje Central", "date": "2026-11-11",
            "category": "Movilidad", "borough": "",
        }
        lead = summarize(article)["lead"]
        self.assertIn("Metro, Metrobús y Tren Suburbano", lead)
        self.assertNotIn("solo", lead.casefold())

    def test_capital_government_plan_headline_is_classified_as_government(self):
        title = ("EN UN HECHO HISTÓRICO, APRUEBA GOBIERNO DE LA CIUDAD DE MÉXICO "
                 "EL PROYECTO DEL PLAN GENERAL DE DESARROLLO 2025-2045 "
                 "Y LO ENVÍA AL CONGRESO LOCAL.")
        self.assertEqual(category_by_headline(title, "CDMX"), "Gobierno")
        # Una regla general de Gobierno no debe ocultar una detención específica.
        security_title = "Detienen a un hombre tras operativo del Gobierno de la Ciudad de México"
        self.assertEqual(category_by_headline(security_title, "CDMX"), "Seguridad")

    def test_la_jornada_aicm_report_has_direct_source_and_attributed_flight_counts(self):
        article = {
            "title": "AICM reporta 10 mil 293 pasajeros y 73 vuelos afectados tras suspensión aérea en EU",
            "url": "https://news.google.com/rss/articles/aicm-flight-suspension",
            "source": "La Jornada",
            "date": "2026-11-13",
            "published_at": "2026-11-13T22:17:00Z",
            "category": "CDMX",
            "borough": "",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Movilidad")
        self.assertEqual(result["borough"], "Venustiano Carranza")
        self.assertIn("Aeropuerto Internacional de la Ciudad de México", result["location"])
        self.assertEqual(result["source_url"], AICM_FLIGHT_SUSPENSION_SOURCE_URL)
        lead = result["brief"]["lead"]
        self.assertIn("10,293 pasajeros", lead)
        self.assertIn("73 vuelos", lead)
        self.assertIn("29 demorados", lead)
        self.assertIn("44 cancelados", lead)
        self.assertIn("La Jornada", result["brief"]["method"])
        self.assertIn(AICM_FLIGHT_SUSPENSION_SOURCE_URL, result["brief"]["method"])

        item = {
            **result,
            "local_url": "/noticias/?id=9d50db4739705df961a7&mes=2026-11",
        }
        html = render(item, "9d50db4739705df961a7")
        self.assertIn('href="' + AICM_FLIGHT_SUSPENSION_SOURCE_URL + '"', html)
        self.assertIn("10,293 pasajeros", html)
        self.assertNotIn('href="https://news.google.com/', html)

    def test_aeromexico_montego_bay_route_has_direct_source_and_attributed_operating_details(self):
        result = standardize({
            "title": "Conectará Aeroméxico Ciudad de México con Montego Bay, Jamaica",
            "url": "https://news.google.com/rss/articles/aeromexico-montego-bay-20261118?oc=5",
            "source": "Aviación 21",
            "date": "2026-11-18",
            "published_at": "2026-11-18T07:00:45Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], AEROMEXICO_MONTEGO_BAY_ROUTE_SOURCE_URL)
        self.assertEqual(result["category"], "Movilidad")
        self.assertEqual(result["borough"], "Venustiano Carranza")
        self.assertIn("Aeropuerto Internacional de la Ciudad de México (AICM)", result["location"])
        self.assertIn("18 de marzo de 2027", result["brief"]["lead"])
        self.assertIn("tres vuelos semanales", result["brief"]["lead"])
        self.assertIn("Boeing 737 MAX", result["brief"]["context"])
        self.assertIn("166 plazas", result["brief"]["context"])
        self.assertIn("35 mil pasajeros anuales", result["brief"]["context"])
        self.assertIn("previsión", result["brief"]["pending"])
        self.assertIn(AEROMEXICO_MONTEGO_BAY_ROUTE_SOURCE_URL, result["brief"]["method"])
        self.assertEqual(result["description"], result["brief"]["lead"])

        page = render(result, article_id(result))
        self.assertIn('href="' + AEROMEXICO_MONTEGO_BAY_ROUTE_SOURCE_URL + '"', page)
        self.assertIn("Fuente: Aviación 21", page)
        self.assertNotIn('href="https://news.google.com/', page)

    def test_radio_formula_casa_ecologica_is_environmental_and_uses_direct_source(self):
        article = {
            "title": "Calentadores solares y captación de lluvia: el plan de CDMX para ahorrar en casa",
            "url": "https://news.google.com/rss/articles/radio-formula-casa-ecologica",
            "source": "Radio Fórmula",
            "date": "2026-11-12",
            "published_at": "2026-11-12T22:38:28Z",
            "category": "Gobierno",
            "borough": "",
        }
        self.assertEqual(
            category_by_headline(article["title"], "Gobierno", "Radio Fórmula"),
            "Medio Ambiente",
        )
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Medio Ambiente")
        self.assertEqual(result["borough"], "Álvaro Obregón")
        self.assertIn("Santa Rosa Xochiac", result["location"])
        self.assertEqual(result["source_url"], RADIO_FORMULA_CASA_ECOLOGICA_SOURCE_URL)
        self.assertIn("19 mil viviendas", result["brief"]["lead"])
        self.assertIn("356 millones de pesos", result["brief"]["lead"])
        self.assertIn("10 mil hogares", result["brief"]["lead"])
        self.assertNotIn("pronóstico", result["brief"]["lead"].casefold())
        self.assertIn("La Jornada", result["brief"]["method"])
        self.assertIn("radioformula.com.mx", result["brief"]["method"])

    def test_capital_cdmx_care_budget_summary_and_direct_source_are_accurate(self):
        article = {
            "title": "Presupuesto de cuidados 2027: ¿cuánto llegará a la CDMX y cómo se puede comprobar?",
            "url": "https://news.google.com/rss/articles/CBMinAFBVV95cUxOTDJNRVpCdi1nMjVIQVJTb21HLVBXS3dLN19neF9vcVI5RE9ua3ktTW5HUURqaVlKRTRIeHZjVFlCbkFqQng2WnZ1VHFvNDhmQ0lqcDFpa255aExqVDUwLW95MHBYd2hVR0RFdHFsRUpoVUZFRkY1blZLVWdzeU56RW9PcUtBUnVKQnRUNUZMamxGdVpPNXRFbndrYlY?oc=5",
            "source": "Capital CDMX",
            "date": "2026-11-12",
            "published_at": "2026-11-13T04:30:03Z",
            "category": "CDMX",
            "borough": "",
        }
        self.assertEqual(category_by_headline(article["title"], "CDMX", "Capital CDMX"), "Gobierno")
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Gobierno")
        self.assertEqual(result["source_url"], CAPITAL_CDMX_CARE_BUDGET_SOURCE_URL)
        lead = result["brief"]["lead"]
        self.assertIn("475,959.7 millones de pesos", lead)
        self.assertIn("no permite determinar cuánto corresponde a la Ciudad de México", lead)
        self.assertNotIn("detención", lead.casefold())
        self.assertNotIn("conducta delictiva", lead.casefold())
        self.assertIn("múltiples programas", result["brief"]["context"])
        self.assertIn(CAPITAL_CDMX_CARE_BUDGET_SOURCE_URL, result["brief"]["method"])
        article_html = render(result, article_id(result))
        self.assertIn(CAPITAL_CDMX_CARE_BUDGET_SOURCE_URL, article_html)

    def test_yahoo_garbage_zocalo_uses_direct_source_and_original_attribution(self):
        source_url = "https://es-us.noticias.yahoo.com/garbage-conquista-90-mil-personas-224733197.html"
        result = standardize({
            "title": "Garbage conquista 90 mil personas en el Zócalo de la CDMX",
            "url": "https://news.google.com/rss/articles/yahoo-garbage-zocalo-20261114?oc=5",
            "source": "Yahoo",
            "date": "2026-11-14",
            "published_at": "2026-11-14T22:47:33Z",
            "category": "Cultura",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "El Universal (vía Yahoo Noticias)")
        self.assertEqual(result["source_url"], source_url)
        self.assertIn("El Universal", result["brief"]["lead"])
        self.assertIn("90 mil personas", result["brief"]["lead"])
        self.assertIn("Paulina Villarreal", result["brief"]["context"])
        self.assertIn("Mariachi Fiesta de México", result["brief"]["context"])
        self.assertIn("no realizó un conteo independiente", result["brief"]["pending"])
        self.assertIn(source_url, result["brief"]["method"])

    def test_sociedad_noticias_garbage_zocalo_uses_direct_source_and_attributed_summary(self):
        source_url = (
            "https://sociedad-noticias.com/2026/11/15/"
            "garbage-reune-a-mas-de-90-mil-personas-en-el-zocalo-de-la-cdmx/"
        )
        article = {
            "title": "Garbage reúne a más de 90 mil personas en el Zócalo de la Cdmx",
            "url": "https://news.google.com/rss/articles/sociedad-garbage-zocalo-20261115?oc=5",
            "source": "Sociedad Noticias",
            "date": "2026-11-15",
            "published_at": "2026-11-15T06:30:00Z",
            "category": "Cultura",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], source_url)
        self.assertIn("concierto gratuito", result["brief"]["lead"])
        self.assertIn("más de 90 mil personas", result["brief"]["lead"])
        self.assertIn("no realizó un conteo independiente", result["brief"]["pending"])
        self.assertIn(source_url, result["brief"]["method"])
        # La ficha SEO verifica el enlace directo con el identificador público exacto.

    def test_infobae_garbage_uses_direct_source_and_attributed_pre_event_summary(self):
        article = {
            "title": "Garbage en el Zócalo de la CDMX: así puedes seguir el concierto EN VIVO de manera gratuita",
            "url": "https://news.google.com/rss/articles/infobae-garbage-zocalo-20261114?oc=5",
            "source": "Infobae",
            "date": "2026-11-14",
            "published_at": "2026-11-15T00:40:00Z",
            "category": "Cultura",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["source_url"], INFOBAE_GARBAGE_ZOCALO_SOURCE_URL)
        self.assertEqual(result["borough"], "Cuauhtémoc")
        self.assertEqual(
            result["location"],
            "Zócalo (Plaza de la Constitución), alcaldía Cuauhtémoc, Ciudad de México",
        )
        self.assertIn("antes del concierto", result["brief"]["lead"])
        self.assertIn("Capital 21", result["brief"]["context"])
        self.assertIn("Canal Catorce", result["brief"]["context"])
        self.assertIn("Reactor 105.7 FM", result["brief"]["context"])
        self.assertIn("previa al concierto", result["brief"]["pending"])
        page = render(result, article_id(result))
        self.assertIn(INFOBAE_GARBAGE_ZOCALO_SOURCE_URL, page)
        self.assertNotIn(result["url"], page)

    def test_sin_embargo_garbage_summary_uses_headline_limits_and_cuauhtemoc_location(self):
        article = {
            "title": "Garbage prende el Zócalo de la CdMx; mantienen cierres viales en el Centro Histórico",
            "url": "https://news.google.com/rss/articles/sin-embargo-garbage-zocalo-20261114?oc=5",
            "source": "Sin Embargo",
            "date": "2026-11-14",
            "published_at": "2026-11-15T00:00:00Z",
            "category": "Cultura",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["borough"], "Cuauhtémoc")
        self.assertEqual(
            result["location"],
            "Zócalo (Plaza de la Constitución), alcaldía Cuauhtémoc, Ciudad de México",
        )
        self.assertIn("SinEmbargo", result["brief"]["lead"])
        self.assertIn("cierres viales", result["brief"]["lead"])
        self.assertIn("se verificó de forma independiente", result["brief"]["pending"])
        self.assertIn("RSS de Google News", result["brief"]["method"])

    def test_priority_photo_refresh_selects_confirmed_mismatches_before_newer_items(self):
        items = [
            {
                "title": "Noticia reciente de la Ciudad de México",
                "date": "2026-11-13",
                "published_at": "2026-11-13T06:00:00Z",
                "local_url": "/noticias/?id=aaaaaaaaaaaaaaaaaaaa&mes=2026-11",
            },
            {
                "title": "Cuántos tianguis hay en CDMX: alcaldías y días",
                "date": "2026-11-12",
                "published_at": "2026-11-13T04:20:22Z",
                "local_url": "/noticias/?id=0c33b04b7334d4181e86&mes=2026-11",
            },
            {
                "title": "Presupuesto de cuidados 2027: ¿cuánto llegará a la CDMX y cómo se puede comprobar?",
                "date": "2026-11-12",
                "published_at": "2026-11-13T04:30:03Z",
                "local_url": "/noticias/?id=74914aa9a2dc0fd99b2f&mes=2026-11",
            },
            {
                "title": "Repartidores anuncian dos bloqueos estratégicos en CDMX; estas son sus demandas",
                "date": "2026-11-12",
                "published_at": "2026-11-13T04:38:01Z",
                "local_url": "/noticias/?id=f1be52ec354f62a26ecf&mes=2026-11",
            },
        ]
        selected = prioritize_photo_refresh(items, limit=3)
        self.assertEqual(
            [item["title"] for item in selected],
            [
                "Repartidores anuncian dos bloqueos estratégicos en CDMX; estas son sus demandas",
                "Presupuesto de cuidados 2027: ¿cuánto llegará a la CDMX y cómo se puede comprobar?",
                "Cuántos tianguis hay en CDMX: alcaldías y días",
            ],
        )

    def test_ssc_buen_fin_operativo_is_security_and_uses_official_facts(self):
        title = ("2999: La SSC implementará un operativo de seguridad, vigilancia y vialidad "
                 "por el “Buen Fin 2026”, con la participación más de 16 mil policías en la ciudad de México")
        source = "Secretaría de Seguridad Ciudadana de la CDMX"
        self.assertEqual(category_by_headline(title, "Metro", source), "Seguridad")
        article = {
            "title": title,
            "url": "https://news.google.com/rss/articles/example-ssc-buen-fin",
            "source": source,
            "date": "2026-11-11",
            "category": "Seguridad",
            "borough": "",
        }
        brief = summarize(article)
        self.assertIn("16,300 policías", brief["lead"])
        self.assertIn("16 alcaldías", brief["lead"])
        self.assertIn("13 al 17 de noviembre de 2026", brief["lead"])
        self.assertIn("comunicado oficial de la SSC", brief["method"])
        self.assertNotIn("clasifica como Metro", brief["lead"])
        self.assertIn("ajuste del operativo", brief["pending"])
        self.assertNotIn("El índice RSS", brief["pending"])
        self.assertIn("seguridad", brief["context"].casefold())

    def test_reader_is_internal_and_signed(self):
        html=(ROOT/"noticias/index.html").read_text(encoding="utf-8")
        js=(ROOT/"assets/noticias-locales.js").read_text(encoding="utf-8")
        self.assertIn("Por Amau Kisumi",html)
        self.assertIn('id="local-story-photo"',html)
        self.assertIn("article.brief?.lead",js)
        self.assertIn("function selectedPhoto(x)",js)
        self.assertIn("const rights=selectedPhoto(article)||{}",js)
        self.assertIn("safeExternal(rights.source)",js)
        self.assertIn("origin.href=rights.source",js)
        self.assertIn("Consultar la fuente original",js)
        self.assertIn('title.textContent=article.title',js)
        self.assertIn("id='+id+'&mes='+month",js)
        self.assertIn("section.append(source)",js)

    def test_home_and_portals_open_local_pages(self):
        home=(ROOT/"app.js").read_text(encoding="utf-8")
        portal=(ROOT/"assets/portal.js").read_text(encoding="utf-8")
        archive=(ROOT/"assets/hemeroteca.js").read_text(encoding="utf-8")
        updater=(ROOT/"update_news.py").read_text(encoding="utf-8")
        self.assertIn("a.local_url||'/noticias/'",home)
        self.assertIn("Leer resumen de Amau Kisumi",home)
        self.assertIn("a.local_url||'/noticias/'",portal)
        self.assertIn("article.local_url||'/noticias/'",archive)
        self.assertIn("assign_photos(items[:60])",updater)
        self.assertIn('"local_url"',updater)
        self.assertIn("summarize(result)",updater)

    def test_recent_operativo_and_government_headlines_are_classified_correctly(self):
        cases = (
            ("Tabe en Miguel Hidalgo: cinco años de cambio", "Seguridad", "Gobierno"),
            ("Hemos cambiado y mejorado el rostro de Coyoacán: Giovani Gutierrez", "CDMX", "Gobierno"),
            ("Contraloría de la Cdmx detecta observaciones por 839 mdp en fiscalización", "CDMX", "Gobierno"),
            ("¿Qué pasó en Plaza Meave hoy? Autoridades de CDMX realizan operativo", "CDMX", "Seguridad"),
            ("Decomisan 3 toneladas de autopartes en Alcaldía Cuauhtémoc", "CDMX", "Seguridad"),
        )
        for title, feed_category, expected in cases:
            with self.subTest(title=title):
                self.assertEqual(category_by_headline(title, feed_category), expected)


    def test_plural_armed_attacks_against_delivery_riders_are_security(self):
        title = "Agrupación de repartidores de aplicación documenta al menos 20 ataques armados en CDMX"
        self.assertEqual(category_by_headline(title, "CDMX", "La Jornada"), "Seguridad")

    def test_pipes_before_paving_proposal_uses_drainage_or_public_works_photo(self):
        article = {
            "title": "Diputada Miriam Saldaña propone revisar las tuberías antes de pavimentar en la CDMX",
            "url": "https://news.google.com/rss/articles/example-pipes-before-paving",
            "source": "Partido del Trabajo",
            "date": "2026-11-12",
            "category": "CDMX",
            "borough": "",
        }
        stats = assign_photos([article])
        self.assertEqual(stats["assigned"], 1)
        photo = article["photo"]
        context = " ".join([photo.get("topic", ""), *photo.get("keywords", [])]).casefold()
        self.assertRegex(
            context,
            r"\b(?:tuberias?|drenaje|pavimentacion|pavimento|asfalto|alcantarillas?|red hidraulica|infraestructura hidraulica|obra vial|desazolve|supervision de obras)\b",
        )
        self.assertNotRegex(context, r"\bcarnavales?\b")
        self.assertEqual(photo["kind"], "representativa")
        self.assertEqual(photo["category"], "Servicios")
        self.assertTrue(photo["author"])
        self.assertTrue(photo["license"])
        self.assertTrue(photo["licenseUrl"])
        self.assertTrue(photo["source"].startswith("https://commons.wikimedia.org/wiki/File:"))

    def test_mauricio_tabe_report_has_attributed_summary_and_licensed_venue_photo(self):
        article = standardize({
            "title": "Mauricio Tabe presenta su Quinto Informe de Gobierno en Miguel Hidalgo",
            "url": "https://news.google.com/rss/articles/CBMisgFBVV95cUxNdXhhemVjeGhBRjlvT25FUGl5TlpXSGZlTmFHNk9Ga21zUjA5YTQ0TTBNamUxWWg4czY1NUM3MDg2RFhVUDUwVmNRTy1zQUtEbmd3TnJwYkR3aUpRdjd0czlRek9mY3ZjbGh6bmpVdHFieGZZcHFFUk5zekZZQnNNYVVEQ0ZTMGJQdkt3a1EzQURLS01Sb1FYV1A0NC1iVnFMcmVCeVV5SG1kdDRTNGpRZUp3?oc=5",
            "source": "sdpnoticias",
            "date": "2026-11-12",
            "published_at": "2026-11-12T18:35:37Z",
            "category": "Gobierno",
        })
        self.assertIsNotNone(article)
        self.assertEqual(article["borough"], "Miguel Hidalgo")
        self.assertEqual(
            article["local_url"],
            "/noticias/?id=842f4c3306f51b3ab9fc&mes=2026-11",
        )
        self.assertEqual(article["source_url"], "https://www.sdpnoticias.com/estados/cdmx/mauricio-tabe-presenta-su-quinto-informe-de-gobierno-en-miguel-hidalgo/")
        self.assertIn("Blindar MH", article["brief"]["lead"])
        self.assertIn("1,770 cámaras", article["brief"]["lead"])
        self.assertIn("150 calles", article["brief"]["lead"])
        self.assertIn("no se verifican de forma independiente", article["brief"]["pending"])
        self.assertIn("La Prensa", article["brief"]["method"])

        article["photo"] = {
            "id": "commons_93188323",
            "kind": "representativa",
            "category": "CDMX",
            "topic": "Registro de agua. Primera Sección del Bosque de Chapultepec - 4",
            "keywords": ["Medio Ambiente"],
            "author": "ProtoplasmaKid",
            "license": "CC BY-SA 4.0",
            "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
            "source": "https://commons.wikimedia.org/wiki/File:Registro_de_agua._Primera_Secci%C3%B3n_del_Bosque_de_Chapultepec_-_4.jpg",
            "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fd/Registro_de_agua._Primera_Secci%C3%B3n_del_Bosque_de_Chapultepec_-_4.jpg/960px-Registro_de_agua._Primera_Secci%C3%B3n_del_Bosque_de_Chapultepec_-_4.jpg",
        }
        self.assertTrue(photo_needs_refresh(article))
        assign_photos([article])
        photo = article["photo"]
        self.assertFalse(photo_needs_refresh(article))
        self.assertEqual(photo["id"], "contexto_teatro_angela_peralta")
        self.assertEqual(photo["author"], "Secretaría de Cultura Ciudad de México")
        self.assertEqual(photo["license"], "CC BY 2.0")
        self.assertIn("fotografía de 2019", photo["topic"])
        catalog = json.loads((ROOT / "assets/fotos/catalogo-editorial-1100.json").read_text(encoding="utf-8"))
        catalog_photo = next(p for p in catalog["photos"] if p["id"] == "contexto_teatro_angela_peralta")
        self.assertEqual(catalog_photo["uploaded_at"], "2020-01-13")
        self.assertEqual(catalog_photo["captured_at"], "2019-02-10")
        self.assertEqual(catalog_photo["context"], "Imagen de carácter ilustrativo y referencial; no constituye evidencia gráfica de los hechos descritos.")

        rendered = render(article, article_id(article))
        self.assertIn('href="https://www.sdpnoticias.com/estados/cdmx/mauricio-tabe-presenta-su-quinto-informe-de-gobierno-en-miguel-hidalgo/"', rendered)
        self.assertIn("Secretaría de Cultura Ciudad de México", rendered)
        self.assertIn("CC BY 2.0", rendered)
        self.assertIn("Imagen representativa; no corresponde necesariamente al hecho.", rendered)



    def test_infobae_coyotepec_school_bus_crash_is_external_and_photo_free(self):
        article = {
            "title": "Alumnos viajaban de paseo a la CDMX y fueron impactados por tráiler: difunden video del choque en la México-Querétaro",
            "url": "https://news.google.com/rss/articles/infobae-coyotepec-regression",
            "source": "Infobae",
            "date": "2026-11-12",
            "published_at": "2026-11-13T01:23:00Z",
            "category": "Movilidad",
            "borough": "",
            "photo": {
                "id": "reforma_context_photo",
                "kind": "representativa",
                "url": "/assets/fotos/regression-test.jpg",
                "category": "Movilidad",
                "topic": "Paseo de la Reforma",
                "keywords": ["Metrobús Paseo de la Reforma CDMX"],
                "author": "Autor de prueba",
                "license": "CC BY 2.0",
                "licenseUrl": "https://creativecommons.org/licenses/by/2.0/",
                "source": "https://commons.wikimedia.org/wiki/File:MX_MM_PASEO_DE_LA_REFORMA.jpg",
            },
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["location"], "Coyotepec, Estado de México (fuera de CDMX)")
        self.assertEqual(result["borough"], "")
        self.assertEqual(result["category"], "Movilidad")
        self.assertIn("27 personas lesionadas", result["brief"]["lead"])
        self.assertIn("reapertura", result["brief"]["lead"].casefold())
        self.assertIn("fuera de la capital", result["brief"]["context"])
        self.assertEqual(
            result["source_url"],
            "https://www.infobae.com/mexico/2026/11/13/alumnos-viajaban-de-paseo-a-la-cdmx-y-fueron-impactados-por-trailer-difunden-video-del-choque-en-la-mexico-queretaro/",
        )
        self.assertTrue(is_sensitive_media(result))
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertNotIn('<figure class="article-photo">', rendered)

    def test_rainwater_harvesting_story_is_not_misclassified_as_weather(self):
        result = standardize({
            "title": "CDMX instalará miles de sistemas para captar agua de lluvia en Álvaro Obregón",
            "url": "https://news.google.com/rss/articles/rainwater-harvesting-regression",
            "source": "Enfoque Noticias",
            "date": "2026-11-12",
            "published_at": "2026-11-13T01:25:17Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Medio Ambiente")
        self.assertIn("captación y aprovechamiento", result["brief"]["lead"].casefold())
        self.assertNotIn("pronóstico", result["brief"]["lead"].casefold())
        self.assertNotIn("previsión del tiempo", result["brief"]["lead"].casefold())


    def test_infobae_maria_leon_concert_has_direct_source_and_specific_summary(self):
        result = standardize({
            "title": "María León presentó su nueva “Era de Villana” en el Teatro Metropólitan de la CDMX: entre invitados, nostalgia y canciones inéditas",
            "url": "https://news.google.com/rss/articles/maria-leon-concert-regression",
            "source": "Infobae",
            "date": "2026-11-13",
            "published_at": "2026-11-13T07:53:32Z",
            "category": "CDMX",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Cultura")
        self.assertEqual(result["location"], "Teatro Metropólitan, Ciudad de México")
        self.assertEqual(result["source_url"], INFOBAE_MARIA_LEON_CONCERT_SOURCE_URL)
        self.assertIn("21:30", result["brief"]["lead"])
        self.assertIn("23:25", result["brief"]["lead"])
        self.assertIn("Playa Limbo", result["brief"]["lead"])
        self.assertIn("Mar Lara", result["brief"]["context"])
        self.assertIn("lengua de señas", result["brief"]["context"])
        self.assertIn("fechas futuras", result["brief"]["pending"])
        self.assertIn(INFOBAE_MARIA_LEON_CONCERT_SOURCE_URL, result["brief"]["method"])


    def test_infobae_huixtla_caravan_variant_corrects_location_and_removes_metrobus_photo(self):
        article = {
            "title": "Caravana con 500 migrantes acampa en Huixtla, Chiapas: esperan a más para avanzar a CDMX",
            "url": "https://news.google.com/rss/articles/infobae-huixtla-20261113",
            "source": "Infobae",
            "date": "2026-11-13",
            "published_at": "2026-11-13T15:01:00Z",
            "category": "CDMX",
            "borough": "",
            "editorial_verified": True,
            "brief": {
                "lead": "El Financiero reportó que la caravana llegó a Huixtla.",
                "context": "La nota se conserva por su relación con CDMX.",
                "pending": "El número de personas requiere corroboración.",
                "method": "Síntesis editorial anterior pendiente de corregir.",
            },
            "photo": {
                "id": "commons_55212868",
                "kind": "representativa",
                "category": "CDMX",
                "topic": "Metrobús en Monumento a la Revolución - TurismoCDMX",
                "keywords": ["Monumento a la Revolución CDMX"],
                "url": "/assets/fotos/metrobus-monumento.jpg",
                "source": "https://commons.wikimedia.org/wiki/File:Metrobus_Monumento.jpg",
                "author": "Autor de prueba",
                "license": "CC BY-SA 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
            },
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["location"], "Huixtla, Chiapas (fuera de CDMX)")
        self.assertEqual(result["borough"], "")
        self.assertEqual(result["category"], "CDMX")
        self.assertIn("Huixtla, Chiapas", result["brief"]["lead"])
        self.assertIn("Infobae informó", result["brief"]["lead"])
        self.assertNotIn("El Financiero", result["brief"]["lead"])
        self.assertIn("cerca de 500 personas", result["brief"]["lead"])
        self.assertIn("1,500", result["brief"]["pending"])
        self.assertIn("fuera de CDMX", result["brief"]["context"])
        assign_photos([result])
        self.assertNotIn("photo", result)
        rendered = render(result, article_id(result))
        self.assertNotIn('<figure class="article-photo">', rendered)


    def test_homepage_feed_deduplicates_original_and_local_urls_without_losing_other_articles(self):
        def make_photo(name):
            return {
                "id": "metro-" + name,
                "kind": "representativa",
                "url": "https://upload.wikimedia.org/wikipedia/commons/" + name + ".jpg",
                "category": "Metro",
                "topic": "Estación Hidalgo (Línea 3) del Metro de la Ciudad de México",
                "author": "Autor de prueba",
                "license": "CC BY 4.0",
                "licenseUrl": "https://creativecommons.org/licenses/by/4.0/",
                "source": "https://commons.wikimedia.org/wiki/File:" + name + ".jpg",
            }

        shared_url = "https://news.google.com/rss/articles/metro-duplicate-regression"
        shared_local_url = "/noticias/?id=0123456789abcdefabcd&mes=2026-11"
        newest = {
            "title": "Metro CDMX: Avance de trenes HOY viernes 13 de noviembre 2026 en vivo",
            "url": shared_url,
            "local_url": shared_local_url,
            "source": "TV Azteca",
            "date": "2026-11-13",
            "published_at": "2026-11-13T14:36:29Z",
            "category": "Metro",
            "location": "Ciudad de México (sin alcaldía identificada)",
            "photo": make_photo("metro-newest"),
        }
        older = {
            "title": "Afluencia del Metro CDMX hoy viernes 13 de noviembre 2026",
            "url": shared_url,
            "local_url": shared_local_url,
            "source": "TV Azteca",
            "date": "2026-11-13",
            "published_at": "2026-11-13T13:05:42Z",
            "category": "Metro",
            "location": "Ciudad de México (sin alcaldía identificada)",
            "photo": make_photo("metro-older"),
        }
        distinct = {
            "title": "Servicio del Metro CDMX en Línea 3",
            "url": "https://news.google.com/rss/articles/metro-distinct-regression",
            "local_url": "/noticias/?id=1123456789abcdefabcd&mes=2026-11",
            "source": "N+",
            "date": "2026-11-13",
            "published_at": "2026-11-13T12:00:00Z",
            "category": "Metro",
            "location": "Ciudad de México (sin alcaldía identificada)",
            "photo": make_photo("metro-distinct"),
        }

        result = build_homepage_feed([newest, older, distinct])

        self.assertEqual([item["title"] for item in result], [
            newest["title"],
            distinct["title"],
        ])
        self.assertEqual(len({item["url"] for item in result}), 2)
        self.assertEqual(len({item["local_url"] for item in result}), 2)




    def test_school_entertainment_and_congress_headlines_override_misleading_rss_categories(self):
        school = "Madres de familia denuncian falta de infraestructura en primarias de Coyoacán: exigen domos y mantenimiento"
        music = "Mckenna Grace de Los juegos del hambre recuerda a su familia mexicana y canta Pimpón en CDMX"
        red_carpet = "Joseph Zada y Mckenna Grace desatan la emoción en CDMX durante la alfombra de Los Juegos del Hambre"
        congress_proposal = "Proponen en el Congreso CDMX sancionar a empresas que no entreguen medicamentos a tiempo"
        congress_statement = "Congreso de Cdmx condena violencia en foro metropolitano"

        self.assertEqual(category_by_headline(school, "Metro", "Infobae"), "CDMX")
        self.assertEqual(category_by_headline(music, "CDMX", "Infobae"), "Cultura")
        self.assertEqual(category_by_headline(red_carpet, "CDMX", "Infobae"), "Cultura")
        self.assertEqual(category_by_headline(congress_proposal, "CDMX", "Infobae"), "Gobierno")
        self.assertEqual(category_by_headline(congress_statement, "CDMX", "Infobae"), "Gobierno")


    def test_ranked_miguel_hidalgo_alcaldia_title_identifies_the_borough(self):
        result = standardize({
            "title": "Tabe: Miguel Hidalgo es la segunda alcaldía más segura de CDMX",
            "url": "https://news.google.com/rss/articles/tabe-ranked-borough-regression",
            "source": "Imagen Radio",
            "date": "2026-11-13",
            "category": "Seguridad",
            "borough": "",
        })
        self.assertIsNotNone(result)
        self.assertEqual(result["borough"], "Miguel Hidalgo")
        self.assertEqual(result["location"], "Miguel Hidalgo (mencionada en el titular)")


    def test_aicm_flight_disruption_uses_confirmed_venustiano_carranza_location(self):
        article = {
            "title": "AICM reporta 10 mil 293 pasajeros y 73 vuelos afectados tras suspensión aérea en EU",
            "url": "https://news.google.com/rss/articles/aicm-location-regression?oc=5",
            "source": "La Jornada",
            "date": "2026-11-13",
            "category": "CDMX",
            "borough": "",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Movilidad")
        self.assertEqual(result["borough"], "Venustiano Carranza")
        self.assertEqual(
            result["location"],
            "Aeropuerto Internacional de la Ciudad de México (AICM), Venustiano Carranza",
        )

    def test_editorial_categories_for_current_entertainment_transport_and_civic_headlines(self):
        cases = (
            ("Aeropuerto de CDMX informa sobre afectaciones de vuelos desde y hacia EEUU", "Metro", "Movilidad"),
            ("Pokémon Go genera 420,000 dólares en CDMX y muestra que México es un mercado clave para el juego", "CDMX", "Cultura"),
            ("Garbage llega al Zócalo de CDMX: Shirley Manson agradece al público mexicano", "Gobierno", "Cultura"),
            ("Mercados de CDMX recibirán un millón de pesos para mejorar sus instalaciones", "Seguridad", "Gobierno"),
            ("¡Freno jurídico a la Ley de Rentas en CDMX! Barra Mexicana de Abogados rechaza el dictamen por vulnerar la propiedad privada y la libertad contractual", "Seguridad", "Gobierno"),
            ("Así buscan regular las rentas en CDMX", "Seguridad", "Gobierno"),
            ("Prepárate para 4 Marchas que Colapsarán Tráfico en CDMX: A Esta Hora Inician y Puntos de Partida", "Seguridad", "Movilidad"),
            ("Buen Fin 2026: C5 vigilará plazas y centros comerciales de CDMX con mil 296 cámaras", "CDMX", "Seguridad"),
        )
        for title, feed_category, expected in cases:
            with self.subTest(title=title):
                self.assertEqual(category_by_headline(title, feed_category, "El Sol de México"), expected)


    def test_el_universal_ssc_mobilization_agenda_is_mobility(self):
        title = "SSC prevé diversas movilizaciones en CDMX este domingo"
        self.assertEqual(
            category_by_headline(title, "Cultura", "El Universal"),
            "Movilidad",
        )


    def test_homepage_groups_two_sources_reporting_the_same_garbage_zocalo_concert(self):
        society = {
            "title": "Garbage reúne a más de 90 mil personas en el Zócalo de la Cdmx",
            "source": "Sociedad Noticias",
            "date": "2026-11-15",
            "url": "https://news.google.com/rss/articles/sociedad-garbage-zocalo",
            "local_url": "/noticias/?id=effab44940f001e64f19&mes=2026-11",
        }
        razon = {
            "title": "Asisten más de 90 mil personas a concierto de Garbage en el Zócalo de la CDMX",
            "source": "La Razón de México",
            "date": "2026-11-15",
            "url": "https://news.google.com/rss/articles/razon-garbage-zocalo",
            "local_url": "/noticias/?id=e5a213749a521cf90ee8&mes=2026-11",
        }
        visible = dedupe_homepage_events([society, razon])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["source"], "Sociedad Noticias")
        self.assertNotEqual(society["local_url"], razon["local_url"])


    def test_animal_complaints_report_uses_precise_category_source_and_summary(self):
        article = {
            "title": "En CDMX, 15 colonias de 6 alcaldías concentran denuncias por maltrato animal",
            "url": "https://news.google.com/rss/articles/animal-complaints-cdmx-20261115",
            "source": "El Sol de México",
            "date": "2026-11-15",
            "published_at": "2026-11-15T10:45:00Z",
            "category": "Seguridad",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["category"], "Medio Ambiente")
        self.assertEqual(result["source_url"], "https://oem.com.mx/elsoldemexico/metropoli/en-cdmx-15-colonias-de-6-alcaldias-concentran-denuncias-por-maltrato-animal-33109336")
        self.assertEqual(result["local_url"], local_link(article))
        self.assertIn("15 colonias", result["brief"]["lead"])
        self.assertIn("no equivale a verificación independiente", result["brief"]["method"])
        self.assertFalse(is_sensitive_media(result))

    def test_animal_statistics_report_clears_legacy_sensitive_flag_without_removing_photo(self):
        article = {
            "title": "En CDMX, 15 colonias de 6 alcaldías concentran denuncias por maltrato animal",
            "source": "El Sol de México",
            "date": "2026-11-15",
            "sensitive_media": True,
            "photo": {"id": "contexto_perros_parque_espana", "kind": "representativa"},
        }
        removed = clear_sensitive_context_photos([article])
        self.assertEqual(removed, 0)
        self.assertNotIn("sensitive_media", article)
        self.assertIn("photo", article)

    def test_prehospital_pilot_corrects_truncated_title_source_and_direct_link(self):
        article = {
            "title": "CDMX busca modernizar la atención prehospitalaria con plataforma digital de la OPS/OMS; inicia prueba piloto con tres am - La Prensa",
            "url": "https://news.google.com/rss/articles/prehospital-pilot-cdmx-20261115",
            "source": "El Sol de México",
            "date": "2026-11-15",
            "published_at": "2026-11-15T11:12:50Z",
            "category": "CDMX",
        }
        result = standardize(article)
        self.assertIsNotNone(result)
        self.assertEqual(result["title"], "CDMX busca modernizar la atención prehospitalaria con plataforma digital de la OPS/OMS; inicia prueba piloto con tres ambulancias")
        self.assertEqual(result["source"], "La Prensa")
        self.assertEqual(result["category"], "Servicios")
        self.assertEqual(result["source_url"], "https://oem.com.mx/la-prensa/metropoli/cdmx-busca-modernizar-la-atencion-prehospitalaria-con-plataforma-digital-de-la-ops-oms-inicia-prueba-piloto-con-tres-am-33136134")
        self.assertEqual(result["local_url"], local_link(article))
        self.assertIn("SISMEDI911", result["brief"]["lead"])
        self.assertIn("tres ambulancias", result["brief"]["lead"])


    def test_non_graphic_animal_complaints_keep_credited_photo_in_homepage_feed(self):
        article = standardize({
            "title": "En CDMX, 15 colonias de 6 alcaldías concentran denuncias por maltrato animal",
            "url": "https://news.google.com/rss/articles/animal-complaints-homepage-20261115",
            "source": "El Sol de México",
            "date": "2026-11-15",
            "published_at": "2026-11-15T11:09:00Z",
            "category": "Seguridad",
        })
        self.assertIsNotNone(article)
        article["sensitive_media"] = True  # marca heredada de la regla anterior
        article["photo"] = {
            "id": "contexto_perros_parque_espana",
            "kind": "representativa",
            "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/00/Perros_en_el_Parque_Espa%C3%B1a%2C_Ciudad_de_M%C3%A9xico.jpg/1280px-Perros_en_el_Parque_Espa%C3%B1a%2C_Ciudad_de_M%C3%A9xico.jpg",
            "source": "https://commons.wikimedia.org/wiki/File:Perros_en_el_Parque_Espa%C3%B1a,_Ciudad_de_M%C3%A9xico.jpg",
            "author": "Raul21940",
            "license": "CC BY-SA 4.0",
            "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        }
        visible = build_homepage_feed([article])
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["category"], "Medio Ambiente")
        self.assertEqual(visible[0]["photo"]["id"], "contexto_perros_parque_espana")
        self.assertNotIn("sensitive_media", visible[0])


if __name__=="__main__":
    unittest.main()
