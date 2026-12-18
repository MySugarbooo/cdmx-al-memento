# Ejecución puntual solicitada el 2026-11-01; la programación horaria continúa.
"""Actualizador de noticias CDMX AL MEMENTO.

Recopila titulares de RSS, los ordena por fecha de publicación verificable,
conserva copias de índices mensuales durante 365 días y los elimina al vencer.
No atribuye una alcaldía si no está mencionada de manera inequívoca en el título.
No descarga ni reproduce el cuerpo protegido de los artículos.
"""
from __future__ import annotations

import html
import json
import re
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.analisis_editorial import build_editorial
from scripts.notas_locales import is_maya_security_meeting_story, MAYA_SECURITY_MEETING_SOURCE_URL
from scripts.notas_locales import is_sin_embargo_hombres_bienestar_story, SIN_EMBARGO_HOMBRES_BIENESTAR_SOURCE_URL
from scripts.notas_locales import is_rafael_castro_capitanes_hawks_story, RAFAEL_CASTRO_CAPITANES_HAWKS_SOURCE_URL
from scripts.notas_locales import is_reporte_indigo_contingency_story, REPORTE_INDIGO_AIR_QUALITY_20261117_SOURCE_URL
from scripts.notas_locales import is_nplus_coyoacan_motorcycle_fire_story, NPLUS_COYOACAN_MOTORCYCLE_FIRE_SOURCE_URL
from scripts.notas_locales import local_link, summarize, assign_photos, _photo_score, _pool, is_sensitive_media, is_esto_49ers_fan_story, ESTO_49ERS_FANS_SOURCE_URL, is_coyotepec_highway_crash, INFOBAE_COYOTEPEC_HIGHWAY_CRASH_SOURCE_URL, is_san_juan_del_rio_autopista57_closure, SENSITIVE_MEDIA_TITLE, SAN_JUAN_DEL_RIO_AUTOPISTA57_SOURCE_URL, is_infobae_tlalpan_animal_abuse, is_la_prensa_tlalpan_animal_case, INFOBAE_TLALPAN_ANIMAL_SOURCE_URL, LA_PRENSA_TLALPAN_ANIMAL_SOURCE_URL, is_imagen_tlalpan_dog_rescue, is_huixtla_migrant_caravan, is_vc_fatal_trailer_incident, EL_GRAFICO_VC_TRAILER_SOURCE_URL, is_infobae_ballet_zapatilla, INFOBAE_BALLET_ZAPATILLA_SOURCE_URL, is_infobae_america_femenil_pumas_semifinal_story, INFOBAE_AMERICA_FEMENIL_PUMAS_SOURCE_URL, is_infobae_maria_leon_concert, INFOBAE_MARIA_LEON_CONCERT_SOURCE_URL, is_pulque_barbacoa_fair, is_mauricio_tabe_fifth_report, SDPNOTICIAS_MAURICIO_TABE_REPORT_SOURCE_URL, is_radio_formula_casa_ecologica, RADIO_FORMULA_CASA_ECOLOGICA_SOURCE_URL, is_capital_cdmx_care_budget, CAPITAL_CDMX_CARE_BUDGET_SOURCE_URL, is_la_jornada_aicm_flight_suspension, AICM_FLIGHT_SUSPENSION_SOURCE_URL, is_elsol_women_defensive_driving_workshop, EL_SOL_MUJERES_DEFENSIVE_DRIVING_SOURCE_URL, is_24horas_electric_mobility_plates_guide, HORAS_24_ELECTRIC_MOBILITY_SOURCE_URL, is_codigoqro_ignacio_detention, is_infobae_vite_balu_story, INFOBAE_VITE_BALU_SOURCE_URL, is_elsol_mexico_queretaro_trailer_rollover, EL_SOL_MEXICO_QUERETARO_TRAILER_SOURCE_URL, is_imer_animal_rights_march, IMER_ANIMAL_RIGHTS_MARCH_SOURCE_URL, is_diario_basta_alvaro_obregon_water_shortage, DIARIO_BASTA_ALVARO_OBREGON_WATER_SOURCE_URL, is_sociedad_noticias_garbage_zocalo, SOCIEDAD_NOTICIAS_GARBAGE_ZOCALO_SOURCE_URL, is_yahoo_garbage_zocalo, YAHOO_GARBAGE_ZOCALO_SOURCE_URL, is_la_razon_garbage_zocalo, LA_RAZON_GARBAGE_ZOCALO_SOURCE_URL, is_infobae_garbage_zocalo, INFOBAE_GARBAGE_ZOCALO_SOURCE_URL, INFOBAE_KAROL_G_HEALTH_SOURCE_URL, INFOBAE_KAROL_G_REPROGRAMMED_CONCERT_SOURCE_URL, is_infobae_karol_g_health_story, INFOBAE_AIR_QUALITY_20261115_SOURCE_URL, is_infobae_air_quality_report, BILLBOARD_KAROL_G_CDMX_SOURCE_URL, is_billboard_karol_g_concert_story, ELCONGRESISTA_BUEN_FIN_CDMX_SOURCE_URL, is_elcongresista_buen_fin_operation, TV_AZTECA_HOY_NO_CIRCULA_20261116_SOURCE_URL, is_tvazteca_hoy_no_circula_bridge_story, is_somoselmedio_valparaiso_exhibition_story, is_infobae_teacher_mental_health_story, is_capital_cdmx_cuajimalpa_crime_stats, CAPITAL_CDMX_CUAJIMALPA_CRIME_STATS_SOURCE_URL, is_capital_cdmx_vc_crime_stats, CAPITAL_CDMX_VENUSTIANO_CRIME_STATS_SOURCE_URL, is_tvazteca_revolucion_desfile_2026, TV_AZTECA_REVOLUCION_DESFILE_SOURCE_URL, is_capital_cdmx_magdalena_sports_parade, is_debate_ruta_maiz_topilejo, is_maya_acta_nacimiento_story, MAYA_ACTA_NACIMIENTO_SOURCE_URL, is_infobae_depeche_mode_story, INFOBAE_DEPECHE_MODE_FUTURAMA_SOURCE_URL, is_sopitas_gorillaz_mural_story, SOPITAS_GORILLAZ_MURAL_SOURCE_URL, is_debate_gallinas_program_story, DEBATE_GALLINAS_PONEDORAS_SOURCE_URL, is_infobae_karol_g_guest_prediction_story, is_infobae_laura_zapata_thalia_story, INFOBAE_LAURA_ZAPATA_THALIA_SOURCE_URL
from scripts.notas_locales import is_voxpopuli_belinda_karol_g_story, VOXPOPULI_BELINDA_KAROL_G_SOURCE_URL
from scripts.notas_locales import is_aeromexico_montego_bay_route_story, AEROMEXICO_MONTEGO_BAY_ROUTE_SOURCE_URL
from scripts.notas_locales import is_reportur_cdmx_yucatan_tourism_story, REPORTUR_CDMX_YUCATAN_TOURISM_SOURCE_URL

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "news.json"
ARCHIVE_DIR = ROOT / "archivo"
CURATED_INCIDENTS = ROOT / "editorial" / "accidentes-verificados-2026-11.json"
CURATED_HOSTS = frozenset({"comova.mx", "mayacomunicacion.com.mx", "www.elgrafico.mx"})
BOROUGH_DIR = ROOT / "alcaldias"
REPORT_DIR = ROOT / "reportes"
REPORTS = ROOT / "reports.json"
MX = ZoneInfo("America/Mexico_City")
SITE = "https://cdmx-al-memento.pages.dev"
ELPAIS_REVOLUCION_DESFILE_SOURCE_URL = "https://elpais.com/mexico/2026-11-16/el-desfile-de-la-revolucion-en-ciudad-de-mexico-horario-ruta-y-contingentes.html"
ELIMPARCIAL_REVOLUCION_DESFILE_SOURCE_URL = "https://www.elimparcial.com/mexico/2026/11/16/desfile-revolucion-mexicana-2026-cdmx-fecha-ruta-y-horarios-oficiales-del-20-de-noviembre/"
SOPITAS_EDIS_2026_SOURCE_URL = "https://www.sopitas.com/noticias/discriminacion-cdmx-copred-edis-2026/"
PERIODICO_AM_49ERS_SOURCE_URL = "https://www.am.com.mx/superdeportivo/2026/11/16/vas-al-estadio-azteca-a-ver-a-los-49ers-el-secreto-detras-de-la-marea-roja-que-invadira-la-cdmx-1867021.html"
DIARIO_YUCATAN_GARBAGE_ZOCALO_SOURCE_URL = "https://www.yucatan.com.mx/imagen/2026/11/16/garbage-canta-ante-90-mil-fans-en-el-en-el-zocalo-de-la-ciudad-de-mexico.html"
SOMOSELMEDIO_VALPARAISO_SOURCE_URL = "https://www.somoselmedio.com/valparaiso-miradas-criticas-en-cdmx/"
INFOBAE_DEPRESSION_TEACHERS_SOURCE_URL = "https://www.infobae.com/mexico/2026/11/16/depresion-adolescente-proponen-capacitar-a-maestros-de-la-cdmx-en-primeros-auxilios-psicologicos/"
LA_PRENSA_VC_MOTORCYCLE_CRASH_SOURCE_URL = "https://oem.com.mx/la-prensa/policiaca/mueren-dos-motociclistas-tras-chocar-contra-una-camioneta-en-venustiano-carranza-33118910"
SOCIEDAD_NOTICIAS_VC_MOTORCYCLE_CRASH_SOURCE_URL = "https://sociedad-noticias.com/2026/11/14/mueren-dos-motociclistas-tras-accidente-vial-en-venustiano-carranza/"
NPLUS_AZCAPOTZALCO_HOMICIDE_DETAIL_SOURCE_URL = "https://www.nmas.com.mx/ciudad-de-mexico/seguridad/asesinatos/asesinan-a-un-hombre-y-un-nino-de-10-anos-en-alcaldia-azcapotzalco-en-la-cdmx/"
NPLUS_AZCAPOTZALCO_HOMICIDE_VIDEO_SOURCE_URL = "https://www.nmas.com.mx/ciudad-de-mexico/seguridad/asesinan-a-balazos-a-un-hombre-y-a-un-menor-de-10-anos-en-azcapotzalco/"
HOY_TAMAULIPAS_PATTY_CHIO_SOURCE_URL = "https://www.hoytamaulipas.net/notas/607182/El-Mante-presente-en-la-Asamblea-Nacional-de-Seguridad-Publica-Municipal-2025.html"
HOY_TAMAULIPAS_PATTY_CHIO_PUBLISHED_AT = "2025-12-10T19:31:04-06:00"
HOY_TAMAULIPAS_PATTY_CHIO_ROUTE_MONTH = "2026-11"
AHORA_NOTICIAS_TLALPAN_PERRITA_SOURCE_URL = "https://ahoranoticias.com.mx/nacional/rescatan-a-perrita-por-presunto-maltrato-animal-en-tlalpan/"
EL_SOL_ANIMAL_ABUSE_COMPLAINTS_SOURCE_URL = "https://oem.com.mx/elsoldemexico/metropoli/en-cdmx-15-colonias-de-6-alcaldias-concentran-denuncias-por-maltrato-animal-33109336"
LA_PRENSA_PREHOSPITAL_CARE_SOURCE_URL = "https://oem.com.mx/la-prensa/metropoli/cdmx-busca-modernizar-la-atencion-prehospitalaria-con-plataforma-digital-de-la-ops-oms-inicia-prueba-piloto-con-tres-am-33136134"
LA_PRENSA_FINANCIAL_INCLUSION_SOURCE_URL = "https://oem.com.mx/la-prensa/finanzas/cuatro-alcaldias-concentran-77-4-por-ciento-del-valor-economico-de-cdmx-33177847"
LA_PRENSA_AZCAPOTZALCO_BUDGET_SOURCE_URL = "https://oem.com.mx/la-prensa/metropoli/nancy-nunez-pide-casi-3-mil-millones-de-pesos-para-azcapotzalco-en-2027-33182113"
CAPITAL_CDMX_MAGDALENA_SPORTS_PARADE_SOURCE_URL = "https://capital-cdmx.org/mas-de-1500-deportistas-participan-en-desfile-por-la-revolucion-mexicana-en-magdalena-contreras/"
DIARIO_MORELOS_MEXICO_ACAPULCO_TRAFFIC_SOURCE_URL = "https://www.diariodemorelos.com/noticias/reportan-trafico-intenso-en-mexico-acapulco-rumbo-cdmx-estos-son-puntos-afectados"
DEBATE_RUTA_MAIZ_SOURCE_URL = "https://www.debate.com.mx/cdmx/inauguran-ruta-del-maiz-en-cdmx-conectara-topilejo-con-la-joya-por-4-pesos-20261116-0230.html"
MAIL = "sanchezaxochitl@gmail.com"
RETENTION_DAYS = 365

PHOTO_LICENSE_URLS = {
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/",
    "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
    "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
}

def clear_sensitive_context_photos(items):
    """Retira del archivo fotos representativas de titulares sensibles."""
    removed = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        if is_elsol_animal_abuse_complaints(item) and item.get("editorial_verified") is not True:
            # Retirar la marca automática heredada: este titular es un reporte estadístico no gráfico.
            item.pop("sensitive_media", None)
        if not is_sensitive_media(item):
            continue
        item["sensitive_media"] = True
        photo = item.get("photo")
        documented = (
            isinstance(photo, dict)
            and photo.get("kind") == "hecho"
            and photo.get("verified") is True
            and bool(photo.get("evidence_url"))
        )
        if photo and not documented:
            item.pop("photo", None)
            removed += 1
    return removed


ARCHIVE_VERSION_FIELDS = (
    "title", "description", "url", "source", "date", "published_at",
    "category", "borough", "location", "local_url", "source_url", "brief", "photo",
    "editorial_verified", "sensitive_media",
)

BOROUGHS = (
    "La Magdalena Contreras", "Álvaro Obregón", "Azcapotzalco",
    "Benito Juárez", "Coyoacán", "Cuajimalpa de Morelos",
    "Cuauhtémoc", "Gustavo A. Madero", "Iztacalco", "Iztapalapa",
    "Miguel Hidalgo", "Milpa Alta", "Tláhuac", "Tlalpan",
    "Venustiano Carranza", "Xochimilco",
)
GENERAL_FEEDS = {
    "Metro": "Metro CDMX",
    "Movilidad": "tráfico cierres viales Ciudad de México",
    "Seguridad": "seguridad Ciudad de México",
    "Cultura": "eventos culturales Ciudad de México",
    "Gobierno": "gobierno Ciudad de México",
    "CDMX": "noticias Ciudad de México",
}
# Cobertura vecinal: buscar el hecho en medios, sin importar posts sin verificar.
LOCAL_EVENT_QUERIES = (
    "CDMX inundaciones encharcamientos lluvias protección civil",
    "CDMX incendio fuga de gas choque emergencia",
    # Accidentes viales: cobertura específica sin excluir hechos con víctimas.
    "CDMX motociclista accidente moto derrape choque",
    "CDMX choque volcadura atropellamiento colisión vial",
    "CDMX accidente carretera motocicleta lesionados fallecidos",
    "CDMX colonias falta de agua cierre vial vecinos",
)
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; CDMXAlMemento/2.0; news aggregator)"}
SOCIAL_SOURCES = {
    "facebook", "instagram", "tiktok", "youtube", "twitter", "x.com", "threads",
    "reddit", "pinterest", "whatsapp", "telegram", "linkedin", "kwai",
}
JUNK = re.compile(r"https?://|www\.|\b(?:bit\.ly|tinyurl\.com|mile\.io|t\.co)/", re.I)
SPACES = re.compile(r"\s+")
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")
# Texto mencionado en un titular: no equivale a la ubicación verificada del incidente.
ALIASES = {
    "La Magdalena Contreras": ("la magdalena contreras", "magdalena contreras"),
    "Álvaro Obregón": ("alvaro obregon",),
    "Azcapotzalco": ("azcapotzalco",),
    "Benito Juárez": ("benito juarez",),
    "Coyoacán": ("coyoacan",),
    "Cuajimalpa de Morelos": ("cuajimalpa de morelos", "cuajimalpa"),
    "Cuauhtémoc": ("cuauhtemoc",),
    "Gustavo A. Madero": ("gustavo a madero", "gustavo a. madero"),
    "Iztacalco": ("iztacalco",),
    "Iztapalapa": ("iztapalapa",),
    "Miguel Hidalgo": ("miguel hidalgo",),
    "Milpa Alta": ("milpa alta",),
    "Tláhuac": ("tlahuac",),
    "Tlalpan": ("tlalpan",),
    "Venustiano Carranza": ("venustiano carranza",),
    "Xochimilco": ("xochimilco",),
}


