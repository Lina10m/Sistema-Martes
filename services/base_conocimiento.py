"""
services/base_conocimiento.py - Base de Conocimiento del Sistema Experto
Contiene las enfermedades, síntomas y reglas de inferencia del dominio médico.
Esta es la fuente principal de conocimiento que utiliza el motor de inferencia.
"""

# ============================================================
# CATÁLOGO DE SÍNTOMAS (S01 - S15)
# ============================================================
CATALOGO_SINTOMAS = {
    'S01': {'nombre': 'Fiebre', 'descripcion': 'Temperatura corporal elevada (mayor a 38°C)'},
    'S02': {'nombre': 'Tos', 'descripcion': 'Tos seca o productiva persistente'},
    'S03': {'nombre': 'Dolor de garganta', 'descripcion': 'Dolor, ardor o picazón en la garganta'},
    'S04': {'nombre': 'Congestión nasal', 'descripcion': 'Nariz tapada o moco excesivo'},
    'S05': {'nombre': 'Dolor de cabeza', 'descripcion': 'Cefalea o dolor de cabeza de cualquier intensidad'},
    'S06': {'nombre': 'Dolor muscular', 'descripcion': 'Mialgia o dolores en músculos y articulaciones'},
    'S07': {'nombre': 'Náuseas', 'descripcion': 'Sensación de querer vomitar'},
    'S08': {'nombre': 'Diarrea', 'descripcion': 'Deposiciones líquidas o blandas frecuentes'},
    'S09': {'nombre': 'Dolor abdominal', 'descripcion': 'Dolor o malestar en el abdomen'},
    'S10': {'nombre': 'Ojos rojos', 'descripcion': 'Enrojecimiento o irritación ocular'},
    'S11': {'nombre': 'Secreción ocular', 'descripcion': 'Lagrimeo excesivo o secreción en los ojos'},
    'S12': {'nombre': 'Erupción cutánea', 'descripcion': 'Sarpullido, manchas o ronchas en la piel'},
    'S13': {'nombre': 'Fatiga', 'descripcion': 'Cansancio extremo o falta de energía'},
    'S14': {'nombre': 'Dificultad respiratoria', 'descripcion': 'Ahogo, falta de aire o respiración difícil'},
    'S15': {'nombre': 'Duración de síntomas', 'descripcion': 'Número de días con síntomas presentes'},
}

