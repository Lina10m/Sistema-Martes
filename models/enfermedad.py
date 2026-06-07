

"""
models/enfermedad.py - Modelo de datos para la entidad Enfermedad
Define la estructura de la tabla 'enfermedades' en la base de datos SQLite.
"""

from models import db


class Enfermedad(db.Model):
    """
    Modelo que representa una enfermedad en la base de conocimiento.
    Almacena información clínica básica para el sistema experto.
    """

    __tablename__ = 'enfermedades'

    # Identificador único autoincremental
    id = db.Column(db.Integer, primary_key=True)

    # Nombre clínico de la enfermedad
    nombre = db.Column(db.String(100), nullable=False, unique=True)

    # Descripción general de la enfermedad
    descripcion = db.Column(db.Text, nullable=True)

    # Nivel de riesgo: bajo, moderado, alto, critico
    nivel_riesgo = db.Column(db.String(20), nullable=False, default='moderado')

    # Síntomas principales separados por coma (referencia informativa)
    sintomas_principales = db.Column(db.Text, nullable=True)

    # Recomendaciones generales separadas por |
    recomendaciones_generales = db.Column(db.Text, nullable=True)

    def to_dict(self):
        """Convierte el modelo a un diccionario para respuestas JSON."""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'nivel_riesgo': self.nivel_riesgo,
            'sintomas_principales': self.sintomas_principales,
            'recomendaciones_generales': self.recomendaciones_generales
        }

    def __repr__(self):
        return f'<Enfermedad {self.nombre} - Riesgo: {self.nivel_riesgo}>'