def clean(value):
    value = re.sub(r"<[^>]*>", "", html.unescape(str(value or "")))
    return SPACES.sub(" ", value).strip()

def normalize_photo_license(photo):
    """Restaura enlaces CC conocidos en fotos históricas de Wikimedia; no adivina licencias."""
    if not isinstance(photo, dict):
        return photo
    normalized = dict(photo)
    if str(normalized.get("licenseUrl") or "").strip():
        return normalized
    source = str(normalized.get("source") or "")
    if not source.startswith("https://commons.wikimedia.org/wiki/File:"):
        return normalized
    license_name = str(normalized.get("license") or "").strip()
    license_url = PHOTO_LICENSE_URLS.get(license_name)
    if license_url:
        normalized["licenseUrl"] = license_url
    return normalized


def fold(value):
    value = unicodedata.normalize("NFKD", clean(value).casefold())
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def outside_cdmx_location(title):
    """Identifica solo hechos con lugar externo inequívoco en el titular."""
    words = " " + fold(title) + " "
    # fold() elimina la puntuación: el verbo "exigen" identifica la segunda
    # cláusula y distingue la protesta en Xalapa de las referencias a Puebla/CDMX.
    if (re.search(r"\bprotest\w*\s+en\s+xalapa\s+exigen\b", words)
            and re.search(r"\b(?:puebla|cdmx|ciudad de mexico)\b", words)):
        return "Xalapa, Veracruz"
    # Un titular turístico sobre fincas de Veracruz puede mencionar CDMX solo
    # como referencia de distancia; eso no convierte el lugar en noticia local.
    if (re.search(r"\bfincas? de cafe de veracruz\b", words)
            and (not re.search(r"\b(?:cdmx|ciudad de mexico)\b", words)
                 or re.search(r"\ba \d+ horas?(?: y media)? de (?:cdmx|ciudad de mexico)\b", words))):
        return "Veracruz"
    # Meganoticias (01-11-2026): esta asamblea de autoridades auxiliares
    # ocurrió en la agencia municipal de Juchitán, Oaxaca, no en la alcaldía
    # homónima de CDMX. La coincidencia exacta evita excluir otras asambleas.
    if (re.search(r"\basamblea comunitaria determina relevo de autoridades auxiliares en alvaro obregon\b", words)
            and not re.search(r"\b(?:cdmx|ciudad de mexico)\b", words)):
        return "Álvaro Obregón, Juchitán, Oaxaca"
    # Mantener titulares que sí mencionen CDMX junto a otras regiones.
    if any(" " + name + " " in words for name in ("cdmx", "ciudad de mexico")):
        return ""
    if " carretera a laredo " in words and " escobedo " in words:
        return "Escobedo, Nuevo León"
    # Estas referencias geográficas son externas, aunque el RSS proceda
    # de una búsqueda sobre la capital. Conservar la noticia en el archivo.
    if " carretera federal 307 " in words:
        return "Carretera federal 307, sureste de México"
    if " madrid sevilla " in words:
        return "España"
    if " en chihuahua " in words:
        return "Chihuahua"
    if " en uruapan " in words:
        return "Uruapan, Michoacán"
    # Un accidente ocurrido en España no es una incidencia vial de CDMX,
    # aunque el medio mencione a personas mexicanas afectadas.
    if re.search(r"\b(?:accidente|choque|descarrilamiento)\b.{0,90}\ben espana\b", words):
        return "España"
    return ""


def outside_cdmx_scope(title):
    return bool(outside_cdmx_location(title))


def identify_location(title, date=None):
    words = " " + fold(title) + " "
    # El Zócalo (Plaza de la Constitución) está en Cuauhtémoc; SEDEMA registra allí la plaza.
    if (" garbage " in words and " zocalo " in words
            and (" cdmx " in words or " ciudad de mexico " in words)):
        return "Cuauhtémoc", (
            "Zócalo (Plaza de la Constitución), alcaldía Cuauhtémoc, Ciudad de México"
        )
    # Infobae confirma la sede de La Zapatilla de Cristal en Utopía Mixiuhca, Iztacalco.
    if " zapatilla de cristal " in words and " ballet " in words:
        return "Iztacalco", (
            "Utopía Mixiuhca, Viaducto Río de la Piedad 6, colonia Granjas México, "
            "Iztacalco, Ciudad de México"
        )
    # Infobae y POSTA coinciden en la sede de la Feria del Pulque y la Barbacoa.
    if " feria " in words and " pulque " in words and " barbacoa " in words:
        return "La Magdalena Contreras", (
            "Explanada de la Alcaldía La Magdalena Contreras, José Moreno Salido s/n, "
            "colonia Barranca Seca, Ciudad de México"
        )
    # La Línea 1 del Cablebús opera entre Indios Verdes y Cuautepec, en Gustavo A. Madero.
    if " cablebus " in words and " linea 1 " in words:
        return "Gustavo A. Madero", "Gustavo A. Madero, Ciudad de México (Línea 1 del Cablebús)"
    # La volcadura del 12 de noviembre ocurrió en Santa María Totoltepec,
    # Toluca; la afectación vial fue hacia CDMX, no dentro de una alcaldía capitalina.
    if (date == "2026-11-12"
            and " paseo tollocan " in words
            and " pipa " in words
            and re.search(r"\b(?:volcadur|vuelc)\w*\b", words)):
        return "", "Santa María Totoltepec, Toluca, Estado de México (fuera de CDMX)"
    if (date in {"2026-11-11", "2026-11-12"}
            and " pipa " in words and " mexico pachuca " in words):
        return "", "Ecatepec, Estado de México (fuera de CDMX)"
    external = outside_cdmx_location(title)
    if external:
        return "", external + " (fuera de CDMX)"
    # El directorio oficial del AICM ubica el aeropuerto en Peñón de los Baños,
    # alcaldía Venustiano Carranza: https://www.aicm.com.mx/contact
    if (re.search(r"\baicm\b", words)
            and re.search(r"\b(?:vuelos?|pasajeros?|aeropuerto|terminal|aeronaves?)\b", words)):
        return "Venustiano Carranza", (
            "Aeropuerto Internacional de la Ciudad de México (AICM), Venustiano Carranza"
        )
    words = " " + fold(title) + " "
    found = []
    for borough, aliases in ALIASES.items():
        for alias in aliases:
            name = fold(alias)
            if " " + name + " " not in words:
                continue
            # Nombres de personajes no son automáticamente ubicaciones.
            # Exigir contexto geográfico para las alcaldías homónimas.
            if borough in ("Cuauhtémoc", "Benito Juárez", "Miguel Hidalgo",
                           "Álvaro Obregón", "Venustiano Carranza", "Gustavo A. Madero"):
                contextual_location = re.search(
                    r"\b(?:alcaldia|demarcacion|colonia|zona|delegacion|"
                    r"en la alcaldia|en la colonia|en|hacia|desde)\s+(?:de\s+)?"+re.escape(name)+r"\b",
                    words,
                )
                ranked_alcaldia = re.search(
                    r"\b" + re.escape(name) + r"\s+es\s+la\s+"
                    r"(?:primera|segunda|tercera|cuarta|quinta|sexta|septima|octava|novena|decima|\d+\.?)\s+alcaldia\b",
                    words,
                )
                if not (contextual_location or ranked_alcaldia):
                    continue
            found.append(borough)
            break
    # Si nombra varias demarcaciones no elegir una como lugar de los hechos.
    if len(found) == 1:
        return found[0], found[0] + " (mencionada en el titular)"
    if any(" " + x + " " in words for x in (
        "cdmx", "ciudad de mexico", "capital del pais"
    )):
        return "", "Ciudad de México (sin alcaldía identificada)"
    return "", "Ubicación no indicada por el titular"


def headline_has_cdmx_signal(title):
    """Exige una referencia local en el titular; la búsqueda RSS no basta.

    Google News puede devolver noticias de Chihuahua, Michoacán o España al
    buscar «Metro CDMX». Los titulares ambiguos permanecen en el histórico,
    pero no se presentan como noticias de la capital sin contexto comprobable.
    """
    if outside_cdmx_scope(title):
        return False
    words = " " + fold(title) + " "
    anchors = (
        "cdmx", "ciudad de mexico", "capital del pais", "metrobus",
        "cablebus", "ecobici", "tren suburbano", "eje central",
        "paseo de la reforma", "circuito interior", "aicm",
        "autodromo hermanos rodriguez", "central de abasto",
        "tepito",
    )
    if any(" " + anchor + " " in words for anchor in anchors):
        return True
    borough, _ = identify_location(title)
    return bool(borough)


def local_for_homepage(article):
    title = article.get("title", "")
    if is_hoy_tamaulipas_paty_chio_assembly(article):
        return False
    return (not outside_cdmx_scope(title)
            and (article.get("editorial_verified") is True
                 or headline_has_cdmx_signal(title)))


def allowed(source):
    name = clean(source).lower()
    return bool(name) and not any(
        s == name or s in name.split() for s in SOCIAL_SOURCES
    ) and not any(
        x in name for x in ("facebook.com", "instagram.com", "youtube.com", "tiktok.com", "x.com")
    )


def normalize_title(title, source):
    title = clean(title)
    if source and title.lower().endswith(" - " + source.lower()):
        title = title[: -(len(source) + 3)].strip()
    return title


def valid_link(url, editorial_verified=False):
    parts = urllib.parse.urlparse(str(url))
    if parts.scheme != "https" or parts.username or parts.password:
        return False
    if parts.hostname == "news.google.com":
        return True
    # Enlaces externos adicionales: exclusivamente fichas revisadas en el repositorio.
    return editorial_verified is True and parts.hostname in CURATED_HOSTS and bool(parts.path.strip("/"))


