"""
app.py - Aplicación Flask principal del Sistema Experto de Salud
Punto de entrada de la aplicación web. Registra rutas y configura la BD.
"""

import json
import os
import logging
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from models import db
from models.paciente import Paciente
from models.diagnostico import Diagnostico
from config import ConfiguracionDesarrollo

# Configurar logging en español
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def crear_app():
    """Fábrica de aplicación Flask. Inicializa extensiones y rutas."""
    app = Flask(__name__)
    app.config.from_object(ConfiguracionDesarrollo)

    # Crear carpetas necesarias
    os.makedirs(app.config['CARPETA_REPORTES'], exist_ok=True)
    os.makedirs(app.config['CARPETA_ONTOLOGIA'], exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), 'database'), exist_ok=True)

    # Inicializar SQLAlchemy
    db.init_app(app)

    # Importar modelos explícitamente para que db.create_all() los detecte
    from models.paciente import Paciente
    from models.enfermedad import Enfermedad
    from models.sintoma import Sintoma
    from models.diagnostico import Diagnostico

    with app.app_context():
        db.create_all()
        _cargar_datos_prueba()
        _inicializar_ontologia(app)

    # ─────────────────────────────────────────────
    # RUTAS PRINCIPALES
    # ─────────────────────────────────────────────

    @app.route('/')
    def inicio():
        return redirect(url_for('dashboard'))

    @app.route('/dashboard')
    def dashboard():
        total_pacientes = Paciente.query.count()
        total_diagnosticos = Diagnostico.query.count()
        casos_urgencia = Diagnostico.query.filter_by(es_urgencia=True).count()

        # Enfermedad más frecuente
        from sqlalchemy import func
        resultado = db.session.query(
            Diagnostico.enfermedad_principal,
            func.count(Diagnostico.enfermedad_principal).label('total')
        ).group_by(Diagnostico.enfermedad_principal).order_by(func.count(Diagnostico.enfermedad_principal).desc()).first()
        enfermedad_frecuente = resultado[0] if resultado else 'Sin datos'

        # Datos para gráficas (Chart.js)
        datos_enfermedades = db.session.query(
            Diagnostico.enfermedad_principal,
            func.count(Diagnostico.enfermedad_principal).label('total')
        ).group_by(Diagnostico.enfermedad_principal).all()

        etiquetas = [r[0] or 'Indeterminado' for r in datos_enfermedades]
        valores = [r[1] for r in datos_enfermedades]

        diagnosticos_recientes = Diagnostico.query.order_by(Diagnostico.fecha.desc()).limit(5).all()

        return render_template('dashboard.html',
            total_pacientes=total_pacientes,
            total_diagnosticos=total_diagnosticos,
            casos_urgencia=casos_urgencia,
            enfermedad_frecuente=enfermedad_frecuente,
            etiquetas_grafica=json.dumps(etiquetas),
            valores_grafica=json.dumps(valores),
            diagnosticos_recientes=diagnosticos_recientes
        )

    # ─── PACIENTES ───────────────────────────────

    @app.route('/pacientes')
    def pacientes():
        busqueda = request.args.get('q', '')
        if busqueda:
            lista = Paciente.query.filter(
                Paciente.nombre.ilike(f'%{busqueda}%') |
                Paciente.documento.ilike(f'%{busqueda}%')
            ).all()
        else:
            lista = Paciente.query.order_by(Paciente.fecha_registro.desc()).all()
        return render_template('pacientes.html', pacientes=lista, busqueda=busqueda)

    @app.route('/pacientes/nuevo', methods=['POST'])
    def crear_paciente():
        try:
            documento = request.form['documento']
            # Verificar si ya existe el documento
            existente = Paciente.query.filter_by(documento=documento).first()
            if existente:
                flash(f'Error: Ya existe un paciente registrado con el documento {documento}.', 'danger')
                return redirect(url_for('pacientes'))

            edad_str = request.form.get('edad', '0')
            edad = int(edad_str) if edad_str.isdigit() else 0

            p = Paciente(
                nombre=request.form['nombre'],
                documento=documento,
                edad=edad,
                sexo=request.form['sexo'],
                telefono=request.form.get('telefono', ''),
                correo=request.form.get('correo', '')
            )
            db.session.add(p)
            db.session.commit()
            flash('Paciente registrado exitosamente.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error inesperado al registrar paciente: {str(e)}', 'danger')
        return redirect(url_for('pacientes'))

    @app.route('/pacientes/editar/<int:id>', methods=['POST'])
    def editar_paciente(id):
        p = db.get_or_404(Paciente, id)
        try:
            documento = request.form['documento']
            # Verificar si el documento ya pertenece a otro paciente
            existente = Paciente.query.filter(Paciente.documento == documento, Paciente.id != id).first()
            if existente:
                flash(f'Error: El documento {documento} ya está registrado en otro paciente.', 'danger')
                return redirect(url_for('pacientes'))

            edad_str = request.form.get('edad', '0')
            edad = int(edad_str) if edad_str.isdigit() else 0

            p.nombre = request.form['nombre']
            p.documento = documento
            p.edad = edad
            p.sexo = request.form['sexo']
            p.telefono = request.form.get('telefono', '')
            p.correo = request.form.get('correo', '')
            db.session.commit()
            flash('Paciente actualizado correctamente.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error inesperado al actualizar: {str(e)}', 'danger')
        return redirect(url_for('pacientes'))

    @app.route('/pacientes/eliminar/<int:id>', methods=['POST'])
    def eliminar_paciente(id):
        p = db.get_or_404(Paciente, id)
        try:
            db.session.delete(p)
            db.session.commit()
            flash('Paciente eliminado correctamente.', 'warning')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al eliminar: {str(e)}', 'danger')
        return redirect(url_for('pacientes'))

    @app.route('/api/paciente/<int:id>')
    def api_paciente(id):
        p = db.get_or_404(Paciente, id)
        return jsonify(p.to_dict())

    # ─── DIAGNÓSTICO ──────────────────────────────

    @app.route('/diagnostico')
    def diagnostico():
        from services.base_conocimiento import CATALOGO_SINTOMAS
        pacientes_lista = Paciente.query.order_by(Paciente.nombre).all()
        return render_template('diagnostico.html',
            pacientes=pacientes_lista,
            sintomas=CATALOGO_SINTOMAS
        )

    @app.route('/diagnostico/procesar', methods=['POST'])
    def procesar_diagnostico():
        from services.motor_inferencia import MotorInferencia

        paciente_id = request.form.get('paciente_id')
        temperatura_str = request.form.get('temperatura', '')
        duracion_str = request.form.get('duracion_dias', '')
        sintomas_sel = request.form.getlist('sintomas')

        if not paciente_id:
            flash('Debe seleccionar un paciente.', 'danger')
            return redirect(url_for('diagnostico'))
        if not sintomas_sel:
            flash('Debe seleccionar al menos un síntoma.', 'danger')
            return redirect(url_for('diagnostico'))

        temperatura = float(temperatura_str) if temperatura_str else None
        duracion = int(duracion_str) if duracion_str else None

        motor = MotorInferencia()
        resultado = motor.analizar(sintomas_sel, temperatura, duracion)

        # Guardar diagnóstico en la base de datos
        diag_principal = resultado.get('diagnostico_principal') or {}
        secundarios = resultado.get('diagnosticos_secundarios', [])
        recomendaciones = diag_principal.get('recomendaciones', [])

        nuevo_diag = Diagnostico(
            paciente_id=int(paciente_id),
            sintomas_json=json.dumps(sintomas_sel),
            temperatura=temperatura,
            duracion_dias=duracion,
            enfermedad_principal=diag_principal.get('enfermedad', 'Indeterminado'),
            confianza=diag_principal.get('confianza', 0),
            nivel_confianza=diag_principal.get('nivel_confianza', 'Baja'),
            diagnosticos_secundarios_json=json.dumps([d['enfermedad'] for d in secundarios]),
            recomendaciones_json=json.dumps(recomendaciones),
            es_urgencia=resultado.get('es_urgencia', False)
        )
        db.session.add(nuevo_diag)
        db.session.commit()

        return redirect(url_for('resultado', id=nuevo_diag.id))

    @app.route('/resultado/<int:id>')
    def resultado(id):
        from services.base_conocimiento import CATALOGO_SINTOMAS
        diag = db.get_or_404(Diagnostico, id)
        paciente = db.session.get(Paciente, diag.paciente_id)
        nombres_sintomas = {c: d['nombre'] for c, d in CATALOGO_SINTOMAS.items()}
        return render_template('resultado.html',
            diagnostico=diag,
            paciente=paciente,
            nombres_sintomas=nombres_sintomas
        )

    # ─── HISTORIAL ───────────────────────────────

    @app.route('/historial')
    def historial():
        from services.base_conocimiento import CATALOGO_SINTOMAS
        paciente_id = request.args.get('paciente_id', '')
        lista_diag = Diagnostico.query.order_by(Diagnostico.fecha.desc())
        if paciente_id:
            lista_diag = lista_diag.filter_by(paciente_id=int(paciente_id))
        lista_diag = lista_diag.all()
        pacientes_lista = Paciente.query.order_by(Paciente.nombre).all()
        nombres_sintomas = {c: d['nombre'] for c, d in CATALOGO_SINTOMAS.items()}
        return render_template('historial.html',
            diagnosticos=lista_diag,
            pacientes=pacientes_lista,
            paciente_filtro=paciente_id,
            nombres_sintomas=nombres_sintomas
        )

    # ─── REPORTES / PDF ──────────────────────────

    @app.route('/reportes')
    def reportes():
        lista_diag = Diagnostico.query.order_by(Diagnostico.fecha.desc()).all()
        return render_template('reportes.html', diagnosticos=lista_diag)

    @app.route('/reporte/pdf/<int:id>')
    def reporte_pdf(id):
        from services.base_conocimiento import CATALOGO_SINTOMAS
        diag = db.get_or_404(Diagnostico, id)
        paciente = db.session.get(Paciente, diag.paciente_id)
        nombres_sintomas = {c: d['nombre'] for c, d in CATALOGO_SINTOMAS.items()}

        ruta_pdf = _generar_pdf_diagnostico(diag, paciente, nombres_sintomas, app.config['CARPETA_REPORTES'])
        if ruta_pdf:
            return send_file(ruta_pdf, as_attachment=True,
                download_name=f'diagnostico_{id}_{paciente.nombre.replace(" ","_")}.pdf')
        flash('Error al generar el PDF.', 'danger')
        return redirect(url_for('resultado', id=id))

    return app


