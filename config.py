"""
config.py - Configuración centralizada del Sistema Experto de Salud
Contiene todas las variables de entorno y configuraciones de la aplicación Flask.
"""

import os

# Directorio base del proyecto
DIRECTORIO_BASE = os.path.abspath(os.path.dirname(__file__))


class Configuracion:
    """Clase de configuración principal de la aplicación Flask."""

    # Clave secreta para sesiones y seguridad CSRF
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'sistema-experto-salud-2024-clave-secreta'

    # Ruta de la base de datos SQLite
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(DIRECTORIO_BASE, 'database', 'base_de_datos.db')

    # Desactivar seguimiento de modificaciones para mejorar rendimiento
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Ruta donde se guardarán los reportes PDF generados
    CARPETA_REPORTES = os.path.join(DIRECTORIO_BASE, 'reports')

    # Ruta de la ontología OWL
    CARPETA_ONTOLOGIA = os.path.join(DIRECTORIO_BASE, 'ontology')

    # Máxima cantidad de resultados en el historial por defecto
    HISTORIAL_POR_PAGINA = 10

    # Umbral de confianza para mostrar alerta de urgencia
    UMBRAL_URGENCIA_TEMPERATURA = 40.0

    # Clasificación de niveles de confianza
    CONFIANZA_MUY_ALTA = 90
    CONFIANZA_ALTA = 70
    CONFIANZA_MEDIA = 50


class ConfiguracionDesarrollo(Configuracion):
    """Configuración para entorno de desarrollo."""
    DEBUG = True
    TESTING = False


class ConfiguracionProduccion(Configuracion):
    """Configuración para entorno de producción."""
    DEBUG = False
    TESTING = False


# Diccionario de configuraciones disponibles
configuraciones = {
    'desarrollo': ConfiguracionDesarrollo,
    'produccion': ConfiguracionProduccion,
    'predeterminada': ConfiguracionDesarrollo
}