def published_datetime(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.astimezone(timezone.utc) if parsed.tzinfo else None
    except (ValueError, OverflowError, TypeError):
        return None


def is_elsol_animal_abuse_complaints(article):
    title = fold(article.get("title"))
    return (
        str(article.get("date") or "")[:10] == "2026-11-15"
        and fold(article.get("source")) == "el sol de mexico"
        and "15 colonias de 6 alcaldias concentran denuncias por maltrato animal" in title
    )


def is_la_prensa_prehospital_care(article):
    title = fold(article.get("title"))
    return (
        str(article.get("date") or "")[:10] == "2026-11-15"
        and "atencion prehospitalaria" in title
        and "ops oms" in title
        and "prueba piloto" in title
        and ("tres am" in title or "tres ambulancias" in title)
    )


def is_la_prensa_financial_inclusion_story(article):
    """Identifica el artículo de La Prensa sobre concentración económica e inclusión financiera en CDMX."""
    title = fold(article.get("title"))
    return (
        str(article.get("date") or "")[:10] == "2026-11-17"
        and "cuatro alcaldias concentran" in title
        and re.search(r"\b77\s*4 por ciento\b", title) is not None
        and "valor economico de cdmx" in title
        and ("la prensa" in title or fold(article.get("source")) == "el sol de mexico")
    )



def is_la_prensa_nancy_nunez_budget_story(article):
    """Identifica la nota de La Prensa sobre la solicitud presupuestal de Azcapotzalco para 2027."""
    title = fold(article.get("title"))
    return (
        str(article.get("date") or "")[:10] == "2026-11-17"
        and "nancy nunez" in title
        and "azcapotzalco" in title
        and "2027" in title
    )

def is_diario_morelos_mexico_acapulco_traffic(article):
    title = fold(article.get("title"))
    source = fold(article.get("source"))
    return (
        source == "diario de morelos"
        and "trafico intenso" in title
        and "mexico acapulco" in title
        and "rumbo a cdmx" in title
    )


def category_by_headline(title, feed_category, source=""):
    """Corrige etiquetas RSS evidentes sin inventar ubicaciones o hechos."""
    normalized = fold(title)
    normalized_source = fold(source)
    # Los bloqueos y cierres en Eje Central son incidencias de movilidad, no seguridad.
    if re.search(r"\b(?:bloqueos?|cierres?)\b", normalized) and re.search(r"\beje central\b", normalized):
        return "Movilidad"
    # Las iniciativas y controversias sobre regulación de rentas/vivienda son Gobierno,
    # no Seguridad, aunque el RSS las haya incluido en un canal de seguridad.
    if re.search(r"\b(?:ley de rentas|rentas justas|regular las rentas|regulacion de rentas|topar los alquileres|control de alquileres)\b", normalized):
        return "Gobierno"
    # El asunto central de un presupuesto o gasto público es gestión de Gobierno,
    # aunque el titular mencione seguridad o movilidad como destino de los recursos.
    if re.search(r"\b(?:presupuesto|presupuestal|paquete economico|gasto publico)\b|\ba donde ira el dinero\b", normalized):
        return "Gobierno"
    if (re.search(r"\bafectaciones viales\b", normalized) and re.search(r"\b(?:protestas|rodadas|eventos masivos)\b", normalized)):
        return "Movilidad"
    if is_diario_morelos_mexico_acapulco_traffic({"title": title, "source": source}):
        return "Movilidad"
    if is_debate_ruta_maiz_topilejo({"title": title, "source": source}):
        return "Movilidad"
    # Correcciones editoriales: salud, espacios públicos, UTOPÍAS y transporte no son Metro.
    if re.search(r"\b(?:salud|espacios? publicos?|utopias?|transporte)\b", normalized) and re.search(r"\btlalpan\b", normalized):
        return "Gobierno"
    # Los ataques armados, amenazas o agresiones contra repartidores son Seguridad,
    # aunque el titular también mencione repartidores o movilidad.
    if (
        re.search(r"\b(?:repartidor(?:es|as)?|entregas? por aplicacion|motociclistas? repartidores?)\b", normalized)
        and re.search(r"\b(?:ataques? armados?|arma|armado|amenaz\w*|vandaliz\w*|asalto|agresion|homicidio|balacera|vecino armado)\b", normalized)
    ):
        return "Seguridad"
    # Repartidores y entregas por aplicación son movilidad, aunque el RSS los marque como CDMX.
    if re.search(r"\b(?:repartidor(?:es|as)?|entregas? por aplicacion|motociclistas? repartidores?)\b", normalized):
        return "Movilidad"
    # Alertas por ozono/contingencia son Medio Ambiente, no Cultura ni CDMX genérico.
    if re.search(r"\b(?:alerta|contingencia) ambiental\b|\bozono\b", normalized):
        return "Medio Ambiente"
    # El desabasto y el tandeo son servicios públicos; no deben quedar como CDMX genérico.
    if re.search(r"\b(?:carecen de agua|falta de agua|sin agua|tandeo|desabasto de agua|corte de agua|suspension de agua)\b", normalized):
        return "Servicios"
    # Las aulas digitales y los informes de SECTEI son gestión pública educativa.
    if re.search(r"\b(?:sectei|aulas? digitales?)\b", normalized):
        return "Gobierno"
    if re.search(r"\b(?:bolsas? plasticas?|residuos? plasticos?)\b", normalized):
        return "Medio Ambiente"
    if re.search(r"\b15 colonias de 6 alcaldias concentran denuncias por maltrato animal\b", normalized):
        return "Medio Ambiente"
    if re.search(r"\b(?:atencion prehospitalaria|sismedi911)\b", normalized):
        return "Servicios"
    # Delitos y detenciones no deben heredar una categoría de Metro o CDMX
    # por el feed RSS: robos, secuestros y maltrato animal son Seguridad.
    if re.search(
        r"\b(?:abuso sexual|violencia sexual|agresion sexual|acoso sexual|"
        r"abusador(?:es)? sexual(?:es)?|maltratador(?:es)?(?: de animales?)?|"
        r"maltrato animal|crueldad animal|robo|robos|roban|robado|robada|robaron|robar|"
        r"asalt\w*|captur\w*|crimen(?:es)?|complice|extorsion\w*|secuestro|secuestrad[oa]s?|"
        r"privacion(?: ilegal)? de (?:la )?libertad)\b",
        normalized,
    ):
        return "Seguridad"
    # Categorías editoriales que el RSS ha heredado de forma incorrecta.
    if re.search(r"\b(?:garbage|shirley manson)\b", normalized):
        return "Cultura"
    if re.search(r"\b(?:pokemon go|k/da|wild rift|league of legends|riot games)\b", normalized):
        return "Cultura"
    # Los cursos de manejo defensivo y preventivo son capacitación de movilidad y seguridad vial.
    if re.search(r"\b(?:manejo defensivo|manejo preventivo|conduccion segura)\b", normalized):
        return "Movilidad"
    if re.search(r"\b(?:motos electricas|bicis y scooters|scooters? electricos?|monopatines? electricos?|vehiculos motorizados electricos personales|vemepe|vep)\b", normalized):
        return "Movilidad"
    if re.search(r"\b(?:feria (?:del )?empleo|feria de empleo|vacantes?|reclutamiento|bolsa de trabajo)\b", normalized):
        return "Servicios"
    if re.search(r"\b(?:feria de mujeres emprendedoras|mujeres emprendedoras|emprendimiento femenino)\b", normalized):
        return "Servicios"
    if (re.search(r"\b(?:aeropuerto|aicm)\b", normalized)
            and re.search(r"\b(?:vuelos?|afectaciones?|salidas?|llegadas?)\b", normalized)):
        return "Movilidad"
    if re.search(
        r"\b(?:cierre|suspension|restriccion)\b.{0,40}\b(?:aereo|espacio aereo|vuelos?|pasajeros?)\b",
        normalized,
    ):
        return "Movilidad"
    if (re.search(r"\bmercados?\b", normalized)
            and re.search(r"\b(?:recibiran|un millon de pesos|mejorar sus instalaciones|inversion|recursos)\b", normalized)):
        return "Gobierno"
    if (re.search(r"\bc5\b", normalized)
            and re.search(r"\b(?:camaras?|vigilar|vigilara|vigilancia)\b", normalized)):
        return "Seguridad"
    # El RSS de El Universal acortó el titular de esta agenda de movilizaciones;
    # la nota sindicada confirma posibles afectaciones viales en la ciudad.
    if (
        normalized_source == "el universal"
        and re.search(r"\bssc preve diversas movilizaciones en cdmx este domingo\b", normalized)
    ):
        return "Movilidad"
    if (
        re.search(r"\bmarchas?\b", normalized)
        and re.search(r"\b(?:colaps\w*|trafico|puntos de partida|cierres?|bloqueos?)\b", normalized)
    ):
        return "Movilidad"
    # Conciertos, teatro, intérpretes, estrenos y alfombras de cine pertenecen a Cultura.
    if re.search(
        r"\b(?:obras? de teatro|cartelera teatral|funciones? de teatro|cantantes?|cantautores?|canta|cantar|gira musical|canciones? ineditas|musica en vivo|"
        r"teatro metropolitan|alfombra|premiere|estreno|reparto|actores?|actrices?)\b",
        normalized,
    ):
        return "Cultura"
    # Las noticias sobre infraestructura escolar no deben heredar la categoría Metro del RSS.
    if re.search(
        r"\b(?:educacion|educativo|educativa|infraestructura escolar|infraestructura en primarias?|"
        r"primarias?|secundarias?|preparatorias?|planteles? escolares?|domos? escolares?|madres? de familia)\b",
        normalized,
    ):
        return "CDMX"
    # Las jornadas de adopción son información de la ciudad, no del Metro.
    if re.search(r"\b(?:caravana de adopcion|adopcion de mascotas|perritos? rescatados buscan hogar)\b", normalized):
        return "CDMX"
    # Los asuntos del Congreso y del Plan General de Desarrollo son Gobierno.
    if re.search(
        r"\b(?:congreso capitalino|congreso(?: de la| de)? cdmx|congreso de la ciudad de mexico|"
        r"asamblea legislativa|plan general de desarrollo)\b",
        normalized,
    ):
        return "Gobierno"
    # El Anexo 31 y el presupuesto federal de cuidados son materia de Gobierno.
    if re.search(r"\bpresupuesto de cuidados 2027\b", normalized):
        return "Gobierno"
    if (re.search(r"\bautopista\s+57\b", normalized)
            and re.search(r"\b(?:detenida|cerrada|bloqueada|filas?|trafico|accidentes?)\b", normalized)):
        return "Movilidad"
    # Las explosiones y fugas de gas son emergencias de Seguridad, no CDMX genérico.
    if re.search(
        r"\b(?:explosion(?:es)? de (?:un )?tanque de gas|explosion(?:es)? de gas|fugas? de gas|incendios?|estalla\s+(?:un\s+)?tanque(?:\s+de\s+gas)?)\b",
        normalized,
    ):
        return "Seguridad"
    # La agenda de NFL y fútbol americano en CDMX es deportiva, no del Metro.
    if re.search(r"\b(?:nfl|futbol americano|san francisco 49ers|minnesota vikings)\b", normalized):
        if re.search(r"\b(?:cierres? viales?|calles? cerradas?|trafico|congestionamiento|desvios?|rutas? alternas?|alternativas? viales?)\b", normalized):
            return "Movilidad"
        return "CDMX"
    # El automovilismo es deporte, no un aviso de tránsito ni del Metro.
    # Solo sus cierres y afectaciones viales pertenecen a Movilidad.
    if re.search(r"\b(?:formula 1|gp ciudad de mexico|gran premio|nascar)\b", normalized):
        if re.search(
            r"\b(?:cierres? viales?|calles? cerradas?|trafico|congestionamiento|"
            r"desvios?|rutas? alternas?|alternativas? viales?|transporte publico|"
            r"estacionamientos?)\b", normalized
        ):
            return "Movilidad"
        return "CDMX"
    # Los planes de electrificación del transporte público son materia de Movilidad.
    if (re.search(r"\b(?:transporte(?: publico)?|movilidad)\b", normalized)
            and re.search(r"\b(?:electrico|electrica|electrificacion)\b", normalized)):
        return "Movilidad"
    # La vigilancia y el alumbrado reportados por una alcaldía son asuntos de Seguridad.
    if (re.search(r"\b(?:vigilancia|alumbrado|luminarias?|vigilad[oa]s?)\b", normalized)
            and re.search(r"\b(?:tabe|miguel hidalgo)\b", normalized)):
        return "Seguridad"
    # Los festivales de cine pertenecen a Cultura.
    if re.search(r"\b(?:cine de barrio|festival(?: de)? cine)\b", normalized):
        return "Cultura"
    # Los avisos operativos del Cablebús pertenecen a Movilidad, no a CDMX genérico.
    if re.search(r"\bcablebus\b", normalized):
        return "Movilidad"
    # El estado del Metrobús pertenece a Movilidad, no a la categoría general.
    if re.search(r"\bmetrobus\b", normalized):
        return "Movilidad"
    # Fotogenia es un festival cultural; no debe quedarse en CDMX genérico.
    if re.search(r"\bfotogenia\b", normalized):
        return "Cultura"
    # El balance de cinco años de Mauricio Tabe describe gestión de una alcaldía, no un incidente de Seguridad.
    if (re.search(r"\btabe\b", normalized)
            and re.search(r"\b(?:cinco anos de cambio|cinco anos de gobierno|quinto balance|quinto informe de gobierno)\b", normalized)):
        return "Gobierno"
    # Las declaraciones del alcalde de Coyoacán sobre cambios en la demarcación son materia de Gobierno.
    if (re.search(r"\bgiovani gutierrez\b", normalized)
            and re.search(r"\b(?:cambiado|mejorado|rostro)\b", normalized)):
        return "Gobierno"
    # Los informes de la Contraloría sobre fiscalización son materia de Gobierno.
    if re.search(r"\bcontraloria\b", normalized):
        return "Gobierno"
    # Los operativos de autoridades en Plaza Meave son asuntos de Seguridad.
    if (re.search(r"\bplaza meave\b", normalized)
            and re.search(r"\b(?:operativo|decomis\w*|incaut\w*|aseguran|mercancia apocrifa|pirateria)\b", normalized)):
        return "Seguridad"
    # Los decomisos de autopartes vinculados al robo de vehículos son Seguridad.
    if (re.search(r"\b(?:decomis\w*|incaut\w*|asegur\w*)\b", normalized)
            and re.search(r"\b(?:autopartes|piezas de autos|robo de autos|vehiculos robados)\b", normalized)):
        return "Seguridad"
    # Los comunicados de la SSC sobre operativos y despliegues policiales
    # son Seguridad aunque el RSS los haya recogido en el feed del Metro.
    if (
        re.search(r"\b(?:ssc|secretaria de seguridad ciudadana)\b", normalized + " " + normalized_source)
        and re.search(r"\b(?:operativo|vigilancia|despliegue|policias?)\b", normalized)
    ):
        return "Seguridad"
    # Los recortes presupuestales de apoyos públicos a población LGBTTTIQ+ son decisiones de Gobierno.
    if (feed_category in {"CDMX", "Gobierno"}
            and re.search(r"\b(?:lgbtttiq|lgbtq?|diversidad sexual)\b", normalized)
            and re.search(r"\b(?:recorta|recorte|reduce|reduccion|disminuye|apoyo|presupuesto|beneficiarios|programa social|accion social)\b", normalized)):
        return "Gobierno"
    # Un comunicado del EZLN sobre el gobierno no es una incidencia del Metro.
    if (re.search(r"\bezln\b", normalized)
            and re.search(r"\b(?:buscadoras?|gobierno|movilizacion)\b", normalized)):
        return "Gobierno"
    # Las visitas de Día de Muertos no son delitos por mencionar "saldo blanco".
    if (re.search(r"\bdia de muertos\b", normalized)
            and re.search(r"\b(?:visitantes?|saldo blanco|conmemoracion)\b", normalized)
            and not re.search(r"\b(?:homicidio|ataques? armados?|balacera)\b", normalized)):
        return "Cultura"
    # Los grupos criminales son materia de seguridad, aunque el RSS use CDMX.
    if (feed_category in {"CDMX", "Gobierno"}
            and re.search(r"\b(?:grupos? criminales?|organizaciones? criminales?|crimen organizado)\b", normalized)):
        return "Seguridad"
    # Robos de infraestructura y bienes no deben quedarse como CDMX genérico.
    if (feed_category in {"CDMX", "Gobierno", "Cultura"}
            and re.search(r"\b(?:robo|robos|roban|robado|robada|robaron|robar)\b", normalized)
            and re.search(r"\b(?:cable|alumbrado|vehiculo|vehiculos|auto|autopartes|celular|casa|vivienda|negocio|comercio|mercancia|tienda|dinero|joyas|equipo|carga|medidor|tuberia|materiales)\b", normalized)):
        return "Seguridad"
    # Una agresión violenta no es Cultura por mencionar el Día de Muertos.
    if (feed_category in {"CDMX", "Gobierno", "Cultura"}
            and re.search(r"\b(?:ejecutan|ejecutad\w*|ejecucion|ataques? armados?|balacera|asesina(?:n)? a|asesinad\w*|asesinato)\b", normalized)):
        return "Seguridad"
    # Las agresiones por disparos se clasifican como Seguridad aunque el RSS diga CDMX.
    if (feed_category in {"CDMX", "Gobierno", "Cultura"}
            and re.search(r"\b(?:balead\w*|balear\w*|balean|baleo)\b", normalized)):
        return "Seguridad"
    # La regulación y el diálogo institucional con repartidores siguen siendo movilidad.
    # El titular puede no mencionar una marcha o bloqueo, pero el tema central es el transporte.
    if (re.search(r"\b(?:repartidores?|conductores? de aplicacion)\b", normalized)
            and re.search(r"\b(?:gobierno|regulacion|dialogar|reunion)\b", normalized)):
        return "Movilidad"
    # Las movilizaciones de repartidores y conductores son Movilidad,
    # salvo cuando el titular describe una amenaza o agresión concreta.
    if re.search(r"\b(?:repartidores?|conductores? de aplicacion)\b", normalized):
        security_signal = re.search(
            r"\b(?:arma|armado|ataques? armados?|amenaz\w*|vandaliz\w*|robo|asalto|detienen|homicidio|balacera|agresion)\b",
            normalized,
        )
        movement_signal = re.search(
            r"\b(?:movilizacion(?:es)?|manifestacion(?:es)?|protest\w*|bloque(?:o|os|a|an|aron|ando|ado|ada|ados|adas|ar)|toman|calles? cerraran|afectacion vial)\b",
            normalized,
        )
        if security_signal:
            return "Seguridad"
        if movement_signal:
            return "Movilidad"
    # Manifestaciones, plantones y concentraciones anunciadas no son delitos.
    if (re.search(r"\bmovilizaciones\b", normalized)
            and re.search(r"\b(?:hoy|plantones|concentraciones|bloqueos|marchas)\b", normalized)
            and not re.search(r"\b(?:ataques? armados?|balacera|detienen|homicidio)\b", normalized)):
        return "Movilidad"
    # Una Catrina monumental y su récord pertenecen a la agenda cultural.
    if (re.search(r"\bcatrina\b", normalized)
            and re.search(r"\b(?:monumental|record guinness|zocalo)\b", normalized)
            and not re.search(r"\b(?:ataques? armados?|balacera|detienen)\b", normalized)):
        return "Cultura"
    # Manifestaciones y plantones con calles u horarios afectados son movilidad.
    if (re.search(r"\b(?:manifestaciones|plantones|marchas)\b", normalized)
            and re.search(r"\b(?:calles|afectadas|afectacion|horarios|bloqueos)\b", normalized)):
        return "Movilidad"
    # Las marchas y concentraciones anunciadas son información vial, no un delito.
    if (re.search(r"\bmarchas?\b.*\b(?:hoy|noviembre|bloqueos?|concentraciones?)\b", normalized)
            and not re.search(r"\b(?:detienen|policias?|operativo policial|balacera|ataques? armados?)\b", normalized)):
        return "Movilidad"
    # Etiquetas editoriales inequívocas aunque el feed general use "CDMX".
    if (feed_category in {"CDMX", "Gobierno"}
            and re.search(r"\b(?:matan a balazos|asesinan a|homicidio|condenad[oa]s?|condenan|prision)\b", normalized)):
        return "Seguridad"
    if (re.search(r"\b(?:gran desfile de dia de muertos|desfile de catrinas)\b", normalized)
            and not re.search(r"\b(?:policias?|detienen|seguridad|operativo)\b", normalized)):
        return "Cultura"
    if re.search(r"\bcolectivo de busqueda\b.*\bbloquea(?:n)? avenida\b", normalized):
        return "Movilidad"
    if re.search(r"\b(?:fallece motociclista|muere motociclista|motociclistas? fallecidos?)\b", normalized):
        return "Movilidad"
    # Secuestros y privaciones de la libertad son Seguridad aunque el RSS diga CDMX.
    if re.search(r"\b(?:secuestro|secuestrador(?:es)?|secuestrad[oa]s?|privacion de la libertad)\b", normalized):
        return "Seguridad"
    # Los delitos contra empresas, comercios y negocios pertenecen a Seguridad.
    if re.search(r"\bdelitos?\s+(?:contra|a)\s+(?:empresas?|comercios?|negocios?)\b", normalized):
        return "Seguridad"
    # Una muerte por atropellamiento o arrastre de un tráiler es un siniestro vial.
    if (re.search(r"\b(?:muere|murio|fallece|fallecio)\b", normalized)
            and re.search(r"\b(?:arrastrad\w*|atropellad\w*|arrollad\w*)\b", normalized)
            and re.search(r"\b(?:trailer|tractocamion|camion)\b", normalized)):
        return "Movilidad"
    # Los trenes interurbanos y sus obras son información de Movilidad.
    if (re.search(r"\b(?:tren|ferrocarril)\b", normalized)
            and re.search(r"\b(?:pachuca|guadalajara)\b", normalized)):
        return "Movilidad"
    # Una detención de personas es seguridad, aunque el RSS venga de Gobierno.
    # Exigir "a" y una referencia humana evita confundirla con obras detenidas.
    if (feed_category in {"Gobierno", "CDMX"}
            and re.search(r"\b(?:caen\s+(?:\d+|un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|varios|varias|hombres|mujeres|personas)|(?:detienen|arrestan|capturan|aprehenden)\s+a\s+(?:\d+|un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|varios|varias|hombre|mujer|sujeto|individuo|persona|joven|menor|personas|hombres|mujeres))\b", normalized)):
        return "Seguridad"
    # Una ley de movilidad es un asunto vial aunque el RSS la clasifique como Seguridad.
    if re.search(r"\bley de movilidad\b", normalized):
        return "Movilidad"
    # La restricción vehicular sigue siendo Movilidad aunque el titular mencione festividades.
    if re.search(r"\bhoy no circula\b", normalized):
        return "Movilidad"
    if re.search(r"\b(?:muevete en bici|paseo dominical|bicicletas?|ciclistas?|ciclismo|ciclovias?|ecobici|cicloton)\b", normalized):
        return "Movilidad"
    # Las marchas de motociclistas son movilidad aunque el RSS provenga del feed del Metro.
    if (re.search(r"\b(?:motociclistas?|motocicletas?|motos?)\b", normalized)
            and re.search(r"\b(?:march\w*|movilizacion(?:es)?|concentraciones?|rodada|bloqueos?)\b", normalized)):
        return "Movilidad"
    # Los cierres y rutas alternas son movilidad, no operativos policiales.
    # Evitar imágenes de patrullas cuando un feed de Seguridad incluye tráfico.
    if (re.search(r"\b(?:calles cerradas|cierres? vial(?:es)?|alternativas? vial(?:es)?|rutas? alternas?|desvios? vial(?:es)?)\b", normalized)
            and not re.search(r"\b(?:balacera|homicidio|asalto|delito|detenidos?|detienen|persecucion policial)\b", normalized)):
        return "Movilidad"
    # Distinguir siniestros viales de delitos, aunque provengan de otro feed RSS.
    if re.search(r"\b(?:accidentes?|choques?|chocar|chocan|chocaron|choco|colisiones?|volcaduras?|vuelc\w*|atropell\w*|arroll\w*|derrap\w*|percances? viales?|siniestros? viales?)\b", normalized):
        if re.search(r"\b(?:homicidio|balacera|asalto|atentado|delito|persecucion policial)\b", normalized):
            return "Seguridad"
        return "Movilidad"
    if (feed_category == "Seguridad"
            and re.search(r"\b(?:robot|robots|robotica|robotico|roboticos)\b", normalized)
            and not re.search(r"\b(?:policias?|patrullas?|fiscalia|delito|detenidos?)\b", normalized)):
        return "CDMX"
    # Si el titular identifica expresamente al Gobierno de la Ciudad de México,
    # clasificarlo como Gobierno aunque el RSS lo haya agrupado en CDMX.
    # Las reglas específicas de Seguridad y Movilidad anteriores conservan prioridad.
    if (feed_category in {"CDMX", "Gobierno"}
            and re.search(r"\bgobierno de la ciudad de mexico\b", normalized)):
        return "Gobierno"
    # La agenda de artes escénicas y gastronomía no debe heredar etiquetas de Metro o CDMX.
    if re.search(r"\b(?:ballet|danza clasica|cirque du soleil|feria (?:regional )?del pulque|pulque y la barbacoa)\b", normalized):
        return "Cultura"
    # La captación pluvial y los programas de ecotecnias son iniciativas ambientales,
    # no pronósticos meteorológicos por mencionar agua de lluvia.
    if re.search(
        r"\b(?:captar agua de lluvia|captacion de agua de lluvia|captacion de lluvia|"
        r"calentadores solares|captacion pluvial|cosecha de lluvia|casa ecologica|ecotecnias?)\b",
        normalized,
    ):
        return "Medio Ambiente"
    # Los avisos meteorológicos, el frío y la calidad del aire pertenecen a Medio Ambiente.
    if re.search(
        r"\b(?:alerta por diluvio|alerta por lluvias?|alerta (?:amarilla|naranja) por frio|alerta por frio|frente frio|heladas?|"
        r"peor oxigeno|calidad del aire|contaminacion (?:del aire|atmosferica)|contaminantes? atmosfericos?)\b",
        normalized,
    ):
        return "Medio Ambiente"
    if re.search(r"\b(?:especismo|discriminacion animal|derechos de los animales|bienestar animal|proteccion animal|defensores de animales|explotacion animal|veganismo)\b", normalized):
        return "Medio Ambiente"
    return feed_category


def is_vc_two_motorcyclists_crash(article):
    """Reconoce las coberturas del mismo accidente ocurrido el 13-11-2026."""
    title = fold(article.get("title", ""))
    date = str(article.get("date") or "")
    return (
        date in {"2026-11-13", "2026-11-14"}
        and bool(re.search(r"\bmueren dos motociclistas\b", title))
        and bool(re.search(r"\bvenustiano carranza\b", title))
        and bool(re.search(r"\b(?:choque|chocar|accidente vial)\b", title))
    )


def is_hoy_tamaulipas_paty_chio_assembly(article):
    """Reconoce la asamblea de El Mante publicada originalmente el 10-12-2025."""
    return (
        fold(article.get("source", "")) == "hoy tamaulipas"
        and fold(article.get("title", "")) == fold(
            "Participa Patty Chio en Primera Asamblea de Seguridad Publica Municipal en CDMX"
        )
    )


def is_tlalpan_perrita_rescue(article):
    """Reconoce la nota sindicada del rescate de una perrita en Tlalpan (13-11-2026)."""
    title = fold(article.get("title", ""))
    return (
        str(article.get("date") or "") == "2026-11-13"
        and bool(re.search(r"\brescatan a perrita por presunto maltrato animal en tlalpan\b", title))
    )


def is_nplus_azcapotzalco_double_homicide(article):
    """Reconoce dos publicaciones de N+ sobre el mismo doble homicidio (13-11-2026)."""
    title = fold(article.get("title", ""))
    known_titles = {
        fold("Asesinan a Un Hombre y Un Niño de 10 Años en Alcaldía Azcapotzalco, en la CDMX"),
        fold("Asesinan a Balazos a un Hombre y a un Menor de 10 años en Azcapotzalco"),
    }
    return (
        fold(article.get("source", "")) == "n"
        and str(article.get("date") or "") == "2026-11-13"
        and title in known_titles
    )


def standardize(article):
    """Relee noticias antiguas sin inventar la hora que no venía en el RSS."""
    if not isinstance(article, dict):
        return None
    title = clean(article.get("title"))[:320]
    url = article.get("url")
    curated = article.get("editorial_verified") is True
    source = clean(article.get("source"))[:110]
    date = str(article.get("date", ""))
    published = published_datetime(article.get("published_at"))
    if published:
        date = published.astimezone(MX).date().isoformat()
    # El RSS de Google News suele entregar published_at sin un campo date.
    # Normalizar primero la fecha local permite identificar la edición original de ESTO.
    if is_esto_49ers_fan_story({"title": title, "source": source, "date": date}):
        source = "ESTO"
    if is_hoy_tamaulipas_paty_chio_assembly({"title": title, "source": source}):
        # El RSS volvió a publicar una nota de 2025 como si fuera nueva.
        # La fuente original identifica el 10 de diciembre de 2025 como fecha real.
        published = datetime.fromisoformat(HOY_TAMAULIPAS_PATTY_CHIO_PUBLISHED_AT).astimezone(timezone.utc)
        date = published.astimezone(MX).date().isoformat()
    if is_la_prensa_prehospital_care({"title": title, "date": date}):
        title = "CDMX busca modernizar la atención prehospitalaria con plataforma digital de la OPS/OMS; inicia prueba piloto con tres ambulancias"
        source = "La Prensa"
    if is_la_prensa_financial_inclusion_story({"title": title, "source": source, "date": date}):
        # Google News etiquetó esta publicación de OEM como El Sol de México,
        # pero el titular y la página original identifican a La Prensa.
        source = "La Prensa"
    if is_la_prensa_nancy_nunez_budget_story({"title": title, "date": date}):
        source = "La Prensa"
    if not title or not valid_link(url, curated) or not DAY_RE.fullmatch(date):
        return None
    try:
        datetime.fromisoformat(date)
    except ValueError:
        return None
    borough, location = identify_location(title, date)
    if is_voxpopuli_belinda_karol_g_story({"title": title, "source": source, "date": date}):
        borough = ""
        location = "Estadio GNP Seguros, Ciudad de México (sede indicada por Vox Populi)"
    if is_diario_morelos_mexico_acapulco_traffic({"title": title, "source": source}):
        borough = ""
        location = "Autopista México-Acapulco (tramo y puntos afectados no precisados en el RSS)"
    if is_diario_basta_alvaro_obregon_water_shortage({"title": title, "source": source, "date": date}):
        borough = "Álvaro Obregón"
        location = (
            "Tlacoyaque, Barrio Tlacoyaque, Ampliación Tlacoyaque y La Angostura, "
            "alcaldía Álvaro Obregón, Ciudad de México (según Diario Basta!)"
        )
    if is_elsol_mexico_queretaro_trailer_rollover({"title": title, "source": source, "date": date}):
        borough = ""
        location = "Autopista México-Querétaro, km 55, dirección a Ciudad de México (municipio no confirmado)"
    if is_infobae_vite_balu_story({"title": title, "source": source, "date": date}):
        borough = "Venustiano Carranza"
        location = "Colonia Centro, alcaldía Venustiano Carranza, Ciudad de México (según Infobae)"
    if is_imer_animal_rights_march({"title": title, "source": source, "date": date}):
        borough = ""
        location = (
            "Ciudad de México; la marcha concluyó en el Palacio de Bellas Artes, Cuauhtémoc "
            "(ruta completa no indicada)"
        )
    if is_codigoqro_ignacio_detention({"title": title, "source": source, "date": date}):
        # Los hechos investigados ocurrieron en Cuauhtémoc; la detención fue en Querétaro.
        borough = "Cuauhtémoc"
        location = (
            "Cuauhtémoc, Ciudad de México (hechos investigados en 2016); "
            "detención en Querétaro, Querétaro"
        )
    if is_elsol_women_defensive_driving_workshop({"title": title, "source": source, "date": date}):
        borough = "Gustavo A. Madero"
        location = (
            "Gustavo A. Madero, Ciudad de México "
            "(alcaldía indicada por El Sol de México; sede exacta no indicada)"
        )
    if is_infobae_ballet_zapatilla({"title": title, "source": source, "date": date}):
        borough = "Iztacalco"
        location = (
            "Utopía Mixiuhca, Viaducto Río de la Piedad 6, colonia Granjas México, "
            "Iztacalco, Ciudad de México"
        )
    elif is_infobae_maria_leon_concert({"title": title, "source": source, "date": date}):
        borough = ""
        location = "Teatro Metropólitan, Ciudad de México"
    elif is_pulque_barbacoa_fair({"title": title, "date": date}):
        borough = "La Magdalena Contreras"
        location = (
            "Explanada de la Alcaldía La Magdalena Contreras, José Moreno Salido s/n, "
            "colonia Barranca Seca, Ciudad de México"
        )
    if is_coyotepec_highway_crash({"title": title, "source": source, "date": date}):
        borough = ""
        location = "Coyotepec, Estado de México (fuera de CDMX)"
    if is_san_juan_del_rio_autopista57_closure({"title": title, "source": source, "date": date}):
        borough = ""
        location = "San Juan del Río, Querétaro (fuera de CDMX)"
    if is_huixtla_migrant_caravan({"title": title, "source": source, "date": date}):
        borough = ""
        location = "Huixtla, Chiapas (fuera de CDMX)"
    if is_vc_fatal_trailer_incident({"title": title, "source": source, "date": date}):
        borough = "Venustiano Carranza"
        location = "Venustiano Carranza, Ciudad de México"
    normalized_title = "".join(
        ch for ch in unicodedata.normalize("NFKD", title)
        if not unicodedata.combining(ch)
    ).casefold()
    if "tren" in normalized_title and "pachuca" in normalized_title:
        borough = ""
        location = "Ruta CDMX–Pachuca (estación o tramo exacto no indicado)"
    elif "tren" in normalized_title and "guadalajara" in normalized_title:
        borough = ""
        location = "Proyecto ferroviario CDMX–Guadalajara (tramo de obra no indicado)"
    if ("busqueda metropolitana" in normalized_title
            and "morelos" in normalized_title and "edomex" in normalized_title):
        borough = ""
        location = "Ámbito metropolitano: Morelos, CDMX y Estado de México (sede no indicada)"
    if is_infobae_tlalpan_animal_abuse({"title": title, "source": source, "date": date}):
        borough = "Tlalpan"
        location = "Tlalpan (confirmada en la nota original)"
    if is_radio_formula_casa_ecologica({"title": title, "source": source, "date": date}):
        borough = "Álvaro Obregón"
        location = "Santa Rosa Xochiac, alcaldía Álvaro Obregón, Ciudad de México"
    category = article.get("category") if article.get("category") in GENERAL_FEEDS else "CDMX"
    category = category_by_headline(title, category, source)
    result = {
        "title": title,
        "description": "",
        "url": url,
        "source": source or "Medio externo",
        "date": date,
        "published_at": published.isoformat(timespec="seconds").replace("+00:00", "Z") if published else None,
        "category": category,
        "borough": borough,
        "location": location,
    }
    if is_aeromexico_montego_bay_route_story(result):
        result["category"] = "Movilidad"
        result["borough"] = "Venustiano Carranza"
        result["location"] = (
            "Aeropuerto Internacional de la Ciudad de México (AICM), alcaldía Venustiano Carranza, "
            "Ciudad de México (punto de salida indicado por Aviación 21)"
        )
        result["source_url"] = AEROMEXICO_MONTEGO_BAY_ROUTE_SOURCE_URL
    if is_billboard_karol_g_concert_story(result):
        result["category"] = "Cultura"
        result["location"] = "Estadio GNP Seguros, Ciudad de México"
    elif is_infobae_laura_zapata_thalia_story(result):
        result["category"] = "Cultura"
        result["borough"] = "Iztacalco"
        result["location"] = (
            "Estadio GNP Seguros, alcaldía Iztacalco, Ciudad de México "
            "(sede del concierto referido; sede del encuentro con prensa no indicada)"
        )
    elif is_tvazteca_hoy_no_circula_bridge_story(result):
        result["category"] = "Movilidad"
        result["location"] = "Ciudad de México y 18 municipios conurbados del Estado de México"
    elif is_infobae_air_quality_report(result):
        result["location"] = "Valle de México: Ciudad de México y Estado de México"
    elif is_elcongresista_buen_fin_operation(result):
        result["borough"] = "Cuauhtémoc"
        result["location"] = "Centro Histórico, alcaldía Cuauhtémoc, Ciudad de México (según El Congresista; operativo no verificado)"
    result["local_url"] = local_link(result)
    if is_reportur_cdmx_yucatan_tourism_story(result):
        result["source_url"] = REPORTUR_CDMX_YUCATAN_TOURISM_SOURCE_URL
        result["location"] = (
            "Acuerdo de promoción turística entre Ciudad de México y Yucatán; "
            "firma durante ITB Américas en Guadalajara, Jalisco"
        )
    if is_la_prensa_nancy_nunez_budget_story(result):
        result["source"] = "La Prensa"
        result["source_url"] = LA_PRENSA_AZCAPOTZALCO_BUDGET_SOURCE_URL
    if is_reporte_indigo_contingency_story(result) and date == "2026-11-17":
        result["source_url"] = REPORTE_INDIGO_AIR_QUALITY_20261117_SOURCE_URL
        result["location"] = (
            "Zona Metropolitana del Valle de México: Ciudad de México y Estado de México "
            "(según Reporte Indigo)"
        )
    if is_tvazteca_revolucion_desfile_2026(result):
        result["borough"] = "Cuauhtémoc"
        result["location"] = (
            "Recorrido del Zócalo al Monumento a la Revolución, "
            "alcaldía Cuauhtémoc, Ciudad de México"
        )
    if is_capital_cdmx_cuajimalpa_crime_stats(result):
        result["source_url"] = CAPITAL_CDMX_CUAJIMALPA_CRIME_STATS_SOURCE_URL
        result["category"] = "Seguridad"
        result["borough"] = "Cuajimalpa de Morelos"
        result["location"] = "Santa Fe, alcaldía Cuajimalpa de Morelos, Ciudad de México (según Capital CDMX)"
    elif is_capital_cdmx_vc_crime_stats(result):
        result["source_url"] = CAPITAL_CDMX_VENUSTIANO_CRIME_STATS_SOURCE_URL
        result["category"] = "Seguridad"
        result["borough"] = "Venustiano Carranza"
        result["location"] = "Jardín Balbuena y Zona Centro, alcaldía Venustiano Carranza, Ciudad de México (según Capital CDMX)"
    if is_somoselmedio_valparaiso_exhibition_story(result):
        result["source_url"] = SOMOSELMEDIO_VALPARAISO_SOURCE_URL
        result["borough"] = "Cuauhtémoc"
        result["location"] = "Centro Cultural Casa Talavera, Centro Histórico, alcaldía Cuauhtémoc, Ciudad de México"
    if is_infobae_teacher_mental_health_story(result):
        result["source_url"] = INFOBAE_DEPRESSION_TEACHERS_SOURCE_URL
    if is_hoy_tamaulipas_paty_chio_assembly(result):
        # Mantener el mes de la ruta original para no romper enlaces ni comentarios existentes.
        result["local_url"] = local_link({**result, "date": HOY_TAMAULIPAS_PATTY_CHIO_ROUTE_MONTH + "-13"})
    if is_la_prensa_prehospital_care(result):
        result["source_url"] = LA_PRENSA_PREHOSPITAL_CARE_SOURCE_URL
    elif is_elsol_animal_abuse_complaints(result):
        result["source_url"] = EL_SOL_ANIMAL_ABUSE_COMPLAINTS_SOURCE_URL
    if is_diario_basta_alvaro_obregon_water_shortage(result):
        result["source_url"] = DIARIO_BASTA_ALVARO_OBREGON_WATER_SOURCE_URL
    elif is_yahoo_garbage_zocalo(result):
        result["source"] = "El Universal (vía Yahoo Noticias)"
        result["source_url"] = YAHOO_GARBAGE_ZOCALO_SOURCE_URL
    elif is_sociedad_noticias_garbage_zocalo(result):
        result["source_url"] = SOCIEDAD_NOTICIAS_GARBAGE_ZOCALO_SOURCE_URL
    elif is_la_razon_garbage_zocalo(result):
        result["source_url"] = LA_RAZON_GARBAGE_ZOCALO_SOURCE_URL
    elif is_infobae_garbage_zocalo(result):
        result["source_url"] = INFOBAE_GARBAGE_ZOCALO_SOURCE_URL
    elif is_elsol_mexico_queretaro_trailer_rollover(result):
        result["source_url"] = EL_SOL_MEXICO_QUERETARO_TRAILER_SOURCE_URL
    elif is_vc_two_motorcyclists_crash(result) and fold(source) == "el sol de mexico":
        # Google News rotula la entrada como El Sol de México, pero la publicación
        # original está en La Prensa. La fuente solo confirma el día 13, no una hora.
        result["source"] = "La Prensa"
        result["date"] = "2026-11-13"
        result["published_at"] = None
        result["source_url"] = LA_PRENSA_VC_MOTORCYCLE_CRASH_SOURCE_URL
    elif is_vc_two_motorcyclists_crash(result) and fold(source) == "sociedad noticias":
        # La segunda cobertura describe el mismo hecho y conserva su fecha de publicación.
        result["source_url"] = SOCIEDAD_NOTICIAS_VC_MOTORCYCLE_CRASH_SOURCE_URL
    elif is_nplus_azcapotzalco_double_homicide(result):
        if fold(title) == fold("Asesinan a Un Hombre y Un Niño de 10 Años en Alcaldía Azcapotzalco, en la CDMX"):
            result["source_url"] = NPLUS_AZCAPOTZALCO_HOMICIDE_DETAIL_SOURCE_URL
        else:
            result["source_url"] = NPLUS_AZCAPOTZALCO_HOMICIDE_VIDEO_SOURCE_URL
    elif is_tlalpan_perrita_rescue(result) and source.casefold() == "howl.link":
        # El RSS muestra Howl.Link, pero el destino y la firma identifican a Ahora Noticias.
        result["source"] = "Ahora Noticias"
        result["title"] = normalize_title(result["title"], "Ahora Noticias")
        result["source_url"] = AHORA_NOTICIAS_TLALPAN_PERRITA_SOURCE_URL
    elif is_imer_animal_rights_march(result):
        result["source_url"] = IMER_ANIMAL_RIGHTS_MARCH_SOURCE_URL
    elif is_infobae_vite_balu_story(result):
        result["source_url"] = INFOBAE_VITE_BALU_SOURCE_URL
    elif is_infobae_america_femenil_pumas_semifinal_story(result):
        result["source_url"] = INFOBAE_AMERICA_FEMENIL_PUMAS_SOURCE_URL
    elif is_infobae_maria_leon_concert(result):
        result["source_url"] = INFOBAE_MARIA_LEON_CONCERT_SOURCE_URL
    elif is_infobae_ballet_zapatilla(result):
        result["source_url"] = INFOBAE_BALLET_ZAPATILLA_SOURCE_URL
    elif is_coyotepec_highway_crash(result) and source.casefold() == "infobae":
        result["source_url"] = INFOBAE_COYOTEPEC_HIGHWAY_CRASH_SOURCE_URL
    elif is_san_juan_del_rio_autopista57_closure(result):
        # La publicación original identifica al medio regional y a su firma;
        # se conserva la URL RSS para no cambiar el identificador local.
        result["source"] = "El Sol de San Juan del Río"
        result["source_url"] = SAN_JUAN_DEL_RIO_AUTOPISTA57_SOURCE_URL
    elif is_la_prensa_tlalpan_animal_case(result):
        result["source"] = "La Prensa"
        result["source_url"] = LA_PRENSA_TLALPAN_ANIMAL_SOURCE_URL
    elif is_infobae_tlalpan_animal_abuse(result):
        result["source_url"] = INFOBAE_TLALPAN_ANIMAL_SOURCE_URL
    elif is_vc_fatal_trailer_incident(result):
        result["source_url"] = EL_GRAFICO_VC_TRAILER_SOURCE_URL
    elif is_mauricio_tabe_fifth_report(result):
        result["source_url"] = SDPNOTICIAS_MAURICIO_TABE_REPORT_SOURCE_URL
    elif is_capital_cdmx_care_budget(result):
        result["source_url"] = CAPITAL_CDMX_CARE_BUDGET_SOURCE_URL
    elif is_radio_formula_casa_ecologica(result):
        result["source_url"] = RADIO_FORMULA_CASA_ECOLOGICA_SOURCE_URL
    elif is_la_jornada_aicm_flight_suspension(result):
        result["source_url"] = AICM_FLIGHT_SUSPENSION_SOURCE_URL
    elif is_elsol_women_defensive_driving_workshop(result):
        result["source_url"] = EL_SOL_MUJERES_DEFENSIVE_DRIVING_SOURCE_URL
    elif is_24horas_electric_mobility_plates_guide(result):
        result["source_url"] = HORAS_24_ELECTRIC_MOBILITY_SOURCE_URL
    if is_infobae_air_quality_report(result):
        result["source_url"] = INFOBAE_AIR_QUALITY_20261115_SOURCE_URL
    elif is_infobae_laura_zapata_thalia_story(result):
        result["source_url"] = INFOBAE_LAURA_ZAPATA_THALIA_SOURCE_URL
    elif is_voxpopuli_belinda_karol_g_story(result):
        result["source_url"] = VOXPOPULI_BELINDA_KAROL_G_SOURCE_URL
    elif is_billboard_karol_g_concert_story(result):
        result["source_url"] = BILLBOARD_KAROL_G_CDMX_SOURCE_URL
    elif is_elcongresista_buen_fin_operation(result):
        result["source_url"] = ELCONGRESISTA_BUEN_FIN_CDMX_SOURCE_URL
    elif is_tvazteca_hoy_no_circula_bridge_story(result):
        result["source_url"] = TV_AZTECA_HOY_NO_CIRCULA_20261116_SOURCE_URL
    if is_rafael_castro_capitanes_hawks_story(result):
        result["source_url"] = RAFAEL_CASTRO_CAPITANES_HAWKS_SOURCE_URL
    if is_esto_49ers_fan_story(result):
        result["source_url"] = ESTO_49ERS_FANS_SOURCE_URL
    source_name = fold(result.get("source"))
    source_title = fold(result.get("title"))
    if result.get("date") == "2026-11-16" and source_name == "el pais" and "desfile de la revolucion" in source_title:
        result["source_url"] = ELPAIS_REVOLUCION_DESFILE_SOURCE_URL
    elif result.get("date") == "2026-11-16" and source_name == "el imparcial" and "desfile" in source_title and "revolucion" in source_title:
        result["source_url"] = ELIMPARCIAL_REVOLUCION_DESFILE_SOURCE_URL
    elif (
        result.get("date") == "2026-11-16"
        and source_name == "tv azteca"
        and "desfile del 20 de noviembre" in source_title
        and "cdmx" in source_title
    ):
        result["source_url"] = TV_AZTECA_REVOLUCION_DESFILE_SOURCE_URL
    elif result.get("date") == "2026-11-16" and source_name == "sopitas com" and "edis 2026" in source_title and "discriminacion" in source_title:
        result["source_url"] = SOPITAS_EDIS_2026_SOURCE_URL
    elif result.get("date") == "2026-11-16" and source_name == "periodico am" and "49ers" in source_title and "estadio azteca" in source_title:
        result["source_url"] = PERIODICO_AM_49ERS_SOURCE_URL
    elif result.get("date") == "2026-11-16" and source_name == "diario de yucatan" and "garbage" in source_title and "zocalo" in source_title:
        result["source_url"] = DIARIO_YUCATAN_GARBAGE_ZOCALO_SOURCE_URL
        result["title"] = re.sub(r"\ben el en el\b", "en el", result["title"], flags=re.IGNORECASE)
    if is_hoy_tamaulipas_paty_chio_assembly(result):
        result["source_url"] = HOY_TAMAULIPAS_PATTY_CHIO_SOURCE_URL
    versions = article.get("alternate_versions")
    if isinstance(versions, list):
        preserved = []
        for version in versions:
            if not isinstance(version, dict) or version.get("url") != url:
                continue
            version_title = clean(version.get("title"))[:320]
            version_date = str(version.get("date") or "")
            if not version_title or not DAY_RE.fullmatch(version_date):
                continue
            preserved_version = {
                key: version[key] for key in ARCHIVE_VERSION_FIELDS if key in version
            }
            if isinstance(preserved_version.get("photo"), dict):
                preserved_version["photo"] = normalize_photo_license(preserved_version["photo"])
            preserved.append(preserved_version)
        if preserved:
            result["alternate_versions"] = preserved
    if curated:
        source_brief = article.get("brief")
        required = ("lead", "context", "pending", "method")
        if not isinstance(source_brief, dict) or not all(
            isinstance(source_brief.get(key), str) and source_brief[key].strip()
            for key in required
        ):
            return None
        result["brief"] = {key: clean(source_brief[key])[:2200] for key in required}
        result["editorial_verified"] = True
        result["sensitive_media"] = article.get("sensitive_media") is True
        if isinstance(article.get("location"), str) and article["location"].strip():
            result["location"] = clean(article["location"])[:180]
    else:
        result["brief"] = summarize(result)  # Recalcular fichas RSS al ajustar reglas.
    if is_la_prensa_nancy_nunez_budget_story(result):
        result["brief"] = {
            "lead": (
                "La Prensa informó que la alcaldesa Nancy Marlene Núñez Reséndiz solicitó "
                "2,957.88 millones de pesos para Azcapotzalco en 2027. En la mesa de trabajo "
                "del Congreso local también reportó una reducción del 24% en delitos de alto "
                "impacto; legisladores plantearon pendientes sobre fugas de agua, bacheo y transparencia."
            ),
            "context": (
                "La petición se presentó durante el análisis del paquete económico de la Ciudad "
                "de México para 2027. El presupuesto modificado de la alcaldía para 2026 fue de "
                "2,648.84 millones de pesos."
            ),
            "pending": (
                "Los 2,957.88 millones son una solicitud, no una asignación aprobada. La cifra "
                "de 2,635 fugas pendientes fue expuesta por una legisladora y no constituye "
                "una auditoría independiente."
            ),
            "method": (
                "Síntesis editorial basada en la publicación de La Prensa, firmada por Arturo "
                "R. Pansza y fechada el 17 de noviembre de 2026. La nota atribuye las cifras "
                "a la alcaldesa y a las intervenciones legislativas; no son verificación independiente."
            ),
        }
    if is_hoy_tamaulipas_paty_chio_assembly(result):
        result["brief"] = {
            "lead": (
                "La alcaldesa de El Mante, Tamaulipas, Patty Chío, participó el 10 de diciembre "
                "de 2025 en la Primera Asamblea Plenaria Ordinaria 2025 de la Conferencia Nacional "
                "de Seguridad Pública Municipal, celebrada en Ciudad de México. Hoy Tamaulipas "
                "reportó que el encuentro reunió a autoridades municipales y federales para "
                "compartir resultados y fortalecer la coordinación en seguridad pública."
            ),
            "context": (
                "La sede fue Ciudad de México, pero la participación descrita corresponde a la "
                "representación municipal de El Mante, Tamaulipas; no se trata de un operativo "
                "ni de un incidente de seguridad en una alcaldía capitalina."
            ),
            "pending": (
                "La nota no identifica una alcaldía sede ni describe medidas operativas específicas "
                "para habitantes de CDMX. No se infieren acuerdos o acciones posteriores."
            ),
            "method": (
                "Síntesis editorial propia elaborada tras consultar directamente la publicación "
                "original de Hoy Tamaulipas, fechada el 10 de diciembre de 2025; no equivale a "
                "verificación independiente."
            ),
        }
    # La ficha histórica de Infobae sobre Huixtla tuvo un resumen heredado de
    # El Financiero; al normalizarla, rehacer la atribución con la fuente enlazada.
    if is_huixtla_migrant_caravan(result) and source.casefold() == "infobae":
        result["brief"] = summarize(result)
    if (isinstance(article.get("photo"), dict) and
            not (curated and result.get("sensitive_media") is True)):
        result["photo"] = normalize_photo_license(article["photo"])
    # Fotografías de accidentes de archivo pueden ser solo contexto; no
    # conservarlas tras la revisión editorial si no documentan ese hecho.
    if is_infobae_karol_g_health_story(result):
        title_folded = fold(result.get("title"))
        followup_rumor = "supuesta enfermedad" in title_folded or "filtran" in title_folded
        result["title"] = "Karol G reprograma su concierto en CDMX por motivos de salud; será el 17 de noviembre"
        result["source_url"] = (
            INFOBAE_KAROL_G_HEALTH_SOURCE_URL
            if followup_rumor
            else INFOBAE_KAROL_G_REPROGRAMMED_CONCERT_SOURCE_URL
        )
        result["category"] = "Cultura"
        result["brief"] = {
            "lead": (
                "Infobae informó que OCESA y ENSO reprogramaron para el martes 17 de noviembre "
                "la tercera presentación de Karol G en el Estadio GNP Seguros, prevista originalmente "
                "para el domingo 15, por motivos de salud de la artista. El comunicado oficial no identifica "
                "un diagnóstico."
            ),
            "context": (
                "La decisión se anunció después de dos conciertos en Ciudad de México los días 13 y 14 "
                "de noviembre. Según el comunicado citado por Infobae, los boletos de la fecha original "
                "siguen siendo válidos para la nueva presentación."
            ),
            "pending": (
                "La nota recoge una versión sobre influenza difundida en redes sociales, pero señala que "
                "no está confirmada por OCESA, la organización, fuentes médicas ni el equipo de la cantante. "
                "No debe presentarse como diagnóstico."
                if followup_rumor
                else "El comunicado de OCESA y ENSO solo menciona motivos de salud y no divulga un diagnóstico. "
                     "No debe atribuirse un padecimiento específico ni repetir versiones no oficiales."
            ),
            "method": (
                "Síntesis editorial basada en la publicación original de Infobae del 16 de noviembre de 2026, "
                "que reproduce el aviso de OCESA y ENSO. No constituye información médica ni verificación "
                "independiente del padecimiento."
                if followup_rumor
                else "Síntesis editorial basada en la publicación original de Infobae del 15 de noviembre de 2026: "
                     + INFOBAE_KAROL_G_REPROGRAMMED_CONCERT_SOURCE_URL
                     + ". La reprogramación se atribuye al aviso de OCESA y ENSO citado por el medio; no es "
                       "verificación médica independiente."
            ),
        }
    if is_diario_morelos_mexico_acapulco_traffic(result):
        result["source_url"] = DIARIO_MORELOS_MEXICO_ACAPULCO_TRAFFIC_SOURCE_URL
        result["category"] = "Movilidad"
        result["borough"] = ""
        result["location"] = "Autopista México-Acapulco, rumbo a Ciudad de México (seis puntos señalados por Diario de Morelos)"
        result["brief"] = {
            "lead": (
                "Diario de Morelos informó el 16 de noviembre de 2026 a las 15:53 h que había carga vehicular "
                "rumbo a CDMX en seis puntos de la autopista México-Acapulco: km 19, Puente Chimalcóyotl; "
                "km 24, incorporación al Viaducto Elevado Tlalpan; km 47, Arcos Morelos-Ciudad de México; "
                "km 53, Tres Marías; km 100, Puente Las Brisas; y caseta Tlalpan."
            ),
            "context": (
                "La publicación atribuye las complicaciones al flujo de automovilistas que regresaban a sus "
                "destinos después del periodo vacacional."
            ),
            "pending": (
                "La nota no estima cuánto durarán los congestionamientos ni reporta cierres totales. "
                "Las condiciones pueden cambiar; este resumen no es un reporte de tránsito en tiempo real."
            ),
            "method": (
                "Síntesis editorial propia basada en la publicación original de Diario de Morelos del "
                "16 de noviembre de 2026; no equivale a una verificación independiente del tránsito."
            ),
        }
    if is_debate_ruta_maiz_topilejo(result):
        result["source_url"] = DEBATE_RUTA_MAIZ_SOURCE_URL
        result["category"] = "Movilidad"
        result["borough"] = "Tlalpan"
        result["location"] = "San Miguel Topilejo–La Joya, alcaldía Tlalpan, Ciudad de México"
        result["brief"] = {
            "lead": (
                "El Debate informó el 16 de noviembre de 2026 a las 18:21 h que la Ruta del Maíz de RTP conecta "
                "San Miguel Topilejo, en la alcaldía Tlalpan, con la estación La Joya de la Línea 1 del Metrobús. "
                "El servicio contempla 15 autobuses, tarifa de 4 pesos y frecuencias estimadas de 10 a 15 minutos; "
                "también fortalece las conexiones hacia Ciudad Universitaria, el Estadio Azteca y Xochimilco."
            ),
            "context": (
                "La conexión amplía las opciones de transporte para habitantes de Topilejo y facilita el enlace "
                "con la Línea 1 del Metrobús y otros destinos del sur de la ciudad."
            ),
            "pending": (
                "El Debate reportó servicio diario de 04:30 a 00:00 h y frecuencias estimadas de 10 a 15 minutos. "
                "La nota no ofrece seguimiento operativo en tiempo real; confirmar cambios de servicio con RTP."
            ),
            "method": (
                "Síntesis editorial propia basada en la publicación original de El Debate del 16 de noviembre de 2026; "
                "no equivale a verificación independiente de la operación en tiempo real."
            ),
        }
    if is_maya_acta_nacimiento_story(result):
        result["source_url"] = MAYA_ACTA_NACIMIENTO_SOURCE_URL
        result["category"] = "Gobierno"
        result["borough"] = ""
        result["location"] = "Ciudad de México (trámite del Registro Civil)"
        result["brief"] = summarize(result)
    if is_maya_security_meeting_story(result):
        result["source_url"] = MAYA_SECURITY_MEETING_SOURCE_URL
        result["category"] = "Seguridad"
        result["borough"] = ""
        result["location"] = (
            "Tecámac, Estado de México (sede de la reunión interestatal; participaron autoridades de CDMX)"
        )
        result["brief"] = summarize(result)
    if is_nplus_coyoacan_motorcycle_fire_story(result):
        result["source_url"] = NPLUS_COYOACAN_MOTORCYCLE_FIRE_SOURCE_URL
        result["category"] = "Seguridad"
        result["borough"] = "Coyoacán"
        result["location"] = (
            "Colonia Pedregal de Santo Domingo, calle Aztahuacan, "
            "alcaldía Coyoacán, Ciudad de México"
        )
        result["brief"] = summarize(result)
    if is_sin_embargo_hombres_bienestar_story(result):
        result["source_url"] = SIN_EMBARGO_HOMBRES_BIENESTAR_SOURCE_URL
    if is_infobae_depeche_mode_story(result):
        result["source_url"] = INFOBAE_DEPECHE_MODE_FUTURAMA_SOURCE_URL
        result["category"] = "Cultura"
        result["borough"] = "Gustavo A. Madero"
        result["location"] = "Centro Cultural Futurama, colonia Lindavista, alcaldía Gustavo A. Madero, Ciudad de México"
        result["brief"] = summarize(result)
    if is_sopitas_gorillaz_mural_story(result):
        result["source_url"] = SOPITAS_GORILLAZ_MURAL_SOURCE_URL
        result["category"] = "Cultura"
        result["borough"] = "Cuauhtémoc"
        result["location"] = (
            "Esquina de avenida Álvaro Obregón y calle Orizaba, colonia Roma Norte, "
            "alcaldía Cuauhtémoc, Ciudad de México"
        )
        result["brief"] = summarize(result)
    if is_debate_gallinas_program_story(result):
        result["source_url"] = DEBATE_GALLINAS_PONEDORAS_SOURCE_URL
        result["category"] = "Gobierno"
        result["borough"] = "Álvaro Obregón"
        result["location"] = "Santa Rosa Xochiac, alcaldía Álvaro Obregón, Ciudad de México"
        result["brief"] = summarize(result)
    if is_infobae_karol_g_guest_prediction_story(result):
        result["category"] = "Cultura"
        result["borough"] = ""
        result["location"] = "Estadio GNP Seguros, Ciudad de México"
        result["brief"] = summarize(result)
    if is_la_prensa_financial_inclusion_story(result):
        result["source"] = "La Prensa"
        result["source_url"] = LA_PRENSA_FINANCIAL_INCLUSION_SOURCE_URL
        result["brief"] = {
            "lead": (
                "La Prensa informó que cuatro alcaldías de la Ciudad de México concentran 77.4% del valor económico "
                "de la capital. Miguel Hidalgo encabeza el ranking nacional de Banamex; cuatro alcaldías capitalinas "
                "ocupan los primeros cinco lugares y Milpa Alta presenta el mayor rezago."
            ),
            "context": (
                "El contraste entre alcaldías permite observar diferencias territoriales en inclusión financiera "
                "y actividad económica dentro de la ciudad."
            ),
            "pending": (
                "La ficha consultada no expone el detalle de cada indicador ni las cifras desagregadas por alcaldía. "
                "Para comparar resultados se debe revisar el ranking de Banamex y su metodología."
            ),
            "method": (
                "Síntesis editorial basada en la publicación original de La Prensa, firmada por Mildred Ramo y "
                "fechada el 17 de noviembre de 2026. El enlace conduce al medio original; no equivale a una "
                "verificación independiente del ranking."
            ),
        }
    if is_capital_cdmx_magdalena_sports_parade(result):
        result["source_url"] = CAPITAL_CDMX_MAGDALENA_SPORTS_PARADE_SOURCE_URL
        result["category"] = "CDMX"
        result["borough"] = "La Magdalena Contreras"
        result["location"] = (
            "Campo Contreras, explanada de la alcaldía y Deportivo 1° de Mayo, La Magdalena Contreras, "
            "Ciudad de México (recorrido informado por Capital CDMX)"
        )
        result["brief"] = {
            "lead": (
                "Capital CDMX informó que más de 1,500 deportistas de 16 disciplinas participaron el 17 de noviembre "
                "en un desfile por el 116 aniversario de la Revolución Mexicana en La Magdalena Contreras. "
                "El recorrido comenzó a las 7:30 en Campo Contreras, pasó por la explanada de la alcaldía y concluyó "
                "en el Deportivo 1° de Mayo. La nota enumera disciplinas como atletismo, baloncesto, fútbol, "
                "natación, taekwondo y voleibol."
            ),
            "context": (
                "La alcaldía reunió a atletas, entrenadores, familiares y vecinos en una actividad pública que mostró "
                "el trabajo de centros deportivos y programas comunitarios."
            ),
            "pending": (
                "La cifra de participantes y la relación de disciplinas se atribuyen a la información de la alcaldía "
                "citada por Capital CDMX; la publicación no aporta un registro independiente de asistencia."
            ),
            "method": (
                "Síntesis editorial basada en la publicación original de Capital CDMX del 17 de noviembre de 2026, "
                "consultada directamente. La fotografía de archivo que acompaña la ficha es representativa y no "
                "documenta el desfile de 2026."
            ),
        }
    result["description"] = result["brief"]["lead"]
    return result


def article_key(article):
    return fold(article.get("title", ""))[:250] + "|" + str(article.get("date", ""))


def archive_record_key(article):
    """Una sola ficha por URL y mes; los cambios de titular quedan preservados."""
    month = str(article.get("date") or "")[:7]
    url = str(article.get("url") or "").strip()
    if MONTH_RE.fullmatch(month) and url:
        return month, "url", url
    return month, "title", article_key(article)


def archive_version_snapshot(article):
    return {
        key: article[key] for key in ARCHIVE_VERSION_FIELDS if key in article
    }


def merge_archive_records(first, second):
    """Consolida versiones del mismo enlace sin perder titulares ni metadatos."""
    primary, other = (
        (second, first) if sort_key(second) >= sort_key(first) else (first, second)
    )
    merged = dict(primary)
    for field in ("photo", "borough", "location", "published_at", "brief", "description", "source_url"):
        if not merged.get(field) and other.get(field):
            merged[field] = other[field]

    versions = []
    for record in (first, second):
        if isinstance(record.get("alternate_versions"), list):
            versions.extend(
                version for version in record["alternate_versions"]
                if isinstance(version, dict)
            )
        versions.append(archive_version_snapshot(record))

    def signature(version):
        brief = version.get("brief") if isinstance(version.get("brief"), dict) else {}
        photo = version.get("photo") if isinstance(version.get("photo"), dict) else {}
        return (
            version.get("title"), version.get("date"), version.get("published_at"),
            version.get("source"), version.get("category"), version.get("description"),
            brief.get("lead"), photo.get("id"),
        )

    # La firma primaria se calcula antes de completar campos con la versión anterior;
    # así no se vuelve a guardar la ficha vigente como una versión alternativa.
    current_signature = signature(primary)
    seen = set()
    alternate_versions = []
    for version in versions:
        version_signature = signature(version)
        if not version_signature[0] or version_signature == current_signature or version_signature in seen:
            continue
        seen.add(version_signature)
        alternate_versions.append({
            key: version[key] for key in ARCHIVE_VERSION_FIELDS if key in version
        })
    if alternate_versions:
        merged["alternate_versions"] = alternate_versions
    else:
        merged.pop("alternate_versions", None)
    return merged


def gather():
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=3)
    seen = {}
    successful = 0

    def read_feed(search, category, expect_borough=None, max_items=24):
        nonlocal successful
        rss = "https://news.google.com/rss/search?" + urllib.parse.urlencode({
            "q": search + " when:3d", "hl": "es-419", "gl": "MX", "ceid": "MX:es-419"
        })
        try:
            req = urllib.request.Request(rss, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                root = ET.fromstring(resp.read(2_000_000))
            successful += 1
        except (OSError, ET.ParseError, ValueError) as exc:
            print("RSS temporalmente no disponible:", search, str(exc)[:100])
            return
        for item in root.findall(".//item")[:max_items]:
            source = clean(item.findtext("source"))
            title = normalize_title(item.findtext("title"), source)
            link = (item.findtext("link") or "").strip()
            if not allowed(source) or not title or len(title) < 20 or JUNK.search(title) or not valid_link(link):
                continue
            if not headline_has_cdmx_signal(title):
                continue
            try:
                stamp = parsedate_to_datetime(item.findtext("pubDate")).astimezone(timezone.utc)
            except (ValueError, TypeError, OverflowError):
                continue
            if not cutoff <= stamp <= now + timedelta(minutes=15):
                continue
            borough, _ = identify_location(title)
            if expect_borough and borough != expect_borough:
                continue
            article = standardize({
                "title": title, "url": link, "source": source,
                "published_at": stamp.isoformat(timespec="seconds"),
                "category": category,
            })
            if not article:
                continue
            key = article_key(article)
            if key not in seen:
                seen[key] = article

    for category, query in GENERAL_FEEDS.items():
        read_feed(query, category, max_items=30)
    for query in LOCAL_EVENT_QUERIES:
        read_feed(query, "CDMX", max_items=20)
    # Búsquedas puntuales para dar cobertura a las 16 alcaldías.
    # Solo se etiqueta la alcaldía si aparece explícitamente en el titular.
    for borough in BOROUGHS:
        query = '"' + borough.replace("La Magdalena Contreras", "Magdalena Contreras") + '" CDMX'
        read_feed(query, "CDMX", expect_borough=borough, max_items=14)
    items = sorted(seen.values(), key=sort_key, reverse=True)
    print("Feeds recibidos:", successful, "; nuevos titulares distintos:", len(items))
    return items


def sort_key(item):
    published = published_datetime(item.get("published_at"))
    if published:
        return published
    try:
        return datetime.fromisoformat(item["date"]).replace(tzinfo=timezone.utc)
    except (ValueError, KeyError):
        return datetime(1970, 1, 1, tzinfo=timezone.utc)


def still_valid(item, cutoff):
    return sort_key(item) >= cutoff


def load_json(path, fallback):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else fallback
    except (OSError, ValueError):
        return fallback


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.write_text(content, encoding="utf-8")


def sanitize_outside_cdmx_versions(article):
    """Corrige las versiones históricas sin conservar ubicación o fotos engañosas."""
    location = str(article.get("location") or "")
    if "(fuera de CDMX)" not in location:
        return 0
    versions = article.get("alternate_versions")
    if not isinstance(versions, list):
        return 0

    repaired = 0
    for version in versions:
        if not isinstance(version, dict):
            continue
        before = json.dumps(version, ensure_ascii=False, sort_keys=True)
        version["location"] = location
        version["borough"] = article.get("borough", "")
        version["category"] = article.get("category", "CDMX")
        version_article = {**article, **version}
        version_article["location"] = location
        version_article["borough"] = article.get("borough", "")
        version_article["category"] = article.get("category", "CDMX")
        brief = summarize(version_article)
        version["brief"] = brief
        version["description"] = brief["lead"]

        photo = version.get("photo")
        documented = (
            isinstance(photo, dict)
            and photo.get("kind") == "hecho"
            and photo.get("verified") is True
            and bool(photo.get("evidence_url"))
        )
        if isinstance(photo, dict) and not documented:
            version.pop("photo", None)
        after = json.dumps(version, ensure_ascii=False, sort_keys=True)
        if before != after:
            repaired += 1
    return repaired


def photo_needs_refresh(item):
    """Detecta imágenes contextuales obsoletas, incluso si su puntaje no es negativo."""
    photo = item.get("photo") if isinstance(item, dict) else None
    if not isinstance(photo, dict) or photo.get("kind") == "hecho":
        return False
    if is_mauricio_tabe_fifth_report(item):
        return photo.get("id") != "contexto_teatro_angela_peralta"
    title = fold(item.get("title"))
    if title.startswith("un motociclista muere tras caer en un bache"):
        return photo.get("id") != "contexto_motocicleta_zocalo_brigada_2017"
    return _photo_score(item, photo) < 0


def prioritize_photo_refresh(items, limit=24):
    """Atiende primero las discrepancias editoriales confirmadas del feed reciente."""
    priority_prefixes = (
        "mas espacios para la primera infancia",
        "gobierno de la ciudad de mexico plantea ampliar la educacion inicial",
        "gobierno de cdmx construira 300 espacios de educacion inicial",
        "cdmx busca tener nuevo oso panda",
        "conquista all-star juarez subcampeonato nacional de roller derby",
        "un motociclista muere tras caer en un bache",
        "exposicion de juan gabriel en el palacio postal",
        "cdmx amplia hasta nuevo aviso el plazo para registrar y emplacar vehiculos electricos personales",
        "cdmx amplia plazo para registrar vehiculos electricos personales",
        "cdmx aplaza multas a vehiculos motorizados electricos",
        "prorrogan registro de vehiculos electricos en cdmx",
        "amplian plazo para multas y registro de monopatines y bicicletas electricas",
        "clara brugada enfrenta criticas por regalar gallinas ponedoras",
        "clara brugada defiende entrega de gallinas ponedoras",
        "gallinas en casa",
        "canaco cdmx preve derrama economica",
        "atorado en los bloqueos",
        "repartidores anuncian dos bloqueos estrategicos",
        "conectara aeromexico ciudad de mexico con montego bay jamaica",
        "presupuesto de cuidados 2027",
        "cuantos tianguis hay en cdmx",
    )
    priority = [
        item for item in items
        if any(fold(item.get("title")).startswith(prefix) for prefix in priority_prefixes)
    ]
    priority_keys = {item.get("local_url") or item.get("url") for item in priority}
    recent = [
        item for item in items
        if (item.get("local_url") or item.get("url")) not in priority_keys
    ]
    priority.sort(key=sort_key, reverse=True)
    recent.sort(key=sort_key, reverse=True)
    return (priority + recent)[:max(0, limit)]


def consolidate_archive(new_items, cutoff, updated):
    """Deduplica el histórico y elimina incluso archivos mensuales ya vencidos."""
    ARCHIVE_DIR.mkdir(exist_ok=True)
    BOROUGH_DIR.mkdir(exist_ok=True)
    existing = {}
    for path in ARCHIVE_DIR.glob("????-??.json"):
        if not MONTH_RE.fullmatch(path.stem):
            continue
        month = load_json(path, {"articles": []})
        for raw in month.get("articles", []):
            item = standardize(raw)
            if item and still_valid(item, cutoff):
                key = archive_record_key(item)
                if key in existing:
                    existing[key] = merge_archive_records(existing[key], item)
                else:
                    existing[key] = item
    # Migrar el índice de la portada ANTES de sobrescribirlo.
    prior = load_json(DEST, {"articles": []})
    for raw in prior.get("articles", []):
        item = standardize(raw)
        if item and still_valid(item, cutoff):
            key = archive_record_key(item)
            if key in existing:
                existing[key] = merge_archive_records(existing[key], item)
            else:
                existing[key] = item
    for item in new_items:
        if still_valid(item, cutoff):
            key = archive_record_key(item)
            old = existing.get(key)
            if not old:
                existing[key] = item
            else:
                # Conservar la versión más reciente y guardar las anteriores en el JSON.
                existing[key] = merge_archive_records(old, item)

    normalized_versions = sum(
        sanitize_outside_cdmx_versions(item) for item in existing.values()
    )
    if normalized_versions:
        print("Versiones alternativas fuera de CDMX normalizadas:", normalized_versions)

    # Retirar también las fotos de contexto que ya estaban guardadas en la
    # hemeroteca para titulares sensibles. No basta con proteger el feed nuevo.
    sensitive_photos_removed = clear_sensitive_context_photos(existing.values())
    if sensitive_photos_removed:
        print("Fotografías de contexto retiradas de noticias sensibles:", sensitive_photos_removed)

    # Reparar también fotografías antiguas incongruentes después de corregir
    # la clasificación RSS. Conservar fotografías del hecho verificadas.
    mismatched = [
        item for item in existing.values()
        if photo_needs_refresh(item)
    ]
    missing = [item for item in existing.values()
               if not item.get("photo") and not is_sensitive_media(item)]
    # Priorizar las tres discrepancias editoriales confirmadas y conservar
    # el límite de 24 reemplazos por ejecución; después, atender las más recientes.
    refresh = prioritize_photo_refresh(mismatched, limit=24)
    batch = refresh + missing[:max(0, 300 - len(refresh))]
    if batch:
        stats = assign_photos(batch)
        print("Fotografías del archivo (lote):", len(batch), "revisadas;",
              len(refresh), "incongruentes reconsideradas;",
              stats["assigned"], "asignadas;",
              len(mismatched) - len(refresh), "incongruentes pendientes;",
              len(missing) - (len(batch) - len(refresh)), "sin foto pendientes")

    by_month = defaultdict(list)
    by_borough = defaultdict(list)
    route_aliases = {}
    comment_month_aliases = {}
    for item in existing.values():
        archive_month = str(item.get("date") or "")[:7]
        by_month[archive_month].append(item)
        route = re.fullmatch(
            r"/noticias/\?id=([a-f0-9]{20})&mes=(\d{4}-\d{2})",
            str(item.get("local_url") or ""),
        )
        if route and route.group(2) != archive_month:
            route_aliases[route.group(1)] = archive_month
            comment_month_aliases[route.group(1)] = route.group(2)
        if item["borough"]:
            by_borough[item["borough"]].append(item)
    write_json(ARCHIVE_DIR / "rutas.json", {
        "updated": updated,
        "routes": route_aliases,
        "comment_months": comment_month_aliases,
    })
    for filename in ARCHIVE_DIR.glob("????-??.json"):
        if filename.stem not in by_month:
            filename.unlink()
    months = []
    for month in sorted(by_month, reverse=True):
        items = sorted(by_month[month], key=sort_key, reverse=True)
        url = "/archivo/" + month + ".json"
        target = ARCHIVE_DIR / (month + ".json")
        previous = load_json(target, {})
        # Los meses anteriores no se reescriben si las noticias no cambiaron.
        stamp = previous.get("updated", updated) if previous.get("articles") == items else updated
        write_json(target, {"month": month, "updated": stamp, "articles": items})
        months.append({"month": month, "url": url, "count": len(items)})
    write_json(ARCHIVE_DIR / "meses.json", {
        "updated": updated, "retention_days": RETENTION_DAYS, "months": months
    })
    borough_output = []
    for name in BOROUGHS:
        items = sorted(by_borough[name], key=sort_key, reverse=True)
        borough_output.append({
            "name": name, "count": len(items), "articles": items[:24]
        })
    write_json(BOROUGH_DIR / "noticias.json", {
        "updated": updated, "boroughs": borough_output
    })
    print("Archivo:", sum(len(x) for x in by_month.values()),
          "titulares conservados en", len(months), "meses")
    return months


def fill_recent_from_archive(items, now, limit=60):
    """Rescata titulares recientes si el RSS trae menos noticias que la portada.

    El archivo mensual sigue siendo la fuente de respaldo aunque existan
    algunas noticias editoriales verificadas: no basta con comprobar
    `if not items`, porque esas noticias ocultaban caídas completas del RSS.
    """
    if len(items) >= limit:
        return items
    cutoff = now - timedelta(days=3)
    combined = {article_key(item): item for item in items}
    for path in ARCHIVE_DIR.glob("????-??.json"):
        if not MONTH_RE.fullmatch(path.stem):
            continue
        for raw in load_json(path, {"articles": []}).get("articles", []):
            item = standardize(raw)
            if not item or not local_for_homepage(item):
                continue
            stamp = sort_key(item)
            if not cutoff <= stamp <= now + timedelta(minutes=15):
                continue
            combined.setdefault(article_key(item), item)
    result = sorted(combined.values(), key=sort_key, reverse=True)[:limit]
    if len(result) > len(items):
        print("Portada: recuperados", len(result) - len(items),
              "titulares recientes del archivo ante RSS insuficiente.")
    return result


def editorial_event_key(article):
    """Identifica solo coberturas repetidas del mismo hecho inequívoco.

    No fusiona la hemeroteca: distintas fuentes conservan sus registros.
    """
    title = fold(article.get("title", ""))
    source = fold(article.get("source", ""))
    # Coberturas del mismo aseguramiento del 14/11/2026 en Venustiano Carranza:
    # tres hombres, 15 kg de marihuana y 655 (o más de 650) dosis de cocaína.
    # Se conserva cada fuente en la hemeroteca; portada muestra la más reciente.
    if (
        article.get("date") == "2026-11-14"
        and article.get("borough") == "Venustiano Carranza"
        and re.search(r"\bcaen tres (?:hombres|sujetos)\b", title)
        and re.search(r"\b15 kilos?\b", title)
        and re.search(r"\b(?:marihuana|mariguana)\b", title)
        and re.search(r"\b(?:650|655)\b", title)
        and re.search(r"\bcocaina\b", title)
    ):
        return ("venustiano-carranza-three-men-drug-seizure", "2026-11-14")

    # TV Azteca y Sociedad Noticias describen las mismas tres actividades:
    # 09:00 San Pablo Xalpa, 12:00 Ángel de la Independencia y 16:00 Parque México.
    if article.get("date") == "2026-11-14" and (
        (
            source == "tv azteca"
            and (
                "marchas y concentraciones" in title
                or "marchas cdmx en vivo" in title
            )
            and "sabado 14 de noviembre" in title
        )
        or (
            source == "sociedad noticias"
            and "tres protestas y actividades" in title
            and "sabado 14 de noviembre" in title
        )
    ):
        return ("cdmx-three-protests-2026-11-14", "2026-11-14")

    # Varias coberturas describen el mismo horario festivo del Metro del 16/11/2026.
    # Se conserva la cobertura más reciente y completa en portada; ambas quedan en archivo.
    if (
        article.get("date") == "2026-11-14"
        and article.get("category") == "Metro"
        and (
            (
                source == "claro sports"
                and "cambiara horario el lunes 16 de noviembre" in title
            )
            or (
                source == "record"
                and "metro cdmx abrira mas tarde el lunes 16 de noviembre" in title
            )
            or (
                source in {"yahoo", "el economista"}
                and "horario especial este lunes" in title
                and "revolucion mexicana" in title
            )
        )
    ):
        return ("metro-holiday-hours-2026-11-16", "2026-11-16")

    # Sociedad Noticias y La Razón describen el mismo concierto de Garbage
    # en el Zócalo del 14/11/2026. Se conserva cada artículo en hemeroteca;
    # portada y enlaces recientes muestran una sola ficha del acontecimiento.
    if (
        article.get("date") == "2026-11-15"
        and re.search(r"\bgarbage\b", title)
        and re.search(r"\bzocalo\b", title)
        and re.search(r"\b90 mil\b", title)
    ):
        return ("garbage-zocalo-concert-2026-11-14", "2026-11-14")

    if is_vc_two_motorcyclists_crash(article):
        # La Prensa fecha el hecho el 13; Sociedad Noticias publicó su cobertura el 14.
        return ("venustiano-carranza-two-motorcyclists", "2026-11-13")
    if is_nplus_azcapotzalco_double_homicide(article):
        # N+ publicó dos versiones del mismo ataque en Nueva El Rosario.
        # Ambas páginas permanecen en la hemeroteca; la portada muestra una sola ficha.
        return ("azcapotzalco-new-el-rosario-double-homicide", "2026-11-13")
    if is_tlalpan_perrita_rescue(article):
        return ("tlalpan-perrita-rescue-2026-11-13", article.get("date"))
    if (re.search(r"\bcoyoacan\b", title)
            and re.search(r"\bsaldo blanco\b", title)
            and re.search(r"\bdia de muertos\b", title)):
        return ("coyoacan-dia-muertos-saldo-blanco", article.get("date"))
    return None


def dedupe_homepage_events(items):
    """Evita reiterar un mismo suceso en portada, sin borrar fuentes."""
    result = []
    seen_events = set()
    for article in items:
        event = editorial_event_key(article)
        if event is not None:
            if event in seen_events:
                continue
            seen_events.add(event)
        result.append(article)
    return result


def merge_recent_previous_feed(items, previous_articles, now, limit=60):
    """Conserva noticias recientes del último feed publicado ante una caída parcial del RSS."""
    cutoff = now - timedelta(days=3)
    combined = {
        article_key(item): item
        for item in items
        if isinstance(item, dict)
    }
    previous = previous_articles if isinstance(previous_articles, list) else []
    for raw in previous:
        item = standardize(raw)
        if not item or not local_for_homepage(item):
            continue
        published = sort_key(item)
        if not cutoff <= published <= now + timedelta(minutes=15):
            continue
        combined.setdefault(article_key(item), item)
    merged = sorted(combined.values(), key=sort_key, reverse=True)[:max(0, int(limit))]
    recovered = max(0, len(merged) - len(items))
    if recovered:
        print(
            "Portada: se conservaron", recovered,
            "titulares recientes del último feed publicado ante RSS insuficiente."
        )
    return merged


def homepage_articles(items, reviewed, now, limit=60):
    """Mostrar temporalmente accidentes relevantes cotejados, sin fijarlos para siempre."""
    front = [item for item in items if local_for_homepage(item)][:limit]
    if not front:
        return front
    visible = {item["url"] for item in front}
    for article in sorted((item for item in reviewed if local_for_homepage(item)),
                          key=sort_key, reverse=True):
        if article["url"] in visible:
            continue
        published = sort_key(article)
        age = now - published
        if not timedelta(0) <= age <= timedelta(hours=48):
            continue
        if len(front) >= limit:
            removed = front.pop()
            visible.discard(removed["url"])
        front.append(article)
        visible.add(article["url"])
    return sorted(front, key=sort_key, reverse=True)


def build_homepage_feed(candidates):
    """Conserva titulares válidos y una sola ficha por fuente y enlace local."""
    visible = []
    used_photos = set()
    for article in candidates:
        photo = article.get("photo")
        title_sensitive = bool(
            SENSITIVE_MEDIA_TITLE.search(str(article.get("title") or ""))
        )
        sensitive = is_sensitive_media(article)
        if not sensitive:
            # Elimina la marca heredada cuando la política editorial reconoce
            # una excepción no gráfica, como el reporte estadístico de denuncias.
            article.pop("sensitive_media", None)
        if not isinstance(photo, dict):
            # Las noticias sensibles sin fotografía admisible permanecen en la
            # hemeroteca, pero no se publican en el feed visible hasta contar
            # con una imagen pertinente y acreditada.
            article.pop("photo", None)
            continue
        photo_url = str(photo.get("url") or "")
        documented = (
            photo.get("kind") == "hecho"
            and photo.get("verified") is True
            and bool(photo.get("evidence_url"))
        )
        contextual = photo.get("kind") == "representativa"
        # La política editorial decide si la foto es admisible; el titular
        # decide si una noticia sin foto debe permanecer visible en portada.
        if sensitive and not documented:
            article.pop("photo", None)
            continue
        if contextual and _photo_score(article, photo) < 0:
            article.pop("photo", None)
            continue
        trusted_url = (
            photo_url.startswith("/assets/fotos/")
            or photo_url.startswith("https://thumb.wikimedia.org/wikipedia/commons/")
            or photo_url.startswith("https://upload.wikimedia.org/wikipedia/commons/")
        )
        complete_credit = all(
            photo.get(key) for key in ("author", "license", "licenseUrl", "source")
        )
        valid_photo = (
            trusted_url
            and photo_url not in used_photos
            and complete_credit
            and (documented or contextual)
        )
        if not valid_photo:
            article.pop("photo", None)
            continue
        visible.append(article)
        used_photos.add(photo_url)

    # Un mismo RSS puede entregar varios titulares para el mismo enlace.
    # El archivo mensual ya conserva esas variantes; en portada debe existir
    # una sola ficha y un solo identificador local por noticia. candidates
    # llega ordenado por fecha descendente, así que se conserva la versión
    # elegible más reciente sin borrar las variantes históricas.
    unique_visible = []
    seen_source_urls = set()
    seen_local_urls = set()
    for article in visible:
        source_url = str(article.get("url") or "").strip()
        local_url = str(article.get("local_url") or "").strip()
        if source_url and source_url in seen_source_urls:
            continue
        if local_url and local_url in seen_local_urls:
            continue
        if source_url:
            seen_source_urls.add(source_url)
        if local_url:
            seen_local_urls.add(local_url)
        unique_visible.append(article)

    return dedupe_homepage_events(unique_visible)


def homepage_fallback_payload(articles, now=None, limit=12):
    """Prepara el respaldo incrustado de portada con noticias de hoy o ayer."""
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(MX).date()
    yesterday = today - timedelta(days=1)
    candidates = []
    for article in articles:
        if not isinstance(article, dict):
            continue
        published = sort_key(article)
        day = published.astimezone(MX).date()
        if day not in (today, yesterday):
            continue
        title = str(article.get("title") or "")
        if re.search(r"\b(?:hoy|en vivo)\b", title, re.I) and day != today:
            continue
        candidates.append(article)
    candidates.sort(key=sort_key, reverse=True)
    return [dict(article) for article in candidates[:max(0, int(limit))]]


def refresh_homepage_fallback(index_path, articles, now=None):
    """Actualiza el JSON de respaldo de portada sin tocar el diseño HTML."""
    path = Path(index_path)
    if not path.is_file():
        raise RuntimeError(f"No existe el HTML de portada: {path}")
    html_content = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r'(<script id="embedded-news-fallback" type="application/json">)(.*?)(</script>)',
        re.S,
    )
    match = pattern.search(html_content)
    if not match:
        raise RuntimeError("No se encontró embedded-news-fallback en index.html")
    payload = homepage_fallback_payload(articles, now)
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    encoded = encoded.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    updated = html_content[:match.start(2)] + encoded + html_content[match.end(2):]
    if updated != html_content:
        path.write_text(updated, encoding="utf-8")
    return len(payload)



