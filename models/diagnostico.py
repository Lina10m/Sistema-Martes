

"""
models/diagnostico.py - Modelo de datos para la entidad Diagnóstico
Define la estructura de la tabla 'diagnosticos' en la base de datos SQLite.
Almacena el historial clínico de cada diagnóstico realizado por el sistema experto.
"""

import json
from datetime import datetime
from models import db


class Diagnostico(db.Model):
    """
    Modelo que representa un diagnóstico realizado por el motor de inferencia.
    Cada registro guarda el estado completo de la consulta para el historial clínico.
    """

    __tablename__ = 'diagnosticos'

    # Identificador único autoincremental
    id = db.Column(db.Integer, primary_key=True)

    # Referencia al paciente evaluado
    paciente_id = db.Column(db.Integer, db.ForeignKey('pacientes.id'), nullable=False)

    # Fecha y hora del diagnóstico
    fecha = db.Column(db.DateTime, default=datetime.utcnow)

    # Lista de síntomas seleccionados en formato JSON (ej: ["S01","S02","S05"])
    sintomas_json = db.Column(db.Text, nullable=False)

    # Temperatura registrada al momento del diagnóstico (opcional)
    temperatura = db.Column(db.Float, nullable=True)

    # Duración de síntomas en días
    duracion_dias = db.Column(db.Integer, nullable=True)

    # Nombre de la enfermedad diagnosticada como principal
    enfermedad_principal = db.Column(db.String(100), nullable=True)

    # Porcentaje de confianza del diagnóstico principal (0-100)
    confianza = db.Column(db.Float, nullable=True)

    # Nivel textual de confianza: "Muy alta", "Alta", "Media", "Baja"
    nivel_confianza = db.Column(db.String(20), nullable=True)

    # Diagnósticos secundarios en formato JSON
    diagnosticos_secundarios_json = db.Column(db.Text, nullable=True)

    # Recomendaciones generadas en formato JSON
    recomendaciones_json = db.Column(db.Text, nullable=True)

    # Indicador de si se detectó una situación de urgencia crítica
    es_urgencia = db.Column(db.Boolean, default=False)

    # Observaciones adicionales del médico o del sistema
    observaciones = db.Column(db.Text, nullable=True)

    def obtener_sintomas(self):
        """Retorna la lista de síntomas como objeto Python."""
        return json.loads(self.sintomas_json) if self.sintomas_json else []

    def obtener_recomendaciones(self):
        """Retorna las recomendaciones como lista Python."""
        return json.loads(self.recomendaciones_json) if self.recomendaciones_json else []

    def obtener_diagnosticos_secundarios(self):
        """Retorna los diagnósticos secundarios como lista Python."""
        return json.loads(self.diagnosticos_secundarios_json) if self.diagnosticos_secundarios_json else []

    def to_dict(self):
        """Convierte el modelo a un diccionario para respuestas JSON."""
        return {
            'id': self.id,
            'paciente_id': self.paciente_id,
            'paciente_nombre': self.paciente.nombre if self.paciente else 'Desconocido',
            'fecha': self.fecha.strftime('%Y-%m-%d %H:%M') if self.fecha else None,
            'sintomas': self.obtener_sintomas(),
            'temperatura': self.temperatura,
            'duracion_dias': self.duracion_dias,
            'enfermedad_principal': self.enfermedad_principal,
            'confianza': self.confianza,
            'nivel_confianza': self.nivel_confianza,
            'diagnosticos_secundarios': self.obtener_diagnosticos_secundarios(),
            'recomendaciones': self.obtener_recomendaciones(),
            'es_urgencia': self.es_urgencia,
            'observaciones': self.observaciones
        }

    def __repr__(self):
        return f'<Diagnostico ID:{self.id} - Paciente:{self.paciente_id} - {self.enfermedad_principal}>'
