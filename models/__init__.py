"""
models/__init__.py - Inicialización de los modelos de la base de datos
Centraliza la instancia de SQLAlchemy para uso en toda la aplicación.
"""

from flask_sqlalchemy import SQLAlchemy

# Instancia única de SQLAlchemy compartida por todos los modelos
db = SQLAlchemy()