def enforce_confirmed_photo_repairs(items):
    """Aplica reparaciones editoriales confirmadas después de la selección automática."""
    target_id = "contexto_motocicleta_zocalo_brigada_2017"
    repaired = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        title = fold(item.get("title"))
        if title.startswith("un motociclista muere tras caer en un bache"):
            photo = item.get("photo")
            if not isinstance(photo, dict) or photo.get("id") != target_id:
                replacement = next(
                    (
                        candidate for candidate in _pool()
                        if candidate.get("id") == target_id
                    ),
                    None,
                )
                if replacement:
                    item["photo"] = dict(replacement)
                    repaired += 1
    return repaired


def update():
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=RETENTION_DAYS)
    previous_data = load_json(DEST, {"articles": []})
    previous_articles = (
        previous_data.get("articles", [])
        if isinstance(previous_data, dict) else []
    )
    updated = now.strftime("%Y-%m-%d %H:%M UTC")
    items = gather()
    # Integrar reportes editoriales cotejados con fuentes y resúmenes originales.
    # Persisten entre ejecuciones y en la hemeroteca sin simular enlaces de Google News.
    curated_data = load_json(CURATED_INCIDENTS, {"articles": []})
    reviewed = []
    for raw in curated_data.get("articles", []):
        entry = standardize(raw)
        if entry and entry.get("editorial_verified") and still_valid(entry, cutoff):
            reviewed.append(entry)
    curated_keys = {article_key(entry) for entry in reviewed}
    curated_urls = {entry["url"] for entry in reviewed}
    items = sorted(
        reviewed + [item for item in items if article_key(item) not in curated_keys
                    and item.get("url") not in curated_urls],
        key=sort_key, reverse=True,
    )
    # Fallback únicamente si siguen siendo recientes; nunca mostrar noticias caducadas.
    if not items:
        old = load_json(DEST, {"articles": []})
        items = [
            item for raw in old.get("articles", [])
            if (item := standardize(raw)) and local_for_homepage(item)
            and sort_key(item) >= now - timedelta(days=3)
        ]
        print("Utilizando solo noticias todavía recientes que ya estaban guardadas.")
    # Unas pocas noticias editoriales no deben ocultar una caída del RSS.
    items = fill_recent_from_archive(items, now)
    items = merge_recent_previous_feed(items, previous_articles, now)
    picture_stats = assign_photos(items[:60])
    confirmed_repairs = enforce_confirmed_photo_repairs(items)
    if confirmed_repairs:
        print("Reparaciones fotográficas confirmadas aplicadas:", confirmed_repairs)
    print("Fotografías verificadas para portada:", picture_stats)
    consolidate_archive(items, cutoff, updated)
    # El feed conserva titulares aunque no tengan fotografía.
    # La portada JS muestra imágenes acreditadas y también noticias sensibles sin foto.
    candidates = homepage_articles(items, reviewed, now)
    visible = build_homepage_feed(candidates)
    write_json(DEST, {"updated": updated, "articles": visible})
    # Mantiene sincronizado el respaldo HTML para cuando falle la descarga del feed.
    fallback_count = refresh_homepage_fallback(ROOT / "index.html", visible, now)
    print("Respaldo estático de portada:", fallback_count, "noticias recientes.")
    with_photo = sum(bool(article.get("photo")) for article in visible)
    print(
        "Feed de portada:", len(visible), "titulares;",
        with_photo, "con fotografía acreditada;",
        len(visible) - with_photo, "sin fotografía."
    )