# ============================================================
# BASE DE CONOCIMIENTO: ENFERMEDADES
# ============================================================
BASE_ENFERMEDADES = {
    'influenza': {
        'nombre': 'Influenza',
        'descripcion': 'Infección viral aguda del sistema respiratorio causada por el virus Influenza. '
                       'Altamente contagiosa y puede provocar complicaciones graves en personas vulnerables.',
        'nivel_riesgo': 'alto',
        'sintomas_clave': ['S01', 'S02', 'S06', 'S13', 'S05'],
        'recomendaciones': [
            'Reposo absoluto en cama por al menos 5 días',
            'Hidratación abundante (agua, caldos, jugos naturales)',
            'Control de la temperatura con antitérmicos (paracetamol o ibuprofeno)',
            'Aislamiento para evitar contagio a otras personas',
            'Consultar médico si la fiebre supera los 39.5°C',
            'No automedicarse con antibióticos (es una infección viral)'
        ]
    },
    'resfriado_comun': {
        'nombre': 'Resfriado Común',
        'descripcion': 'Infección viral leve del tracto respiratorio superior, principalmente causada '
                       'por rinovirus. Es la enfermedad infecciosa más común en humanos.',
        'nivel_riesgo': 'bajo',
        'sintomas_clave': ['S04', 'S02', 'S03', 'S01'],
        'recomendaciones': [
            'Reposo y descanso adecuado',
            'Mantenerse bien hidratado durante todo el día',
            'Lavado frecuente de manos',
            'Usar descongestionantes nasales si es necesario',
            'Gargaras con agua tibia y sal para el dolor de garganta',
            'Síntomas suelen resolverse solos en 7-10 días'
        ]
    },
    'faringitis': {
        'nombre': 'Faringitis',
        'descripcion': 'Inflamación de la faringe (parte posterior de la garganta) que puede ser '
                       'causada por virus o bacterias como el estreptococo.',
        'nivel_riesgo': 'moderado',
        'sintomas_clave': ['S03', 'S01', 'S02'],
        'recomendaciones': [
            'Visitar al médico para determinar si es viral o bacteriana',
            'Gárgaras con agua tibia salada cada 3-4 horas',
            'Analgésicos para el dolor (ibuprofeno o paracetamol)',
            'Si es bacteriana, completar el ciclo de antibióticos indicado',
            'Evitar alimentos irritantes (picantes, muy calientes)',
            'No compartir utensilios o vasos con otras personas'
        ]
    },
    'gastroenteritis': {
        'nombre': 'Gastroenteritis',
        'descripcion': 'Inflamación del estómago e intestinos causada por virus, bacterias o '
                       'parásitos. Comúnmente conocida como "gripe estomacal".',
        'nivel_riesgo': 'moderado',
        'sintomas_clave': ['S07', 'S08', 'S09'],
        'recomendaciones': [
            'Hidratación oral urgente con suero oral o bebidas isotónicas',
            'Dieta blanda: arroz, plátano, tostadas, manzana cocida',
            'Evitar lácteos, grasas y alimentos condimentados temporalmente',
            'Reposo hasta que desaparezcan los síntomas',
            'Consultar médico si hay sangre en heces o vómito persistente',
            'Lavado estricto de manos antes de comer y después del baño'
        ]
    },
    'conjuntivitis': {
        'nombre': 'Conjuntivitis',
        'descripcion': 'Inflamación de la conjuntiva (membrana que cubre el ojo y párpados). '
                       'Puede ser viral, bacteriana o alérgica.',
        'nivel_riesgo': 'bajo',
        'sintomas_clave': ['S10', 'S11'],
        'recomendaciones': [
            'Consultar oftalmólogo o médico general para determinar el tipo',
            'Limpiar los ojos con suero fisiológico o agua limpia',
            'No tocarse los ojos con las manos sin lavar',
            'No compartir toallas, almohadas ni maquillaje',
            'Evitar lentes de contacto hasta que se resuelva',
            'Si es bacteriana, usar colirios antibióticos prescritos'
        ]
    },
    'migrana': {
        'nombre': 'Migraña',
        'descripcion': 'Cefalea intensa y recurrente, generalmente de un solo lado, que puede '
                       'acompañarse de náuseas, vómitos y sensibilidad a la luz o al sonido.',
        'nivel_riesgo': 'moderado',
        'sintomas_clave': ['S05', 'S07'],
        'recomendaciones': [
            'Descansar en un lugar oscuro y silencioso',
            'Aplicar frío o calor en la cabeza según lo que alivie',
            'Tomar analgésicos al primer signo del dolor',
            'Evitar desencadenantes conocidos (estrés, ciertos alimentos)',
            'Hidratarse bien durante el episodio',
            'Consultar neurológo si los episodios son frecuentes o intensos'
        ]
    },
    'dermatitis': {
        'nombre': 'Dermatitis / Alergia',
        'descripcion': 'Inflamación de la piel caracterizada por enrojecimiento, picazón y erupciones. '
                       'Puede ser causada por alérgenos, irritantes o factores genéticos.',
        'nivel_riesgo': 'bajo',
        'sintomas_clave': ['S12', 'S10'],
        'recomendaciones': [
            'Identificar y evitar el agente desencadenante (alérgeno)',
            'Aplicar cremas hidratantes o corticoides tópicos según indicación médica',
            'Evitar rascarse para prevenir infecciones secundarias',
            'Usar ropa de algodón suave y holgada',
            'Consultar dermatólogo para diagnóstico preciso',
            'Antihistamínicos orales para el picor intenso'
        ]
    },
    'bronquitis': {
        'nombre': 'Bronquitis',
        'descripcion': 'Inflamación de los bronquios (vías respiratorias que llevan aire a los pulmones). '
                       'La bronquitis aguda suele ser causada por infecciones virales.',
        'nivel_riesgo': 'alto',
        'sintomas_clave': ['S02', 'S14', 'S01'],
        'recomendaciones': [
            'Consultar médico para descartar neumonía mediante radiografía',
            'Evitar completamente el humo de cigarrillo y contaminantes',
            'Humidificar el ambiente del hogar',
            'Hidratación abundante para fluidificar las secreciones',
            'Reposo y evitar ejercicio intenso',
            'Broncodilatadores o mucolíticos según prescripción médica'
        ]
    }
}