# ─────────────────────────────────────────────────────────
# FUNCIONES AUXILIARES
# ─────────────────────────────────────────────────────────

def _cargar_datos_prueba():
    """Carga datos iniciales de prueba si la base de datos está vacía."""
    if Paciente.query.count() > 0:
        return

    logger.info("Cargando datos de prueba en la base de datos...")

    pacientes_prueba = [
        Paciente(nombre='Carlos Andrés Gómez', documento='12345678', edad=35, sexo='M',
                 telefono='3001234567', correo='carlos@correo.com'),
        Paciente(nombre='María Fernanda López', documento='87654321', edad=28, sexo='F',
                 telefono='3109876543', correo='maria@correo.com'),
        Paciente(nombre='Juan Pablo Martínez', documento='11223344', edad=45, sexo='M',
                 telefono='3201122334', correo='juan@correo.com'),
        Paciente(nombre='Ana Sofía Rodríguez', documento='44332211', edad=32, sexo='F',
                 telefono='3114433221', correo='ana@correo.com'),
        Paciente(nombre='Luis Ernesto Pérez', documento='55667788', edad=60, sexo='M',
                 telefono='3005566778', correo='luis@correo.com'),
    ]
    for p in pacientes_prueba:
        db.session.add(p)
    db.session.flush()

    # Diagnósticos de prueba
    diagnosticos_prueba = [
        Diagnostico(paciente_id=pacientes_prueba[0].id,
                    fecha=datetime(2024, 6, 1, 10, 0),
                    sintomas_json=json.dumps(['S01', 'S02', 'S06', 'S13', 'S05']),
                    temperatura=38.9, duracion_dias=3,
                    enfermedad_principal='Influenza', confianza=100.0,
                    nivel_confianza='Muy alta',
                    recomendaciones_json=json.dumps(['Reposo absoluto', 'Hidratación abundante']),
                    diagnosticos_secundarios_json=json.dumps(['Bronquitis']),
                    es_urgencia=False),
        Diagnostico(paciente_id=pacientes_prueba[1].id,
                    fecha=datetime(2024, 6, 3, 14, 30),
                    sintomas_json=json.dumps(['S04', 'S02', 'S03']),
                    temperatura=37.5, duracion_dias=2,
                    enfermedad_principal='Resfriado Común', confianza=75.0,
                    nivel_confianza='Alta',
                    recomendaciones_json=json.dumps(['Reposo', 'Descongestionantes nasales']),
                    diagnosticos_secundarios_json=json.dumps(['Faringitis']),
                    es_urgencia=False),
        Diagnostico(paciente_id=pacientes_prueba[2].id,
                    fecha=datetime(2024, 6, 5, 9, 0),
                    sintomas_json=json.dumps(['S07', 'S08', 'S09']),
                    temperatura=37.8, duracion_dias=1,
                    enfermedad_principal='Gastroenteritis', confianza=100.0,
                    nivel_confianza='Muy alta',
                    recomendaciones_json=json.dumps(['Suero oral', 'Dieta blanda']),
                    diagnosticos_secundarios_json=json.dumps([]),
                    es_urgencia=False),
        Diagnostico(paciente_id=pacientes_prueba[3].id,
                    fecha=datetime(2024, 6, 6, 16, 0),
                    sintomas_json=json.dumps(['S10', 'S11']),
                    temperatura=36.8, duracion_dias=4,
                    enfermedad_principal='Conjuntivitis', confianza=100.0,
                    nivel_confianza='Muy alta',
                    recomendaciones_json=json.dumps(['Colirios prescritos', 'No compartir toallas']),
                    diagnosticos_secundarios_json=json.dumps([]),
                    es_urgencia=False),
        Diagnostico(paciente_id=pacientes_prueba[4].id,
                    fecha=datetime(2024, 6, 7, 11, 0),
                    sintomas_json=json.dumps(['S02', 'S14', 'S01']),
                    temperatura=38.2, duracion_dias=5,
                    enfermedad_principal='Bronquitis', confianza=100.0,
                    nivel_confianza='Muy alta',
                    recomendaciones_json=json.dumps(['Consultar médico', 'Evitar humo']),
                    diagnosticos_secundarios_json=json.dumps(['Influenza']),
                    es_urgencia=False),
    ]
    for d in diagnosticos_prueba:
        db.session.add(d)

    db.session.commit()
    logger.info("Datos de prueba cargados correctamente.")


