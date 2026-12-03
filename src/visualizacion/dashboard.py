
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# CONFIGURACIÓN VISUAL DEL DASHBOARD
# ==========================================

def aplicar_estilos():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #F3F7FC 0%, #EAF3F8 100%);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102A43 0%, #164E63 100%);
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    .encabezado {
        background: linear-gradient(110deg, #102A43, #087E8B);
        padding: 28px;
        border-radius: 18px;
        color: white;
        margin-bottom: 22px;
    }

    .encabezado h1 {
        color: white;
        margin-bottom: 5px;
    }

    .encabezado p {
        color: #D9F3F2;
        margin: 0;
    }

    .tarjeta {
        background: white;
        padding: 20px;
        border-radius: 15px;
        border-left: 6px solid #00A6A6;
        box-shadow: 0 4px 14px rgba(16,42,67,0.08);
        margin-bottom: 12px;
    }

    .tarjeta h3 {
        color: #486581;
        font-size: 14px;
        margin: 0;
    }

    .tarjeta h2 {
        color: #102A43;
        font-size: 30px;
        margin: 8px 0;
    }

    .tarjeta p {
        color: #627D98;
        font-size: 12px;
        margin: 0;
    }

    .tarjeta-verde { border-left-color: #20B486; }
    .tarjeta-roja { border-left-color: #E85D75; }
    .tarjeta-amarilla { border-left-color: #F4B942; }
    .tarjeta-azul { border-left-color: #3185FC; }

    .subtitulo {
        color: #102A43;
        font-weight: bold;
        font-size: 21px;
        margin-top: 15px;
    }

    .pie {
        background: #102A43;
        color: white;
        text-align: center;
        padding: 13px;
        border-radius: 10px;
        margin-top: 30px;
    }

    div.stButton > button {
        background: linear-gradient(90deg, #087E8B, #00A6A6);
        color: white;
        border: none;
        border-radius: 9px;
        font-weight: bold;
    }

    div.stButton > button:hover {
        background: #102A43;
        color: white;
        border: none;
    }
    </style>
    """, unsafe_allow_html=True)


# ==========================================
# DATOS SIMULADOS DE PACIENTES
# ==========================================

def cargar_pacientes():

    datos = [
        {
            "ID": "P001",
            "Nombre": "María Rodríguez",
            "Edad": 65,
            "Comunidad": "Comunidad Norte",
            "Diagnóstico": "Hipertensión",
            "Presión arterial": "150/95",
            "Pulso": 88,
            "Oxígeno": 96,
            "Temperatura": 36.7,
            "Glucosa": 110,
            "Estado": "Pendiente de revisión"
        },
        {
            "ID": "P002",
            "Nombre": "Carlos Martínez",
            "Edad": 58,
            "Comunidad": "Comunidad Sur",
            "Diagnóstico": "Diabetes",
            "Presión arterial": "125/80",
            "Pulso": 76,
            "Oxígeno": 98,
            "Temperatura": 36.5,
            "Glucosa": 135,
            "Estado": "Estable"
        },
        {
            "ID": "P003",
            "Nombre": "Ana Gómez",
            "Edad": 72,
            "Comunidad": "Comunidad Centro",
            "Diagnóstico": "Hipertensión",
            "Presión arterial": "160/100",
            "Pulso": 95,
            "Oxígeno": 94,
            "Temperatura": 37.1,
            "Glucosa": 120,
            "Estado": "Pendiente de revisión"
        },
        {
            "ID": "P004",
            "Nombre": "Luis Pérez",
            "Edad": 61,
            "Comunidad": "Comunidad Norte",
            "Diagnóstico": "Diabetes",
            "Presión arterial": "120/78",
            "Pulso": 72,
            "Oxígeno": 97,
            "Temperatura": 36.6,
            "Glucosa": 105,
            "Estado": "Estable"
        },
        {
            "ID": "P005",
            "Nombre": "Rosa Sánchez",
            "Edad": 68,
            "Comunidad": "Comunidad Sur",
            "Diagnóstico": "Hipertensión",
            "Presión arterial": "145/90",
            "Pulso": 90,
            "Oxígeno": 95,
            "Temperatura": 36.8,
            "Glucosa": 118,
            "Estado": "Pendiente de revisión"
        }
    ]

    return pd.DataFrame(datos)


# ==========================================
# ENCABEZADO REUTILIZABLE
# ==========================================

def encabezado(titulo, descripcion):

    st.markdown(f"""
    <div class="encabezado">
        <h1>{titulo}</h1>
        <p>{descripcion}</p>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# TARJETAS DE RESUMEN
# ==========================================

def tarjeta(titulo, numero, descripcion, estilo=""):

    st.markdown(f"""
    <div class="tarjeta {estilo}">
        <h3>{titulo}</h3>
        <h2>{numero}</h2>
        <p>{descripcion}</p>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# PANTALLA DE ACCESO
# ==========================================

def pantalla_login():

    st.markdown("<br><br>", unsafe_allow_html=True)

    izquierda, centro, derecha = st.columns([1, 2, 1])

    with centro:

        st.markdown("""
        <div class="encabezado" style="text-align:center;">
            <h1>🏥 PLATAFORMA HCE</h1>
            <p>Historia Clínica Electrónica Interoperable</p>
            <p>Dashboard Médico</p>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):

            st.subheader("🔐 Acceso seguro")
            st.write("Ingrese sus datos para acceder al panel médico.")

            with st.form("formulario_acceso"):

                usuario = st.text_input(
                    "Correo electrónico",
                    placeholder="medicorural@salud.com"
                )

                clave = st.text_input(
                    "Contraseña",
                    type="password",
                    placeholder="Ingrese su contraseña"
                )

                ingresar = st.form_submit_button(
                    "Ingresar al sistema",
                    use_container_width=True
                )

                if ingresar:

                    if usuario == "medicorural@salud.com" and clave == "123456":

                        st.session_state["autenticado"] = True
                        st.session_state["usuario_actual"] = usuario
                        st.rerun()

                    else:
                        st.error("El correo o la contraseña son incorrectos.")

            st.info("Acceso de demostración: medico@demo.com | 123456")

        st.caption(
            "Proyecto académico UNAD · Todos los datos son ficticios."
        )


# ==========================================
# INICIO DEL DASHBOARD
# ==========================================

def pagina_inicio(df):

    encabezado(
        "🏥 Dashboard Médico",
        "Panel de seguimiento y visualización de pacientes de comunidades rurales."
    )

    st.markdown(
        '<p class="subtitulo">📊 Resumen general de la comunidad</p>',
        unsafe_allow_html=True
    )

    # Cifras de referencia del escenario presentado en Figma
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        tarjeta("Pacientes registrados", "50", "Escenario de demostración", "tarjeta-azul")

    with c2:
        tarjeta("Sin alertas", "42", "Resumen de referencia", "tarjeta-verde")

    with c3:
        tarjeta("Alertas altas", "3", "Requieren revisión prioritaria", "tarjeta-roja")

    with c4:
        tarjeta("Pendientes", "5", "Pendientes de revisión", "tarjeta-amarilla")

    st.info(
        "Las cifras anteriores corresponden al escenario de referencia "
        "del prototipo de Figma. La tabla siguiente contiene cinco pacientes ficticios."
    )

    st.markdown(
        '<p class="subtitulo">📈 Estado de los registros de ejemplo</p>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1, 1])

    with col1:

        resumen = df["Estado"].value_counts().reset_index()
        resumen.columns = ["Estado", "Cantidad"]

        grafico = px.pie(
            resumen,
            names="Estado",
            values="Cantidad",
            hole=0.55,
            color="Estado",
            color_discrete_map={
                "Estable": "#20B486",
                "Pendiente de revisión": "#F4B942"
            },
            title="Distribución de los cinco registros"
        )

        grafico.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#102A43",
            legend_title_text="Estado"
        )

        st.plotly_chart(grafico, use_container_width=True)

    with col2:

        st.markdown("### 📡 Información del sistema")

        st.success("Módulo de visualización disponible")
        st.info("Datos de pacientes: simulados")
        st.info("Comunicación IoT: pendiente de integración")
        st.info("Interoperabilidad HL7 FHIR: prevista en la arquitectura")

    st.markdown(
        '<p class="subtitulo">👥 Pacientes de ejemplo</p>',
        unsafe_allow_html=True
    )

    st.dataframe(
        df[["ID", "Nombre", "Comunidad", "Diagnóstico", "Estado"]],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# LISTADO DE PACIENTES
# ==========================================

def pagina_pacientes(df):

    encabezado(
        "👥 Pacientes registrados",
        "Consulta de información de los pacientes del escenario de demostración."
    )

    busqueda = st.text_input(
        "🔎 Buscar por nombre o identificación",
        placeholder="Escriba un nombre o código..."
    )

    resultado = df.copy()

    if busqueda:

        resultado = resultado[
            resultado["Nombre"].str.contains(
                busqueda, case=False, na=False
            )
            |
            resultado["ID"].str.contains(
                busqueda, case=False, na=False
            )
        ]

    st.markdown(
        f"**Registros encontrados: {len(resultado)}**"
    )

    st.dataframe(
        resultado,
        use_container_width=True,
        hide_index=True
    )

    st.caption("Información ficticia utilizada únicamente para el proyecto académico.")


# ==========================================
# DETALLE DEL PACIENTE
# ==========================================

def pagina_detalle(df):

    encabezado(
        "🩺 Detalle del paciente",
        "Consulta de información y mediciones de ejemplo."
    )

    paciente_id = st.selectbox(
        "Seleccione un paciente",
        df["ID"].tolist(),
        format_func=lambda x: df.loc[
            df["ID"] == x, "Nombre"
        ].iloc[0]
    )

    paciente = df[df["ID"] == paciente_id].iloc[0]

    st.subheader("👤 " + paciente["Nombre"])

    st.caption(
        f'Identificación: {paciente["ID"]} | '
        f'Comunidad: {paciente["Comunidad"]} | '
        f'Edad: {paciente["Edad"]} años'
    )

    st.markdown("### 📊 Mediciones registradas en el ejemplo")

    c1, c2, c3 = st.columns(3)

    with c1:
        tarjeta("Presión arterial", paciente["Presión arterial"], "mmHg", "tarjeta-roja")

    with c2:
        tarjeta("Pulso", paciente["Pulso"], "Latidos por minuto", "tarjeta-azul")

    with c3:
        tarjeta("Oxígeno", str(paciente["Oxígeno"]) + "%", "Valor de ejemplo", "tarjeta-verde")

    c4, c5 = st.columns(2)

    with c4:
        tarjeta("Temperatura", str(paciente["Temperatura"]) + " °C", "Registro ilustrativo", "tarjeta-amarilla")

    with c5:
        tarjeta("Glucosa", paciente["Glucosa"], "mg/dL · Registro ilustrativo", "tarjeta-azul")

    st.markdown("### 📋 Información general")

    st.write("**Diagnóstico registrado:**", paciente["Diagnóstico"])
    st.write("**Estado del registro:**", paciente["Estado"])

    st.warning(
        "Datos simulados con fines académicos. No representan una "
        "valoración médica ni deben utilizarse para tomar decisiones clínicas."
    )


# ==========================================
# CENTRO DE ALERTAS
# ==========================================

def pagina_alertas(df):

    encabezado(
        "🚨 Centro de alertas",
        "Visualización de registros que requieren revisión en el escenario simulado."
    )

    alertas = df[df["Estado"] != "Estable"]

    c1, c2 = st.columns(2)

    with c1:
        tarjeta("Registros pendientes", len(alertas), "Pacientes de la muestra", "tarjeta-amarilla")

    with c2:
        tarjeta("Registros estables", len(df) - len(alertas), "Pacientes de la muestra", "tarjeta-verde")

    st.markdown("### ⚠️ Registros pendientes de revisión")

    if alertas.empty:

        st.success("No hay registros pendientes en esta muestra.")

    else:

        for _, paciente in alertas.iterrows():

            with st.container(border=True):

                st.warning("🟡 Pendiente de revisión")

                st.write("**Paciente:**", paciente["Nombre"])
                st.write("**Identificación:**", paciente["ID"])
                st.write("**Comunidad:**", paciente["Comunidad"])
                st.write("**Estado:**", paciente["Estado"])

    st.caption(
        "Las alertas son ilustrativas y no constituyen diagnósticos "
        "ni recomendaciones médicas."
    )


# ==========================================
# HISTORIAL CLÍNICO ILUSTRATIVO
# ==========================================

def pagina_historial(df):

    encabezado(
        "📋 Historial clínico",
        "Consulta de los últimos registros de ejemplo disponibles."
    )

    paciente_id = st.selectbox(
        "Seleccione un paciente",
        df["ID"].tolist(),
        key="historial_paciente"
    )

    paciente = df[df["ID"] == paciente_id].iloc[0]

    st.subheader("👤 " + paciente["Nombre"])

    historial = pd.DataFrame({
        "Medición": [
            "Presión arterial",
            "Pulso",
            "Oxígeno",
            "Temperatura",
            "Glucosa"
        ],
        "Registro de ejemplo": [
            paciente["Presión arterial"],
            paciente["Pulso"],
            paciente["Oxígeno"],
            paciente["Temperatura"],
            paciente["Glucosa"]
        ]
    })

    st.dataframe(
        historial,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Esta pantalla presenta información ilustrativa. "
        "Todavía no existe conexión con una base de datos histórica real."
    )


# ==========================================
# SEGURIDAD Y ACCESO
# ==========================================

def pagina_seguridad():

    encabezado(
        "🔒 Seguridad y acceso",
        "Información sobre los controles contemplados para la plataforma."
    )

    st.markdown("### 👤 Sesión actual")

    st.success(
        "Usuario conectado: "
        + st.session_state.get("usuario_actual", "No identificado")
    )

    st.markdown("### 🛡️ Controles previstos en el diseño")

    c1, c2 = st.columns(2)

    with c1:
        tarjeta("Autenticación", "OAuth 2.0", "Mecanismo previsto en el diseño", "tarjeta-azul")
        tarjeta("Verificación", "MFA", "Autenticación multifactor prevista", "tarjeta-verde")

    with c2:
        tarjeta("Protección", "AES-256", "Cifrado contemplado en el diseño", "tarjeta-roja")
        tarjeta("Auditoría", "Registro", "Seguimiento de actividades previsto", "tarjeta-amarilla")

    st.markdown("### 👥 Perfiles contemplados")

    perfiles = pd.DataFrame({
        "Perfil": [
            "Administración",
            "Medicina",
            "Enfermería",
            "Técnico"
        ],
        "Acceso previsto": [
            "Administración de usuarios",
            "Consulta y seguimiento médico",
            "Consulta de información autorizada",
            "Soporte de dispositivos"
        ]
    })

    st.dataframe(
        perfiles,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Estos controles y perfiles representan lo previsto en el prototipo. "
        "No están implementados como mecanismos de seguridad reales en esta versión."
    )


# ==========================================
# FUNCIÓN PRINCIPAL DEL DASHBOARD
# ==========================================

def render_dashboard():

    aplicar_estilos()

    if "autenticado" not in st.session_state:
        st.session_state["autenticado"] = False

    if not st.session_state["autenticado"]:
        pantalla_login()
        return

    df = cargar_pacientes()

    st.sidebar.markdown("# 🩺 Plataforma HCE")
    st.sidebar.caption("Panel de visualización médica")
    st.sidebar.divider()

    st.sidebar.write(
        "👤 Usuario:",
        st.session_state.get("usuario_actual", "")
    )

    opcion = st.sidebar.radio(
        "MENÚ PRINCIPAL",
        [
            "Inicio",
            "Pacientes",
            "Detalle del paciente",
            "Centro de alertas",
            "Historial clínico",
            "Seguridad"
        ]
    )

    st.sidebar.divider()

    if opcion == "Inicio":
        pagina_inicio(df)

    elif opcion == "Pacientes":
        pagina_pacientes(df)

    elif opcion == "Detalle del paciente":
        pagina_detalle(df)

    elif opcion == "Centro de alertas":
        pagina_alertas(df)

    elif opcion == "Historial clínico":
        pagina_historial(df)

    elif opcion == "Seguridad":
        pagina_seguridad()

    st.markdown("""
    <div class="pie">
        🏥 Plataforma HCE · Proyecto académico UNAD · MVP
        <br>
        <small>Prototipo de visualización con información simulada</small>
    </div>
    """, unsafe_allow_html=True)

    if st.sidebar.button("🚪 Cerrar sesión", use_container_width=True):

        st.session_state["autenticado"] = False
        st.session_state.pop("usuario_actual", None)
        st.rerun()