def report_shell(title, body):
    from html import escape
    match = re.fullmatch(r"Reporte (\\d{4}-\\d{2}-\\d{2})", title)
    canonical = SITE + ("/reportes/" + match.group(1) + ".html" if match else "/reportes/")
    weather = (
        '<div id="weather-ribbon" class="weather-ribbon" role="region" aria-label="Clima estimado en la CDMX">'
        '<a class="weather-ribbon__brand" href="/cerca/">🌸 CLIMA</a>'
        '<div class="weather-ribbon__window"><div id="weather-ribbon-track" class="weather-ribbon__track">'
        '<div class="weather-ribbon__set"><span class="weather-chip">⛅ Consultando clima de CDMX…</span></div>'
        '</div></div>'
        '<span class="weather-sr-only" id="weather-screen-reader" role="status" aria-live="polite"></span></div>'
    )
    return (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>' + escape(title) + ' | CDMX AL MEMENTO</title>'
        '<meta name="description" content="Análisis editorial de los titulares de CDMX con tesis, evidencia enlazada, opinión diferenciada y límites de verificación.">'
        '<link rel="canonical" href="' + escape(canonical, quote=True) + '">'
        '<link rel="stylesheet" href="/styles.css">'
        '<link rel="stylesheet" href="/assets/explora.css?v=3">'
        '<link rel="stylesheet" href="/assets/clima-ticker.css?v=4">'
        '<link rel="stylesheet" href="/assets/premium-2026.css?v=1"></head><body>'
        + weather +
        '<header><div class="wrap"><div class="top"><a class="logo" href="/">CDMX <span>AL MEMENTO</span></a></div>'
        '<nav><a href="/">Noticias</a><a href="/archivo/">Archivo mensual</a>'
        '<a href="/alcaldias/">Alcaldías</a></nav></div></header>'
        '<main class="wrap prose">' + body + '</main><footer><div class="wrap">'
        '<a href="/politica-editorial.html">Política editorial</a> · '
        '<a href="mailto:' + MAIL + '">' + MAIL + '</a></div></footer>'
        '<script src="/assets/clima-ticker.js?v=4" defer></script>'
        '<script src="/assets/page-transitions.js?v=1" defer></script></body></html>'
    )