# ============================================================
# REGLAS DE INFERENCIA (R01 - R08)
# ============================================================
# Cada regla define:
#   - sintomas_requeridos: síntomas que DEBEN estar presentes
#   - enfermedad: diagnóstico resultante al activar la regla
#   - peso: importancia relativa de la regla
#   - descripcion: explicación de la regla
REGLAS_INFERENCIA = [
    {
        'id': 'R01',
        'descripcion': 'Regla Influenza: fiebre alta con síntomas sistémicos pronunciados',
        'enfermedad': 'influenza',
        'sintomas_requeridos': ['S01', 'S02', 'S06', 'S13', 'S05'],
        'peso': 5,
        'requiere_fiebre_alta': True   # Temperatura >= 38.5°C
    },
    {
        'id': 'R02',
        'descripcion': 'Regla Resfriado Común: síntomas leves del tracto respiratorio superior',
        'enfermedad': 'resfriado_comun',
        'sintomas_requeridos': ['S04', 'S02', 'S03', 'S01'],
        'peso': 4,
        'requiere_fiebre_alta': False  # Fiebre leve o ausente
    },
    {
        'id': 'R03',
        'descripcion': 'Regla Faringitis: dolor intenso de garganta con fiebre',
        'enfermedad': 'faringitis',
        'sintomas_requeridos': ['S03', 'S01', 'S02'],
        'peso': 3,
        'requiere_fiebre_alta': False
    },
    {
        'id': 'R04',
        'descripcion': 'Regla Gastroenteritis: síntomas gastrointestinales combinados',
        'enfermedad': 'gastroenteritis',
        'sintomas_requeridos': ['S07', 'S08', 'S09'],
        'peso': 3,
        'requiere_fiebre_alta': False
    },
    {
        'id': 'R05',
        'descripcion': 'Regla Conjuntivitis: síntomas oculares característicos',
        'enfermedad': 'conjuntivitis',
        'sintomas_requeridos': ['S10', 'S11'],
        'peso': 2,
        'requiere_fiebre_alta': False
    },
    {
        'id': 'R06',
        'descripcion': 'Regla Migraña: cefalea intensa con síntomas neurológicos',
        'enfermedad': 'migrana',
        'sintomas_requeridos': ['S05', 'S07'],
        'peso': 2,
        'requiere_fiebre_alta': False
    },
    {
        'id': 'R07',
        'descripcion': 'Regla Bronquitis: tos productiva con dificultad respiratoria y fiebre',
        'enfermedad': 'bronquitis',
        'sintomas_requeridos': ['S02', 'S14', 'S01'],
        'peso': 4,
        'requiere_fiebre_alta': False
    },
    {
        'id': 'R08',
        'descripcion': 'Regla de Urgencia Crítica: dificultad respiratoria severa con fiebre muy alta',
        'enfermedad': 'urgencia_critica',
        'sintomas_requeridos': ['S14'],
        'peso': 10,
        'requiere_temperatura_critica': True,  # Temperatura > 40°C
        'es_urgencia': True
    }
]

# ============================================================
# CLASIFICACIÓN DE CONFIANZA
# ============================================================
NIVELES_CONFIANZA = [
    (90, 100, 'Muy alta', 'success'),
    (70, 89,  'Alta',     'info'),
    (50, 69,  'Media',    'warning'),
    (0,  49,  'Baja',     'danger'),
]

def obtener_nivel_confianza(porcentaje: float) -> tuple:
    """
    Devuelve el nivel textual y color Bootstrap de un porcentaje de confianza.
    
    Args:
        porcentaje: Valor entre 0 y 100.
    
    Returns:
        Tupla (nivel_texto, color_bootstrap)
    """
    for minimo, maximo, nivel, color in NIVELES_CONFIANZA:
        if minimo <= porcentaje <= maximo:
            return nivel, color
    return 'Baja', 'danger'
