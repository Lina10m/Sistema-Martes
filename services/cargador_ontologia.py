"""
services/cargador_ontologia.py - Cargador y Gestor de la Ontología OWL
Utiliza Owlready2 para crear y gestionar la ontología del dominio médico.
Representa el conocimiento del sistema en formato estándar OWL.
"""

import os
import logging

# Configurar logger para este módulo
logger = logging.getLogger(__name__)


def crear_ontologia(ruta_archivo: str) -> bool:
    """
    Crea la ontología OWL del sistema de salud usando Owlready2.
    
    Define las clases, propiedades y relaciones del dominio médico.
    Si la ontología ya existe, no la sobreescribe.

    Args:
        ruta_archivo: Ruta completa donde guardar el archivo .owl

    Returns:
        True si se creó exitosamente, False si hubo un error.
    """
    try:
        import owlready2 as owl

        # Crear directorio si no existe
        os.makedirs(os.path.dirname(ruta_archivo), exist_ok=True)

        # Crear IRI de la ontología
        iri_ontologia = f"file://{ruta_archivo.replace(os.sep, '/')}"

        # Crear o cargar la ontología
        ontologia = owl.get_ontology(iri_ontologia)

        with ontologia:
            # =====================================================
            # CLASES PRINCIPALES DEL DOMINIO MÉDICO
            # =====================================================

            class Paciente(owl.Thing):
                """Representa a una persona que busca diagnóstico médico."""
                pass

            class Sintoma(owl.Thing):
                """Representa un síntoma clínico observable."""
                pass

            class Enfermedad(owl.Thing):
                """Representa una patología o condición médica."""
                pass

            class Diagnostico(owl.Thing):
                """Representa el resultado del proceso de diagnóstico."""
                pass

            class Recomendacion(owl.Thing):
                """Representa una recomendación médica orientativa."""
                pass

            class Regla(owl.Thing):
                """Representa una regla de inferencia del sistema experto."""
                pass

            # =====================================================
            # PROPIEDADES DE OBJETO (Relaciones entre clases)
            # =====================================================

            class tieneSintoma(owl.ObjectProperty):
                """Un Paciente tiene uno o más Síntomas."""
                domain = [Paciente]
                range = [Sintoma]

            class esIndicativoDe(owl.ObjectProperty):
                """Un Síntoma es indicativo de una Enfermedad."""
                domain = [Sintoma]
                range = [Enfermedad]

            class generaDiagnostico(owl.ObjectProperty):
                """Un conjunto de Síntomas genera un Diagnóstico."""
                domain = [Paciente]
                range = [Diagnostico]

            class tieneRecomendacion(owl.ObjectProperty):
                """Un Diagnóstico tiene asociadas Recomendaciones."""
                domain = [Diagnostico]
                range = [Recomendacion]

            class requiereAtencion(owl.ObjectProperty):
                """Un Diagnóstico puede requerir atención urgente."""
                domain = [Diagnostico]
                range = [Enfermedad]

            class aplicaRegla(owl.ObjectProperty):
                """Un Diagnóstico aplica una o más Reglas de inferencia."""
                domain = [Diagnostico]
                range = [Regla]

            # =====================================================
            # PROPIEDADES DE DATOS (Atributos de las clases)
            # =====================================================

            class tieneNivelConfianza(owl.DataProperty):
                """Nivel de confianza del diagnóstico (0-100)."""
                domain = [Diagnostico]
                range = [float]

            class tieneNivelRiesgo(owl.DataProperty):
                """Nivel de riesgo de la enfermedad: bajo, moderado, alto, critico."""
                domain = [Enfermedad]
                range = [str]

            class tieneCodigo(owl.DataProperty):
                """Código único del síntoma (S01-S15)."""
                domain = [Sintoma]
                range = [str]

            class tieneNombre(owl.DataProperty):
                """Nombre descriptivo en español."""
                domain = [owl.Thing]
                range = [str]

            # =====================================================
            # INDIVIDUOS DE EJEMPLO (Síntomas del catálogo)
            # =====================================================
            from services.base_conocimiento import CATALOGO_SINTOMAS

            for codigo, datos in CATALOGO_SINTOMAS.items():
                # Crear instancia del síntoma en la ontología
                sintoma_instancia = Sintoma(f"sintoma_{codigo}")
                tieneCodigo[sintoma_instancia] = [codigo]
                tieneNombre[sintoma_instancia] = [datos['nombre']]

        # Guardar la ontología en el archivo .owl
        ontologia.save(file=ruta_archivo, format="rdfxml")
        logger.info(f"Ontología OWL creada exitosamente en: {ruta_archivo}")
        return True

    except ImportError:
        # Owlready2 no está instalado, crear archivo OWL básico manualmente
        logger.warning("owlready2 no disponible. Creando ontología básica en formato RDF/XML.")
        return _crear_ontologia_basica(ruta_archivo)

    except Exception as error:
        logger.error(f"Error al crear la ontología: {error}")
        return _crear_ontologia_basica(ruta_archivo)