def generate_report():
    from html import escape
    current = load_json(DEST, {"articles": []})
    rows = current.get("articles", [])
    entries = load_json(REPORTS, {"reports": []}).get("reports", [])
    today = datetime.now(MX).date()
    cutoff_date = (datetime.now(timezone.utc) - timedelta(days=RETENTION_DAYS)).astimezone(MX).date()

    REPORT_DIR.mkdir(exist_ok=True)
    for file in REPORT_DIR.glob("????-??-??.html"):
        try:
            day = datetime.strptime(file.stem, "%Y-%m-%d").date()
            if day < cutoff_date:
                file.unlink()
        except ValueError:
            continue
    entries = [
        item for item in entries if isinstance(item, dict)
        and DAY_RE.fullmatch(str(item.get("date", "")))
        and datetime.strptime(item["date"], "%Y-%m-%d").date() >= cutoff_date
        and (REPORT_DIR / (item["date"] + ".html")).exists()
    ]
    local_day = today.isoformat()
    sources = {x.get("source") for x in rows if isinstance(x, dict)}
    if len(rows) >= 8 and len(sources) >= 3:
        parts = [
            '<p class="eyebrow">Reporte de seguimiento automático · ' + local_day + '</p>',
            '<h1>Titulares recientes de Ciudad de México</h1>',
            '<p>Resumen automatizado con enlaces a medios externos y fecha de publicación.</p>',
            '<div class="notice">No constituye investigación ni verificación independiente. '
            'La alcaldía se infiere exclusivamente cuando el titular la menciona.</div>',
            build_editorial(rows, datetime.now(timezone.utc)),
            '<div class="report-separation"><h2>Los titulares originales, por tema</h2>'
            '<p>Este listado sirve para seguir cada noticia en su medio de origen. '
            'La lectura editorial anterior no añade hechos que estos titulares no acrediten.</p></div>',
        ]
        for category in GENERAL_FEEDS:
            group = [x for x in rows if x.get("category") == category
                     and (category != "Metro" or re.search(
                         r"\bmetro\\b|\\bmetrob[uú]s\\b|l[ií]nea\\s+(?:[1-9]|1[02]|A|B)\\b",
                         x.get("title", ""), re.I))
                     and (category != "Seguridad" or re.search(
                         r"seguridad|ssc|polic[ií]a|detien|homicid|robo|asalto|"
                         r"delit|denunci|prisi[oó]n|penitenciari|fiscal[ií]a",
                         x.get("title", ""), re.I))][:9]
            if not group:
                continue
            parts.append('<h2>' + escape(category) + '</h2><ol>')
            for article in group:
                url = article.get("url")
                if not valid_link(url):
                    continue
                pub = published_datetime(article.get("published_at"))
                when = pub.astimezone(MX).strftime("%d/%m/%Y %H:%M") if pub else article.get("date", "Fecha no indicada")
                loc = article.get("location", "Ubicación no indicada")
                parts.append(
                    '<li><a target="_blank" rel="noopener noreferrer nofollow" href="' +
                    escape(article.get("local_url") or local_link(article), quote=True) + '">' + escape(article.get("title", "")) +
                    '</a> — ' + escape(article.get("source", "")) +
                    ' · Publicada: ' + escape(when) +
                    ' · Zona: ' + escape(loc) + '</li>'
                )
            parts.append("</ol>")
        parts.append('<p>Solicita correcciones escribiendo a <a href="mailto:' + MAIL + '">' + MAIL + '</a>.</p>')
        fname = local_day + ".html"
        (REPORT_DIR / fname).write_text(
            report_shell("Reporte " + local_day, "\n".join(parts)), encoding="utf-8"
        )
        entries = [item for item in entries if item["date"] != local_day]
        entries.append({
            "date": local_day, "url": "/reportes/" + fname, "count": len(rows)
        })
    entries.sort(key=lambda e: e["date"], reverse=True)
    write_json(REPORTS, {"updated": current.get("updated", ""), "reports": entries})
    listing = ('<h1>Reportes y análisis editoriales de CDMX</h1>'
               '<p>Cada entrega separa una tesis de lectura, lo que permiten afirmar '
               'los titulares, lo que falta por comprobar, la opinión editorial '
               'y los enlaces originales. El texto es una lectura automatizada, '
               'no investigación independiente ni reportaje de campo.</p>'
               '<p>Recopilaciones con fuentes externas; los reportes antiguos se retiran '
               'después de 365 días. <a href="/archivo/">Consultar archivo mensual de noticias</a>.</p><ul>')
    for item in entries:
        listing += '<li><a href="' + escape(item["url"], quote=True) + '">Reporte ' + \
            escape(item["date"]) + '</a> · ' + str(int(item.get("count", 0))) + ' titulares</li>'
    listing += '</ul>'
    (REPORT_DIR / "index.html").write_text(
        report_shell("Reportes diarios", listing), encoding="utf-8"
    )

    urls = [
        "", "contacto.html", "privacidad.html", "sobre-nosotros.html",
        "politica-editorial.html", "creditos-fotograficos.html",
        "guias/", "reportes/", "archivo/", "alcaldias/", "mapa/",
        "cerca/", "movilidad/", "trafico/", "aire/", "avisos/", "cdmx/", "seguridad/", "servicios/", "fotografias/",
        "noticias/", "descubre/", "estadisticas/", "agenda/", "negocios/", "herramientas/", "publicidad/", "comunidad/", "reportes-ciudadanos/", "herramientas/calendario-laboral.html",
    ]
    urls += [
        "guias/" + name for name in (
            "estado-del-metro.html", "alertas-por-lluvia.html",
            "cierres-viales.html", "tramites-cdmx.html"
        )
    ]
    urls += ["alcaldias/" + p.name + "/" for p in sorted((ROOT / "alcaldias").iterdir())
             if p.is_dir() and (p / "index.html").is_file()]
    urls += ["descubre/" + p.name for p in sorted((ROOT / "descubre").glob("*.html")) if p.name != "index.html"]
    urls += ["reportes/" + p.name for p in sorted(REPORT_DIR.glob("????-??-??.html"))]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
        "".join('<url><loc>' + SITE + '/' + escape(p) + '</loc></url>' for p in urls) +
        '</urlset>\n', encoding="utf-8"
    )
    print("Reportes vigentes:", len(entries))


if __name__ == "__main__":
    update()
    generate_report()
