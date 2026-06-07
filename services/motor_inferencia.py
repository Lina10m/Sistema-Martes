"""
services/motor_inferencia.py - Motor de Inferencia del Sistema Experto
Implementa el algoritmo de Encadenamiento Hacia Adelante (Forward Chaining)
para analizar síntomas y generar diagnósticos con porcentaje de confianza.
"""

from services.base_conocimiento import (
    BASE_ENFERMEDADES, REGLAS_INFERENCIA, CATALOGO_SINTOMAS,
    obtener_nivel_confianza
)


class MotorInferencia:
    """
    Motor de inferencia basado en encadenamiento hacia adelante (Forward Chaining).
    
    El proceso de inferencia sigue estos pasos:
    1. Cargar los síntomas del paciente como hechos iniciales.
    2. Evaluar cada regla de la base de conocimiento.
    3. Calcular el porcentaje de coincidencia (confianza).
    4. Ordenar diagnósticos por confianza descendente.
    5. Detectar situaciones de urgencia crítica.
    """

    def __init__(self):
        """Inicializa el motor con las reglas y enfermedades de la base de conocimiento."""
        self.reglas = REGLAS_INFERENCIA
        self.enfermedades = BASE_ENFERMEDADES

    def analizar(self, sintomas_seleccionados: list, temperatura: float = None, duracion_dias: int = None) -> dict:
        """
        Ejecuta el proceso completo de inferencia sobre los síntomas del paciente.

        Args:
            sintomas_seleccionados: Lista de códigos de síntomas (ej: ['S01', 'S02', 'S05']).
            temperatura: Temperatura corporal en °C (opcional).
            duracion_dias: Duración de los síntomas en días (opcional).

        Returns:
            Diccionario con el diagnóstico principal, secundarios, confianza y recomendaciones.
        """
        # Convertir lista a conjunto para búsqueda eficiente O(1)
        hechos = set(sintomas_seleccionados)

        # --- Verificar urgencia crítica (R08) PRIMERO ---
        urgencia = self._evaluar_urgencia(hechos, temperatura)

        # --- Evaluar todas las reglas y calcular coincidencias ---
        resultados = []
        for regla in self.reglas:
            if regla.get('es_urgencia'):
                continue  # La urgencia ya fue evaluada aparte

            puntaje = self._evaluar_regla(regla, hechos, temperatura)
            if puntaje > 0:
                enfermedad_key = regla['enfermedad']
                enfermedad_datos = self.enfermedades.get(enfermedad_key, {})

                # Calcular confianza: (síntomas coincidentes / síntomas totales de la regla) * 100
                total_sintomas_regla = len(regla['sintomas_requeridos'])
                sintomas_coincidentes = self._contar_coincidencias(regla['sintomas_requeridos'], hechos)
                confianza = round((sintomas_coincidentes / total_sintomas_regla) * 100, 2)

                nivel, color = obtener_nivel_confianza(confianza)

                resultados.append({
                    'regla_id': regla['id'],
                    'enfermedad': enfermedad_datos.get('nombre', enfermedad_key),
                    'enfermedad_key': enfermedad_key,
                    'confianza': confianza,
                    'nivel_confianza': nivel,
                    'color_confianza': color,
                    'sintomas_coincidentes': sintomas_coincidentes,
                    'total_sintomas_regla': total_sintomas_regla,
                    'nivel_riesgo': enfermedad_datos.get('nivel_riesgo', 'desconocido'),
                    'descripcion': enfermedad_datos.get('descripcion', ''),
                    'recomendaciones': self._obtener_recomendaciones(enfermedad_key)
                })

        # --- Ordenar por confianza descendente ---
        resultados.sort(key=lambda x: x['confianza'], reverse=True)

        # --- Construir resultado final ---
        if not resultados and not urgencia:
            return self._resultado_sin_diagnostico(list(hechos))

        # Si hay urgencia, ponerla como diagnóstico principal absoluto
        diag_principal = urgencia if urgencia else (resultados[0] if resultados else None)
        
        # Si la urgencia es el principal, los secundarios son el resto de resultados
        if urgencia:
            secundarios = resultados[:3]
        else:
            secundarios = resultados[1:4] if len(resultados) > 1 else []

        resultado = {
            'es_urgencia': urgencia is not None,
            'alerta_urgencia': urgencia,
            'sintomas_analizados': list(hechos),
            'total_sintomas': len(hechos),
            'temperatura': temperatura,
            'duracion_dias': duracion_dias,
            'diagnostico_principal': diag_principal,
            'diagnosticos_secundarios': secundarios,
            'todos_los_diagnosticos': resultados
        }

        return resultado

    def _evaluar_regla(self, regla: dict, hechos: set, temperatura: float) -> int:
        """
        Evalúa si una regla se activa dado el conjunto de hechos.

        Args:
            regla: Diccionario con la definición de la regla.
            hechos: Conjunto de síntomas presentes.
            temperatura: Temperatura corporal del paciente.

        Returns:
            Número de síntomas coincidentes (0 si ninguno coincide).
        """
        sintomas_regla = regla['sintomas_requeridos']

        # Contar cuántos síntomas de la regla están en los hechos
        coincidencias = self._contar_coincidencias(sintomas_regla, hechos)

        # Si no hay ninguna coincidencia, la regla no aplica
        if coincidencias == 0:
            return 0

        # Verificar restricción de fiebre alta si la regla la requiere
        if regla.get('requiere_fiebre_alta') and temperatura is not None:
            if temperatura < 38.5:
                # Penalizar la confianza si la fiebre es baja para regla que la requiere alta
                return max(0, coincidencias - 1)

        return coincidencias

    def _evaluar_urgencia(self, hechos: set, temperatura: float) -> dict | None:
        """
        Evalúa la regla R08 de urgencia crítica.
        
        Condición: Dificultad respiratoria (S14) + Temperatura > 40°C

        Returns:
            Diccionario con información de urgencia o None si no aplica.
        """
        tiene_dificultad_respiratoria = 'S14' in hechos
        tiene_fiebre_critica = temperatura is not None and temperatura >= 40.0

        if tiene_dificultad_respiratoria and tiene_fiebre_critica:
            return {
                'regla': 'R08',
                'enfermedad': 'Urgencia Médica Crítica',
                'enfermedad_key': 'urgencia_critica',
                'confianza': 100.0,
                'nivel_confianza': 'Muy alta',
                'color_confianza': 'danger',
                'nivel_riesgo': 'critico',
                'mensaje': '⚠️ ACUDA INMEDIATAMENTE A URGENCIAS',
                'descripcion': (
                    'Se ha detectado dificultad respiratoria severa combinada con fiebre de 40°C o más. '
                    'Esta es una situación de riesgo vital que requiere atención médica inmediata. '
                    'No espere. Llame a emergencias o diríjase al hospital más cercano.'
                ),
                'recomendaciones': [
                    '🚨 LLAME INMEDIATAMENTE A SERVICIOS DE EMERGENCIA (123 / 911)',
                    '🏥 Diríjase al servicio de urgencias del hospital más cercano',
                    'NO conduzca usted mismo si presenta dificultad respiratoria severa',
                    'Permanezca en posición sentada o semi-incorporada'
                ],
                'telefono_emergencias': '123 (Colombia) / 911 (Internacional)',
                'color': 'danger'
            }
        return None

    def _contar_coincidencias(self, sintomas_regla: list, hechos: set) -> int:
        """Cuenta cuántos síntomas de una regla están presentes en los hechos."""
        return sum(1 for sintoma in sintomas_regla if sintoma in hechos)

    def _obtener_recomendaciones(self, enfermedad_key: str) -> list:
        """
        Obtiene las recomendaciones para una enfermedad específica.

        Args:
            enfermedad_key: Clave de la enfermedad en BASE_ENFERMEDADES.

        Returns:
            Lista de recomendaciones en texto.
        """
        enfermedad = self.enfermedades.get(enfermedad_key, {})
        return enfermedad.get('recomendaciones', ['Consulte a un médico para evaluación profesional.'])

    def _resultado_sin_diagnostico(self, sintomas: list) -> dict:
        """
        Genera un resultado cuando el sistema no pudo determinar un diagnóstico.
        
        Args:
            sintomas: Lista de síntomas ingresados.

        Returns:
            Diccionario con diagnóstico indeterminado.
        """
        return {
            'es_urgencia': False,
            'alerta_urgencia': None,
            'sintomas_analizados': sintomas,
            'total_sintomas': len(sintomas),
            'temperatura': None,
            'duracion_dias': None,
            'diagnostico_principal': {
                'enfermedad': 'Diagnóstico indeterminado',
                'enfermedad_key': 'indeterminado',
                'confianza': 0,
                'nivel_confianza': 'Baja',
                'color_confianza': 'secondary',
                'nivel_riesgo': 'desconocido',
                'descripcion': 'El sistema no encontró suficiente coincidencia con las enfermedades conocidas.',
                'recomendaciones': [
                    'Consulte a un médico para una evaluación profesional completa.',
                    'No se automedique sin diagnóstico confirmado.',
                    'Describa todos sus síntomas detalladamente al médico.'
                ]
            },
            'diagnosticos_secundarios': [],
            'todos_los_diagnosticos': []
        }
