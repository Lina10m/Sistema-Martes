/**
 * app.js - Lógica JavaScript del Sistema Experto de Salud
 * Gestiona: modo oscuro, sidebar responsive, animaciones y utilidades UI.
 */

/* =====================================================
   MODO OSCURO / CLARO
   ===================================================== */

const CLAVE_TEMA = 'sistemaExperto_tema';

/**
 * Aplica el tema guardado en localStorage al cargar la página.
 */
function inicializarTema() {
    const temaGuardado = localStorage.getItem(CLAVE_TEMA) || 'light';
    aplicarTema(temaGuardado);
}

/**
 * Alterna entre modo claro y oscuro.
 */
function alternarTema() {
    const temaActual = document.documentElement.getAttribute('data-bs-theme');
    const nuevoTema = temaActual === 'dark' ? 'light' : 'dark';
    aplicarTema(nuevoTema);
    localStorage.setItem(CLAVE_TEMA, nuevoTema);
}

/**
 * Aplica un tema específico al documento.
 * @param {string} tema - 'light' o 'dark'
 */
function aplicarTema(tema) {
    document.documentElement.setAttribute('data-bs-theme', tema);
    const icono = document.getElementById('iconoTema');
    if (icono) {
        icono.className = tema === 'dark'
            ? 'bi bi-sun-fill'
            : 'bi bi-moon-stars-fill';
    }
}

/* =====================================================
   SIDEBAR RESPONSIVE
   ===================================================== */

let sidebarVisible = true;
let overlay = null;

/**
 * Crea el overlay oscuro para el sidebar en móvil.
 */
function crearOverlay() {
    overlay = document.createElement('div');
    overlay.className = 'overlay-sidebar';
    overlay.id = 'overlaySidebar';
    overlay.addEventListener('click', cerrarSidebarMovil);
    document.body.appendChild(overlay);
}

/**
 * Alterna la visibilidad del sidebar.
 */
function alternarSidebar() {
    const sidebar = document.getElementById('sidebar');
    const contenido = document.getElementById('contenidoPrincipal');
    const esMobil = window.innerWidth <= 768;

    if (esMobil) {
        // En móvil: deslizar sidebar sobre el contenido
        sidebar.classList.toggle('sidebar-abierta');
        if (overlay) overlay.classList.toggle('activo');
    } else {
        // En escritorio: contraer/expandir sidebar
        sidebarVisible = !sidebarVisible;
        if (sidebarVisible) {
            sidebar.style.transform = 'translateX(0)';
            contenido.style.marginLeft = 'var(--ancho-sidebar)';
        } else {
            sidebar.style.transform = 'translateX(-100%)';
            contenido.style.marginLeft = '0';
        }
    }
}

/**
 * Cierra el sidebar en móvil al hacer clic en el overlay.
 */
function cerrarSidebarMovil() {
    const sidebar = document.getElementById('sidebar');
    sidebar.classList.remove('sidebar-abierta');
    if (overlay) overlay.classList.remove('activo');
}

/* =====================================================
   ANIMACIÓN DE NÚMEROS EN DASHBOARD
   ===================================================== */

/**
 * Anima el contador de un número desde 0 hasta el valor objetivo.
 * @param {HTMLElement} elemento - Elemento DOM con el número.
 * @param {number} objetivo - Valor final.
 * @param {number} duracion - Duración en ms.
 */
function animarNumero(elemento, objetivo, duracion = 1000) {
    if (isNaN(objetivo)) return;
    let inicio = 0;
    const incremento = objetivo / (duracion / 16);
    const timer = setInterval(() => {
        inicio += incremento;
        if (inicio >= objetivo) {
            clearInterval(timer);
            elemento.textContent = objetivo;
        } else {
            elemento.textContent = Math.floor(inicio);
        }
    }, 16);
}

/**
 * Activa la animación en todos los números de las tarjetas del dashboard.
 */
function inicializarAnimacionesNumericas() {
    const numeros = document.querySelectorAll('.tarjeta-numero');
    numeros.forEach(el => {
        const valor = parseInt(el.textContent.trim(), 10);
        if (!isNaN(valor)) {
            el.textContent = '0';
            setTimeout(() => animarNumero(el, valor), 300);
        }
    });
}

/* =====================================================
   CIERRE AUTOMÁTICO DE ALERTAS FLASH
   ===================================================== */

/**
 * Cierra automáticamente las alertas flash después de 5 segundos.
 */
function configurarAlertasAutoCierre() {
    const alertas = document.querySelectorAll('.alerta-flash');
    alertas.forEach(alerta => {
        setTimeout(() => {
            const instancia = bootstrap.Alert.getOrCreateInstance(alerta);
            if (instancia) instancia.close();
        }, 5000);
    });
}

/* =====================================================
   INICIALIZACIÓN GENERAL
   ===================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // Aplicar tema guardado
    inicializarTema();

    // Crear overlay para sidebar móvil
    crearOverlay();

    // Botón de alternar modo oscuro
    const btnTema = document.getElementById('btnModoOscuro');
    if (btnTema) btnTema.addEventListener('click', alternarTema);

    // Botón de alternar sidebar
    const btnSidebar = document.getElementById('btnToggleSidebar');
    if (btnSidebar) btnSidebar.addEventListener('click', alternarSidebar);

    // Animaciones numéricas del dashboard
    inicializarAnimacionesNumericas();

    // Auto-cerrar alertas flash
    configurarAlertasAutoCierre();

    // Marcar enlace activo en sidebar según URL actual
    marcarEnlaceActivo();
});

/**
 * Marca como activo el enlace del sidebar que corresponde a la ruta actual.
 */
function marcarEnlaceActivo() {
    const rutaActual = window.location.pathname;
    const enlaces = document.querySelectorAll('.nav-enlace');
    enlaces.forEach(enlace => {
        const href = enlace.getAttribute('href');
        if (href && rutaActual.startsWith(href) && href !== '/') {
            enlace.classList.add('activo');
        }
    });
}

/**
 * Ajuste responsivo al redimensionar la ventana.
 */
window.addEventListener('resize', () => {
    const sidebar = document.getElementById('sidebar');
    const contenido = document.getElementById('contenidoPrincipal');

    if (window.innerWidth > 768) {
        // Restaurar sidebar en escritorio
        sidebar.classList.remove('sidebar-abierta');
        if (overlay) overlay.classList.remove('activo');
        sidebar.style.transform = '';
        contenido.style.marginLeft = '';
    }
});
