

"""
models/sintoma.py - Modelo de datos para la entidad Síntoma
Define la estructura de la tabla 'sintomas' en la base de datos SQLite.
"""

from models import db


class Sintoma(db.Model):
    """
    Modelo que representa un síntoma en el catálogo del sistema.
    Los síntomas van del S01 al S15 según el catálogo definido.
    """

    __tablename__ = 'sintomas'

    # Identificador único autoincremental
    id = db.Column(db.Integer, primary_key=True)

    # Código único del síntoma (ej: S01, S02, ..., S15)
    codigo = db.Column(db.String(5), unique=True, nullable=False)

    # Nombre descriptivo del síntoma en español
    nombre = db.Column(db.String(100), nullable=False)

    # Descripción clínica más detallada del síntoma
    descripcion = db.Column(db.Text, nullable=True)

    def to_dict(self):
        """Convierte el modelo a un diccionario para respuestas JSON."""
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nombre': self.nombre,
            'descripcion': self.descripcion
        }

    def __repr__(self):
        return f'<Sintoma {self.codigo}: {self.nombre}>'
