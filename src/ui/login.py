"""
src/ui/login.py
Pantalla de acceso independiente conectada a SQLite con verificación PBKDF2-HMAC-SHA256.
"""

import textwrap
import time
import streamlit as st

from src.persistencia.usuarios import (
    asegurar_usuarios_iniciales,
    autenticar_usuario,
)

MAX_INTENTOS = 5
SEGUNDOS_BLOQUEO = 30


def render_login() -> None:
    """Renderiza la pantalla de inicio de sesión limpia antes de entrar a app.py."""
    asegurar_usuarios_iniciales()

    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] { display: none; }
        div[data-testid="stSidebarCollapsedControl"] { display: none; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if "login_intentos_fallidos" not in st.session_state:
        st.session_state["login_intentos_fallidos"] = 0
    if "login_bloqueado_hasta" not in st.session_state:
        st.session_state["login_bloqueado_hasta"] = 0.0

    st.markdown("<br>", unsafe_allow_html=True)
    _, centro, _ = st.columns([1.1, 1.8, 1.1])

    with centro:
        st.html(
            textwrap.dedent("""
                <div style="
                    background: linear-gradient(115deg, #102B40 0%, #17465B 60%, #0B9878 100%);
                    padding: 26px 24px;
                    border-radius: 16px;
                    color: white;
                    text-align: center;
                    margin-bottom: 18px;
                    box-shadow: 0 10px 25px rgba(16, 43, 64, 0.18);
                ">
                    <div style="font-size: 34px; margin-bottom: 6px;">🏥</div>
                    <h2 style="color: white; margin: 0; font-size: 22px;">
                        PLATAFORMA HCE INTEROPERABLE
                    </h2>
                    <p style="color: #D2E8F0; margin: 6px 0 0 0; font-size: 13px;">
                        Sistema de Monitoreo Clínico y Telemetría IoT · MVP
                    </p>
                </div>
            """)
        )

        with st.container(border=True):
            st.subheader("🔐 Inicio de sesión")
            st.caption(
                "Autenticación respaldada en SQLite con cifrado PBKDF2-HMAC-SHA256."
            )

            ahora = time.time()
            restante = int(st.session_state["login_bloqueado_hasta"] - ahora)

            if restante > 0:
                st.error(
                    f"Demasiados intentos fallidos. Intenta nuevamente en {restante} segundos."
                )
                return

            with st.form("form_login_hce"):
                correo = st.text_input(
                    "Correo electrónico",
                    placeholder="medico@hce.edu.co",
                )
                clave = st.text_input(
                    "Contraseña",
                    type="password",
                    placeholder="••••••",
                )
                ingresar = st.form_submit_button(
                    "Ingresar a la plataforma",
                    type="primary",
                    use_container_width=True,
                )

            if ingresar:
                usuario = autenticar_usuario(correo, clave)

                if usuario:
                    st.session_state["login_intentos_fallidos"] = 0
                    st.session_state["login_bloqueado_hasta"] = 0.0
                    st.session_state["autenticado"] = True
                    st.session_state["usuario_actual"] = usuario
                    st.rerun()
                else:
                    st.session_state["login_intentos_fallidos"] += 1
                    intentos = st.session_state["login_intentos_fallidos"]

                    if intentos >= MAX_INTENTOS:
                        st.session_state["login_bloqueado_hasta"] = (
                            time.time() + SEGUNDOS_BLOQUEO
                        )
                        st.session_state["login_intentos_fallidos"] = 0
                        st.error(
                            f"Acceso bloqueado temporalmente por {SEGUNDOS_BLOQUEO} segundos "
                            "tras múltiples intentos fallidos."
                        )
                    else:
                        st.error(
                            f"Credenciales inválidas (intento {intentos} de {MAX_INTENTOS})."
                        )

            st.info(
                "**Usuarios iniciales de prueba (clave `123456`):**\n\n"
                "• **Medicina:** `medico@hce.edu.co`\n"
                "• **Enfermería:** `enfermeria@hce.edu.co`\n"
                "• **Administración:** `admin@hce.edu.co`"
            )

        st.caption(
            "Prototipo académico · Contraseñas protegidas con sal aleatoria y hash SHA-256."
        )