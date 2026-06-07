"""
models/paciente.py - Modelo de datos para la entidad Paciente
Define la estructura de la tabla 'pacientes' en la base de datos SQLite.
"""

from datetime import datetime
from models import db


class Paciente(db.Model):
    """
    Modelo que representa a un paciente registrado en el sistema.
    Almacena información personal y de contacto.
    """

    __tablename__ = 'pacientes'

    # Identificador único autoincremental
    id = db.Column(db.Integer, primary_key=True)

    # Nombre completo del paciente
    nombre = db.Column(db.String(150), nullable=False)

    # Número de documento de identidad (único)
    documento = db.Column(db.String(20), unique=True, nullable=False)

    # Edad en años del paciente
    edad = db.Column(db.Integer, nullable=False)

    # Sexo del paciente: M (Masculino) o F (Femenino)
    sexo = db.Column(db.String(1), nullable=False)

    # Número de teléfono de contacto
    telefono = db.Column(db.String(20), nullable=True)

    # Correo electrónico del paciente
    correo = db.Column(db.String(100), nullable=True)

    # Fecha y hora de registro en el sistema
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)

    # Relación con los diagnósticos realizados al paciente
    diagnosticos = db.relationship('Diagnostico', backref='paciente', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        """Convierte el modelo a un diccionario para respuestas JSON."""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'documento': self.documento,
            'edad': self.edad,
            'sexo': self.sexo,
            'telefono': self.telefono,
            'correo': self.correo,
            'fecha_registro': self.fecha_registro.strftime('%Y-%m-%d %H:%M') if self.fecha_registro else None
        }

    def __repr__(self):
        return f'<Paciente {self.nombre} - Doc: {self.documento}>'
