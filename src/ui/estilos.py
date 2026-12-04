
"""
estilos.py
Sistema global de diseño visual - Proyecto HCE MVP.
"""

import streamlit as st


def aplicar_estilos_generales():

    st.markdown("""
    <style>

    /* ==================================
       1. PALETA Y CONFIGURACIÓN GENERAL
    ================================== */

    :root {
        --hce-primary: #17465B;
        --hce-dark: #102B40;
        --hce-blue: #2563EB;
        --hce-green: #0B9878;
        --hce-background: #F3F7FA;
        --hce-white: #FFFFFF;
        --hce-text: #263B4D;
        --hce-muted: #64748B;
        --hce-border: #E1EAF0;
    }

    .stApp {
        background-color: var(--hce-background);
        color: var(--hce-text);
        font-family: "Segoe UI", sans-serif;
    }


    /* ==================================
       2. ÁREA PRINCIPAL
    ================================== */

    .block-container {
        max-width: 1500px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        padding-left: 3rem;
        padding-right: 3rem;
    }


    /* ==================================
       3. MENÚ LATERAL
    ================================== */

    section[data-testid="stSidebar"] {
        background-color: var(--hce-dark);
        border-right: 1px solid #25465B;
    }

    section[data-testid="stSidebar"] > div {
        background-color: var(--hce-dark);
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: var(--hce-white);
    }

    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #E5EEF4;
    }

    section[data-testid="stSidebar"] hr {
        border-color: #365469;
        margin-top: 0.6rem;
        margin-bottom: 0.6rem;
    }

    section[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: transparent;
        border-color: transparent;
        box-shadow: none;
    }


    /* ==================================
       4. TÍTULOS Y TEXTOS
    ================================== */

    h1, h2, h3 {
        color: var(--hce-dark);
        font-weight: 600;
        letter-spacing: -0.4px;
    }

    p {
        line-height: 1.65;
    }


    /* ==================================
       5. TARJETAS Y MÉTRICAS
    ================================== */

    div[class*="st-key-inicio_tarjeta_"] {
        height: 100%;
    }

    /* Botón con apariencia de tarjeta */

    div[class*="st-key-inicio_tarjeta_"] .stButton button {
        width: 100%;
        min-height: 180px;
        height: 180px;

        display: flex;
        align-items: flex-start;
        justify-content: flex-start;

        text-align: left;
        white-space: pre-wrap;

        padding: 22px 18px;

        background-color: var(--hce-white);
        color: var(--hce-text);

        border: 1px solid var(--hce-muted);
        border-radius: 16px;

        /* Efecto 3D sutil + sombra más oscura */
        box-shadow: 
            0 3px 0 rgba(16, 43, 64, 0.18),          /* 1. Borde inferior sólido (grosor 3D) */
            0 8px 18px rgba(16, 43, 64, 0.16),        /* 2. Sombra ambiental más oscura */
            inset 0 1px 0 rgba(255, 255, 255, 0.9);   /* 3. Brillo superior sutil */

        transition: all 0.25s ease;
    }

    /* Contenido del botón */

    div[class*="st-key-inicio_tarjeta_"] .stButton button p {
        line-height: 1.6;
        font-size: 12px;
    }

    /* Títulos */

    div[class*="st-key-inicio_tarjeta_"] .stButton button strong {
        color: var(--hce-dark);
        font-size: 15px;
        font-weight: 700;
    }

    /* Efecto hover */

    div[class*="st-key-inicio_tarjeta_"] .stButton button:hover {
        background-color: #E8F5F2;
        border-color: var(--hce-green);
        transform: translateY(-5px);
        box-shadow: 0 10px 24px rgba(11, 152, 120, 0.35);
        color: var(--hce-dark);
    }

   /* Iconos grandes como marca de agua */

    div[class*="st-key-inicio_tarjeta_"] .stButton > button {
        position: relative;
        overflow: hidden;
        isolation: isolate;
    }

    div[class*="st-key-inicio_tarjeta_"] .stButton > button::before {
        position: absolute;
        right: 8px;
        bottom: 0;

        font-size: 112px;
        line-height: 1;

        opacity: 0.10;
        z-index: 0;
        pointer-events: none;

        transition: all 0.3s ease;
    }

    div[class*="st-key-inicio_tarjeta_captura"] .stButton > button::before {
        content: "📋";
    }

    div[class*="st-key-inicio_tarjeta_iot"] .stButton > button::before {
        content: "📡";
    }

    div[class*="st-key-inicio_tarjeta_procesamiento"] .stButton > button::before {
        content: "⚕️";
    }

    div[class*="st-key-inicio_tarjeta_visualizacion"] .stButton > button::before {
        content: "📊";
    }

    div[class*="st-key-inicio_tarjeta_"] .stButton > button:hover::before {
        opacity: 0.23;
        transform: scale(1.12);
    }

    /* Texto por encima del icono */

    div[class*="st-key-inicio_tarjeta_"] .stButton > button p {
        position: relative;
        z-index: 1;
    }


    /* ==================================
       6. BOTONES
    ================================== */

    .stButton > button,
    .stFormSubmitButton > button {
        background-color: var(--hce-green);
        color: white;
        border: none;
        border-radius: 9px;
        padding: 10px 18px;
        min-height: 42px;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background-color: #08745E;
        color: white;
        border-color: #08745E;
        transform: translateY(-1px);
    }

    /* ==================================
       7. CAMPOS DE ENTRADA
    ================================== */

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        border-radius: 9px;
        border: 1px solid var(--hce-border);
        background-color: white;
    }


    /* ==================================
       8. CONTENEDORES
    ================================== */

    .main div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: white;
        border: 1px solid var(--hce-border);
        border-radius: 14px;
        padding: 4px;
    }


    /* ==================================
       9. TABLAS
    ================================== */

    div[data-testid="stDataFrame"] {
        border: 1px solid var(--hce-border);
        border-radius: 12px;
        overflow: hidden;
    }


    /* ==================================
       10. PESTAÑAS
    ================================== */

    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
    }


    /* ==================================
       11. SEPARADORES
    ================================== */

    .main hr {
        border-color: var(--hce-border);
        margin-top: 1rem;
        margin-bottom: 1rem;
    }


    /* ==================================
       12. ALERTAS
    ================================== */

    div[data-testid="stAlert"] {
        border-radius: 10px;
    }


    /* ==================================
       13. ENCABEZADO DE STREAMLIT
    ================================== */

    /* Ocultar encabezado nativo */

    header[data-testid="stHeader"] {
        display: none;
    }

    /* Ocultar barra de herramientas */

    div[data-testid="stToolbar"] {
        display: none;
    }

    /* Ocultar botón Deploy */

    div[data-testid="stDeployButton"] {
        display: none;
    }

    /* Ocultar indicador de ejecución */

    div[data-testid="stStatusWidget"] {
        display: none;
    }

    /* Conservar el acceso al menú lateral cuando esté contraído */

    div[data-testid="stSidebarCollapsedControl"] {
        display: flex;
    }

    /* ==========================================
    14. ICONOS GRANDES COMO MARCA DE AGUA
    ========================================== */

    /* Configuración general */

    div[class*="st-key-inicio_tarjeta_"] .stButton button {
        position: relative;
        overflow: hidden;
        isolation: isolate;
        text-align: left;
    }

    /* Capa del icono */

    div[class*="st-key-inicio_tarjeta_"] .stButton button::before {
        position: absolute;
        right: 8px;
        bottom: 0px;

        font-size: 112px;
        line-height: 1;

        opacity: 0.10;
        filter: grayscale(15%);

        z-index: -1;
        pointer-events: none;

        transition: all 0.3s ease;
    }

    /* Icono de captura */

    div[class*="st-key-inicio_tarjeta_captura"] .stButton button::before {
        content: "📋";
    }

    /* Icono de comunicación IoT */

    div[class*="st-key-inicio_tarjeta_iot"] .stButton button::before {
        content: "📡";
    }

    /* Icono de procesamiento */

    div[class*="st-key-inicio_tarjeta_procesamiento"] .stButton button::before {
        content: "⚕️";
    }

    /* Icono de visualización */

    div[class*="st-key-inicio_tarjeta_visualizacion"] .stButton button::before {
        content: "📊";
    }

    /* Efecto hover del icono */

    div[class*="st-key-inicio_tarjeta_"] .stButton button:hover::before {
        opacity: 0.23;
        transform: scale(1.12);
    }

    /* Mantener el texto por encima del icono */

    div[class*="st-key-inicio_tarjeta_"] .stButton button p {
        position: relative;
        z-index: 1;
    }
    div[class*="st-key-indicador_"] {
    position: relative;
    overflow: hidden;
    min-height: 125px;
    border-radius: 14px;
    background-color: #FFFFFF;
    transition: all 0.25s ease;
    }

    /* Ilustración decorativa de fondo */

    div[class*="st-key-indicador_"]::after {
        content: "";
        position: absolute;
        right: 8px;
        bottom: 0;
        width: 105px;
        height: 105px;
        background-repeat: no-repeat;
        background-position: center;
        background-size: contain;
        opacity: 0.12;
        pointer-events: none;
        transition: all 0.3s ease;
    }

    /* Registros: documento */

    div[class*="st-key-indicador_registros"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' fill='none' stroke='%2317465B' stroke-width='5'%3E%3Crect x='22' y='12' width='56' height='76' rx='7'/%3E%3Cpath d='M35 32h30M35 45h30M35 58h20M35 71h25'/%3E%3C/svg%3E");
    }

    /* Pacientes: usuario */

    div[class*="st-key-indicador_pacientes"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' fill='none' stroke='%230B9878' stroke-width='5'%3E%3Ccircle cx='50' cy='30' r='17'/%3E%3Cpath d='M17 88c0-21 14-34 33-34s33 13 33 34z'/%3E%3C/svg%3E");
    }

    /* Revisión prioritaria: alerta */

    div[class*="st-key-indicador_prioritaria"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' fill='none' stroke='%23DC5555' stroke-width='5'%3E%3Cpath d='M50 10 94 86H6z'/%3E%3Cpath d='M50 35v25M50 72v3'/%3E%3C/svg%3E");
    }

    /* Revisión: seguimiento */

    div[class*="st-key-indicador_revision"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' fill='none' stroke='%23D69A28' stroke-width='5'%3E%3Ccircle cx='50' cy='50' r='37'/%3E%3Cpath d='M50 28v25l18 12'/%3E%3C/svg%3E");
    }

    /* Sin alerta: verificación */

    div[class*="st-key-indicador_normal"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' fill='none' stroke='%230B9878' stroke-width='6'%3E%3Ccircle cx='50' cy='50' r='38'/%3E%3Cpath d='m29 51 14 14 29-31'/%3E%3C/svg%3E");
    }

    /* Efecto hover */

    div[class*="st-key-indicador_"]:hover {
        border-color: var(--hce-green);
        box-shadow: 0 7px 18px rgba(16, 43, 64, 0.10);
        transform: translateY(-3px);
    }

    div[class*="st-key-indicador_"]:hover::after {
        opacity: 0.22;
        transform: scale(1.08);
    }

    /* Mantener el contenido por encima de la ilustración */

    div[class*="st-key-indicador_"] [data-testid="stMetric"] {
        position: relative;
        z-index: 1;
        background: transparent;
        border: none;
        box-shadow: none;
        padding: 12px 4px;
    }

    </style>
    """, unsafe_allow_html=True)