def _inicializar_ontologia(app):
    """Crea la ontología OWL si no existe."""
    from services.cargador_ontologia import crear_ontologia
    ruta = os.path.join(app.config['CARPETA_ONTOLOGIA'], 'salud.owl')
    if not os.path.exists(ruta):
        crear_ontologia(ruta)


def _generar_pdf_diagnostico(diag, paciente, nombres_sintomas, carpeta_reportes):
    """Genera un archivo PDF con el reporte del diagnóstico."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.units import cm

        nombre_archivo = f'diagnostico_{diag.id}.pdf'
        ruta_pdf = os.path.join(carpeta_reportes, nombre_archivo)

        doc = SimpleDocTemplate(ruta_pdf, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        estilos = getSampleStyleSheet()
        estilo_titulo = ParagraphStyle('Titulo', parent=estilos['Title'],
                                       fontSize=18, textColor=colors.HexColor('#1a73e8'), spaceAfter=12)
        estilo_subtitulo = ParagraphStyle('Subtitulo', parent=estilos['Heading2'],
                                          fontSize=13, textColor=colors.HexColor('#2c3e50'), spaceAfter=6)
        estilo_normal = estilos['Normal']
        estilo_normal.fontSize = 11

        contenido = []

        # Encabezado
        contenido.append(Paragraph('Sistema Experto para Diagnóstico de Enfermedades', estilo_titulo))
        contenido.append(Paragraph('Reporte de Diagnóstico Médico Orientativo', estilos['Heading3']))
        contenido.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#1a73e8')))
        contenido.append(Spacer(1, 0.4*cm))

        # Advertencia
        advertencia = ParagraphStyle('Advertencia', parent=estilos['Normal'],
                                     backColor=colors.HexColor('#fff3cd'), borderColor=colors.HexColor('#ffc107'),
                                     borderWidth=1, borderPadding=8, fontSize=9)
        contenido.append(Paragraph(
            '⚠️ IMPORTANTE: Este diagnóstico es orientativo y NO reemplaza la consulta con un médico profesional.',
            advertencia))
        contenido.append(Spacer(1, 0.4*cm))

        # Datos del paciente
        contenido.append(Paragraph('Datos del Paciente', estilo_subtitulo))
        datos_paciente = [
            ['Campo', 'Información'],
            ['Nombre completo', paciente.nombre],
            ['Documento', paciente.documento],
            ['Edad', f'{paciente.edad} años'],
            ['Sexo', 'Masculino' if paciente.sexo == 'M' else 'Femenino'],
            ['Teléfono', paciente.telefono or 'No registrado'],
            ['Correo', paciente.correo or 'No registrado'],
            ['Fecha del diagnóstico', diag.fecha.strftime('%d/%m/%Y %H:%M') if diag.fecha else 'N/A'],
        ]
        tabla_paciente = Table(datos_paciente, colWidths=[5*cm, 11*cm])
        tabla_paciente.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        contenido.append(tabla_paciente)
        contenido.append(Spacer(1, 0.4*cm))

        # Síntomas
        contenido.append(Paragraph('Síntomas Registrados', estilo_subtitulo))
        sintomas_list = diag.obtener_sintomas()
        sintomas_texto = ', '.join([nombres_sintomas.get(s, s) for s in sintomas_list])
        if diag.temperatura:
            sintomas_texto += f' | Temperatura: {diag.temperatura}°C'
        if diag.duracion_dias:
            sintomas_texto += f' | Duración: {diag.duracion_dias} días'
        contenido.append(Paragraph(sintomas_texto, estilo_normal))
        contenido.append(Spacer(1, 0.4*cm))

        # Diagnóstico principal
        contenido.append(Paragraph('Diagnóstico Principal', estilo_subtitulo))
        datos_diag = [
            ['Enfermedad detectada', diag.enfermedad_principal or 'Indeterminado'],
            ['Porcentaje de confianza', f'{diag.confianza:.1f}%'],
            ['Nivel de confianza', diag.nivel_confianza or 'Baja'],
            ['Situación de urgencia', 'SÍ - ACUDA A URGENCIAS' if diag.es_urgencia else 'No'],
        ]
        tabla_diag = Table(datos_diag, colWidths=[6*cm, 10*cm])
        tabla_diag.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor('#e8f0fe'), colors.white]),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        contenido.append(tabla_diag)
        contenido.append(Spacer(1, 0.4*cm))

        # Recomendaciones
        contenido.append(Paragraph('Recomendaciones', estilo_subtitulo))
        for rec in diag.obtener_recomendaciones():
            contenido.append(Paragraph(f'• {rec}', estilo_normal))
        contenido.append(Spacer(1, 0.4*cm))

        # Pie de página
        contenido.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
        pie = ParagraphStyle('Pie', parent=estilos['Normal'], fontSize=8, textColor=colors.grey)
        contenido.append(Paragraph(
            f'Generado por el Sistema Experto de Salud el {datetime.now().strftime("%d/%m/%Y %H:%M")}. '
            'Este reporte es de carácter informativo únicamente.', pie))

        doc.build(contenido)
        return ruta_pdf

    except Exception as e:
        logger.error(f'Error al generar PDF: {e}')
        return None


# Punto de entrada
if __name__ == '__main__':
    app = crear_app()
    logger.info("Sistema Experto de Salud iniciando en http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