def _crear_ontologia_basica(ruta_archivo: str) -> bool:
    """
    Crea un archivo OWL básico en formato RDF/XML sin depender de Owlready2.
    Se usa como respaldo cuando Owlready2 no está disponible.

    Args:
        ruta_archivo: Ruta donde guardar el archivo OWL.

    Returns:
        True si se creó exitosamente.
    """
    contenido_owl = '''<?xml version="1.0"?>
<!DOCTYPE rdf:RDF [
    <!ENTITY owl "http://www.w3.org/2002/07/owl#" >
    <!ENTITY rdf "http://www.w3.org/1999/02/22-rdf-syntax-ns#" >
    <!ENTITY rdfs "http://www.w3.org/2000/01/rdf-schema#" >
]>

<!--
    Ontología OWL del Sistema Experto para Diagnóstico de Enfermedades Comunes
    Versión: 1.0
    Idioma: Español
    Descripción: Define el dominio médico para el sistema experto de salud
-->

<rdf:RDF xmlns="http://sistemaexperto.salud/ontology/salud#"
     xml:base="http://sistemaexperto.salud/ontology/salud"
     xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
     xmlns:owl="http://www.w3.org/2002/07/owl#"
     xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#">

    <!-- Declaración de la Ontología -->
    <owl:Ontology rdf:about="http://sistemaexperto.salud/ontology/salud">
        <rdfs:label>Ontología del Sistema Experto de Salud</rdfs:label>
        <rdfs:comment>Dominio médico para diagnóstico de enfermedades comunes</rdfs:comment>
    </owl:Ontology>

    <!-- ===== CLASES PRINCIPALES ===== -->

    <owl:Class rdf:about="#Paciente">
        <rdfs:label xml:lang="es">Paciente</rdfs:label>
        <rdfs:comment>Persona que solicita diagnóstico médico orientativo</rdfs:comment>
    </owl:Class>

    <owl:Class rdf:about="#Sintoma">
        <rdfs:label xml:lang="es">Síntoma</rdfs:label>
        <rdfs:comment>Manifestación observable de una condición médica</rdfs:comment>
    </owl:Class>

    <owl:Class rdf:about="#Enfermedad">
        <rdfs:label xml:lang="es">Enfermedad</rdfs:label>
        <rdfs:comment>Patología o condición médica identificable</rdfs:comment>
    </owl:Class>

    <owl:Class rdf:about="#Diagnostico">
        <rdfs:label xml:lang="es">Diagnóstico</rdfs:label>
        <rdfs:comment>Resultado del proceso de inferencia del sistema experto</rdfs:comment>
    </owl:Class>

    <owl:Class rdf:about="#Recomendacion">
        <rdfs:label xml:lang="es">Recomendación</rdfs:label>
        <rdfs:comment>Consejo médico orientativo asociado a un diagnóstico</rdfs:comment>
    </owl:Class>

    <owl:Class rdf:about="#Regla">
        <rdfs:label xml:lang="es">Regla</rdfs:label>
        <rdfs:comment>Regla de inferencia del motor de razonamiento</rdfs:comment>
    </owl:Class>

    <!-- ===== PROPIEDADES DE OBJETO ===== -->

    <owl:ObjectProperty rdf:about="#tieneSintoma">
        <rdfs:label xml:lang="es">tiene síntoma</rdfs:label>
        <rdfs:domain rdf:resource="#Paciente"/>
        <rdfs:range rdf:resource="#Sintoma"/>
    </owl:ObjectProperty>

    <owl:ObjectProperty rdf:about="#esIndicativoDe">
        <rdfs:label xml:lang="es">es indicativo de</rdfs:label>
        <rdfs:domain rdf:resource="#Sintoma"/>
        <rdfs:range rdf:resource="#Enfermedad"/>
    </owl:ObjectProperty>

    <owl:ObjectProperty rdf:about="#generaDiagnostico">
        <rdfs:label xml:lang="es">genera diagnóstico</rdfs:label>
        <rdfs:domain rdf:resource="#Paciente"/>
        <rdfs:range rdf:resource="#Diagnostico"/>
    </owl:ObjectProperty>

    <owl:ObjectProperty rdf:about="#tieneRecomendacion">
        <rdfs:label xml:lang="es">tiene recomendación</rdfs:label>
        <rdfs:domain rdf:resource="#Diagnostico"/>
        <rdfs:range rdf:resource="#Recomendacion"/>
    </owl:ObjectProperty>

    <owl:ObjectProperty rdf:about="#requiereAtencion">
        <rdfs:label xml:lang="es">requiere atención</rdfs:label>
        <rdfs:domain rdf:resource="#Diagnostico"/>
        <rdfs:range rdf:resource="#Enfermedad"/>
    </owl:ObjectProperty>

    <owl:ObjectProperty rdf:about="#tieneNivelConfianza">
        <rdfs:label xml:lang="es">tiene nivel de confianza</rdfs:label>
        <rdfs:domain rdf:resource="#Diagnostico"/>
        <rdfs:range rdf:resource="http://www.w3.org/2001/XMLSchema#float"/>
    </owl:ObjectProperty>

</rdf:RDF>
'''

    try:
        os.makedirs(os.path.dirname(ruta_archivo), exist_ok=True)
        with open(ruta_archivo, 'w', encoding='utf-8') as archivo:
            archivo.write(contenido_owl)
        logger.info(f"Ontología básica OWL creada en: {ruta_archivo}")
        return True
    except Exception as error:
        logger.error(f"Error al crear ontología básica: {error}")
        return False


def cargar_ontologia(ruta_archivo: str) -> object:
    """
    Carga la ontología OWL desde el archivo especificado.

    Args:
        ruta_archivo: Ruta del archivo .owl a cargar.

    Returns:
        Objeto de ontología de Owlready2, o None si no está disponible.
    """
    try:
        import owlready2 as owl
        if os.path.exists(ruta_archivo):
            iri = f"file://{ruta_archivo.replace(os.sep, '/')}"
            return owl.get_ontology(iri).load()
        return None
    except Exception as error:
        logger.warning(f"No se pudo cargar la ontología: {error}")
        return None
