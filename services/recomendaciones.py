"""
services/recomendaciones.py - Generador de Recomendaciones Médicas
Módulo auxiliar que gestiona recomendaciones según el diagnóstico obtenido.
Complementa el motor de inferencia con consejos médicos orientativos.
"""

# Mapa de recomendaciones de urgencia crítica
RECOMENDACIONES_URGENCIA = [
    '🚨 LLAME INMEDIATAMENTE A SERVICIOS DE EMERGENCIA (123 en Colombia / 911)',
    '🏥 Diríjase al servicio de urgencias del hospital más cercano',
    'NO conduzca usted mismo si presenta dificultad respiratoria severa',
    'Permanezca en posición sentada o semi-incorporada si tiene dificultad para respirar',
    'Informe a alguien de confianza de su situación inmediatamente',
    'Lleve consigo los medicamentos que toma habitualmente'
]

# Recomendaciones generales aplicables a cualquier diagnóstico
RECOMENDACIONES_GENERALES = [
    'Este sistema es orientativo y NO reemplaza la consulta médica profesional',
    'Si sus síntomas empeoran, busque atención médica sin demora',
    'Lleve un registro de sus síntomas para mostrar al médico',
    'Cuente al médico todos los medicamentos que esté tomando actualmente'
]

# Recomendaciones de prevención general
RECOMENDACIONES_PREVENCION = [
    'Lávese las manos frecuentemente con agua y jabón',
    'Mantenga una dieta equilibrada y rica en vitaminas',
    'Duerma entre 7 y 8 horas diarias',
    'Evite el contacto cercano con personas enfermas',
    'Mantenga su calendario de vacunación al día'
]


def generar_recomendaciones_completas(enfermedad_key: str, es_urgencia: bool = False) -> dict:
    """
    Genera el conjunto completo de recomendaciones para un diagnóstico.

    Args:
        enfermedad_key: Clave de la enfermedad diagnosticada.
        es_urgencia: Indica si se trata de una urgencia crítica.

    Returns:
        Diccionario con recomendaciones organizadas por categoría.
    """
    from services.base_conocimiento import BASE_ENFERMEDADES

    resultado = {
        'especificas': [],
        'urgencia': [],
        'generales': RECOMENDACIONES_GENERALES,
        'prevencion': RECOMENDACIONES_PREVENCION
    }

    # Recomendaciones de urgencia tienen prioridad absoluta
    if es_urgencia:
        resultado['urgencia'] = RECOMENDACIONES_URGENCIA
        return resultado

    # Obtener recomendaciones específicas de la enfermedad
    enfermedad = BASE_ENFERMEDADES.get(enfermedad_key, {})
    resultado['especificas'] = enfermedad.get('recomendaciones', [
        'Consulte a un médico para obtener recomendaciones personalizadas.'
    ])

    return resultado


def obtener_recomendaciones_por_nivel_riesgo(nivel_riesgo: str) -> list:
    """
    Retorna recomendaciones adicionales según el nivel de riesgo de la enfermedad.

    Args:
        nivel_riesgo: 'bajo', 'moderado', 'alto' o 'critico'.

    Returns:
        Lista de recomendaciones adicionales.
    """
    mapa_riesgo = {
        'bajo': [
            'Monitoree sus síntomas durante los próximos días',
            'El reposo y la hidratación son fundamentales para la recuperación'
        ],
        'moderado': [
            'Se recomienda consultar al médico en las próximas 24-48 horas',
            'Realice seguimiento de la evolución de sus síntomas'
        ],
        'alto': [
            'Se recomienda atención médica HOY',
            'Evite actividades físicas intensas hasta ser evaluado por un médico'
        ],
        'critico': [
            '🚨 ATENCIÓN MÉDICA INMEDIATA REQUERIDA',
            'Llame a servicios de emergencia ahora mismo'
        ]
    }
    return mapa_riesgo.get(nivel_riesgo, [])
