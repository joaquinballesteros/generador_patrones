import streamlit as st
import traceback
import json
import io
import zipfile

from patrones.factory import build_prompt_for_pattern, get_pattern_help
from proveedores.factory import make_provider

DEBUG = True

def _ensure_key(k, v):
    if k not in st.session_state:
        st.session_state[k] = v

_ensure_key("debug_logs", [])

def debug(msg, data=None):
    if not DEBUG:
        return
    line = f"[DEBUG] {msg}"
    if data is not None:
        try:
            preview = data
            if isinstance(preview, str) and len(preview) > 500:
                preview = preview[:500] + "...(truncated)"
            line += f": {preview}"
        except Exception:
            line += " (no se pudo formatear data)"
    st.session_state.debug_logs.append(line)

def sync_contexto_desde_patron():
    """Rellena contexto_extra con la guía del patrón actual."""
    try:
        pattern_help = get_pattern_help(
            st.session_state.get("pattern_name", "Strategy")
        )
    except Exception as e:
        pattern_help = "Describe el dominio, actores y qué quieres que el patrón resuelva."
        debug("Fallo get_pattern_help en sync_contexto_desde_patron", str(e))

    st.session_state.contexto_extra = pattern_help
    debug("contexto_extra sincronizado", st.session_state.contexto_extra)


########################################################
# CONFIG STREAMLIT
########################################################
st.set_page_config(
    page_title="Generador de Patrones de Diseño",
    layout="centered"
)

st.info(
    "🧩 Generador de patrones de diseño clásicos (GoF) en el lenguaje que elijas.",
    icon="💡"
)
st.success("Selecciona patrón, lenguaje y modo de salida. Después pulsa 'Generar'.")
st.divider()

########################################################
# ESTADO GLOBAL
########################################################
_ensure_key("locked", False)
_ensure_key("messages", [])
_ensure_key("response_done", False)

_ensure_key("pattern_name", "Strategy")
_ensure_key("target_lang", "Python")
_ensure_key("contexto_extra", "")

_ensure_key("display_formato", "markdown")
_ensure_key("proveedor_nombre", "OpenAI")
_ensure_key("proveedor_modelo", "gpt-5-nano")
_ensure_key("output_mode", "Explicación didáctica")

# Estos dos guardan el patrón y lenguaje que usamos la ÚLTIMA VEZ
_ensure_key("last_context_pattern", None)
_ensure_key("last_context_lang", None)

# 🔥 Init inicial del contexto
# - Si es el primer render (last_context_pattern aún None)
#   -> generamos contexto_extra inicial a partir del patrón por defecto.
if st.session_state.last_context_pattern is None:
    # primera vez de verdad
    sync_contexto_desde_patron()
    st.session_state.last_context_pattern = st.session_state.pattern_name
    st.session_state.last_context_lang = st.session_state.target_lang

########################################################
# SIDEBAR: proveedor
########################################################
with st.sidebar:
    st.header("Motor LLM")
    disable_controls = st.session_state.locked

    proveedores_disponibles = ["OpenAI", "Anthropic", "DeepSeek", "Gemini"]
    modelos_por_proveedor = {
        "OpenAI":    ["gpt-5-nano", "gpt-5-mini", "o4-mini"],
        "Anthropic": ["claude-haiku-4-5-20251001", "claude-sonnet-4-5-20250929"],
        "DeepSeek":  ["deepseek-reasoner", "deepseek-chat"],
        "Gemini":    ["gemini-2.5-flash-lite", "gemini-2.5-flash"],
    }

    st.selectbox(
        "Proveedor",
        proveedores_disponibles,
        disabled=disable_controls,
        key="proveedor_nombre",
    )

    st.selectbox(
        "Modelo",
        modelos_por_proveedor.get(st.session_state.proveedor_nombre, ["(sin modelos)"]),
        disabled=disable_controls,
        key="proveedor_modelo",
    )

    st.divider()

    if st.button("🔄 Reiniciar", type="primary"):
        keep = [
            "pattern_name", "target_lang", "contexto_extra",
            "display_formato", "proveedor_nombre", "proveedor_modelo",
            "output_mode"
        ]
        snapshot = {k: st.session_state.get(k) for k in keep}
        st.session_state.clear()
        for k,v in snapshot.items():
            st.session_state[k] = v
        st.session_state.locked = False
        st.session_state.messages = []
        st.session_state.response_done = False
        st.session_state.debug_logs = []
        st.session_state.last_context_pattern = st.session_state.pattern_name
        st.session_state.last_context_lang = st.session_state.target_lang

########################################################
# CONTROLES REACTIVOS (fuera del form)
########################################################

st.header("Generador de patrón")

patrones_disponibles = [
    "Singleton",
    "Factory Method",
    "Adapter",
    "Decorator",
    "Proxy",
    "Strategy",
    "Observer",
    "Template Method",
    "State"
]

# 1. Selector de patrón (reactivo)
st.selectbox(
    "Patrón de diseño",
    patrones_disponibles,
    disabled=st.session_state.locked,
    key="pattern_name",
)

# 2. Selector de lenguaje (reactivo)
st.selectbox(
    "Lenguaje objetivo",
    ["Python", "Java", "C++"],
    disabled=st.session_state.locked,
    key="target_lang",
)

# --- SINCRONIZACIÓN AUTOMÁTICA DEL CONTEXTO DESPUÉS DEL CAMBIO ---
if (
    st.session_state.pattern_name != st.session_state.last_context_pattern
    or st.session_state.target_lang != st.session_state.last_context_lang
):
    sync_contexto_desde_patron()
    st.session_state.last_context_pattern = st.session_state.pattern_name
    st.session_state.last_context_lang = st.session_state.target_lang

# 3. Textarea editable con el contexto que irá al prompt
st.text_area(
    "Contexto específico para este patrón (lo inyectaremos en el prompt)",
    height=180,
    disabled=st.session_state.locked,
    key="contexto_extra"
)

# 4. Selector de salida
st.selectbox(
    "Salida deseada",
    ["Explicación didáctica", "Proyecto descargable (.zip)"],
    disabled=st.session_state.locked,
    key="output_mode"
)

st.divider()

########################################################
# BOTÓN DE GENERACIÓN (form minimísimo)
########################################################
with st.form("generar_form"):
    enviar = st.form_submit_button(
        "Generar con el LLM",
        type="primary",
        use_container_width=True,
        disabled=st.session_state.locked
    )

########################################################
# CONSTRUCCIÓN DEL PROMPT
########################################################
final_prompt = None
enviado = False
zip_mode = (st.session_state.output_mode == "Proyecto descargable (.zip)")

if enviar:
    enviado = True
    try:
        final_prompt = build_prompt_for_pattern(
            st.session_state.pattern_name,
            st.session_state.target_lang,
            st.session_state.contexto_extra,
            zip_mode=zip_mode
        )
        debug("Prompt construido OK", final_prompt)
    except Exception as e:
        st.error("❌ Error construyendo el prompt.")
        st.code(traceback.format_exc(), language="python")
        debug("Fallo build_prompt_for_pattern", str(e))

########################################################
# INVOCACIÓN AL LLM
########################################################
if enviar and not st.session_state.locked:
    if not final_prompt or not final_prompt.strip():
        st.warning("No se ha podido construir el prompt.", icon="⚠️")
        debug("Prompt vacío o None")
    else:
        st.session_state.locked = True
        debug("Locked UI", st.session_state.locked)

        try:
            provider = make_provider(
                st.session_state.proveedor_nombre,
                st.session_state.proveedor_modelo,
                temperature=0.2
            )
            debug("Proveedor creado", {
                "proveedor": st.session_state.proveedor_nombre,
                "modelo": st.session_state.proveedor_modelo
            })
        except Exception as e:
            st.error("❌ Error creando el proveedor (API keys, modelo, etc).")
            st.code(traceback.format_exc(), language="python")
            debug("Fallo make_provider", str(e))
            st.session_state.locked = False

        st.session_state.messages = [{"role": "user", "content": final_prompt}]

        try:
            with st.chat_message("user"):
                st.markdown(final_prompt)

            with st.chat_message("assistant"):
                with st.spinner("Generando respuesta..."):
                    debug("Invocando LLM ahora")
                    resp = provider.invoke(final_prompt)
                    debug("LLM respondió", resp)

                    if zip_mode:
                        try:
                            data = json.loads(resp)

                            debug("JSON parse OK", list(data.keys()))

                            zip_buffer = io.BytesIO()
                            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as z:
                                for f in data["files"]:
                                    file_path = f["path"]
                                    file_content = f["content"]
                                    if not isinstance(file_content, str):
                                        file_content = str(file_content)
                                    z.writestr(file_path, file_content)

                                readme_content = data.get("readme", "")
                                z.writestr("README.txt", readme_content)

                            zip_buffer.seek(0)

                            st.success("Proyecto generado ✅")
                            st.download_button(
                                label="⬇ Descargar ZIP",
                                data=zip_buffer.getvalue(),
                                file_name=f"{st.session_state.pattern_name}_{st.session_state.target_lang}.zip",
                                mime="application/zip"
                            )

                        except Exception as zip_err:
                            st.error("El modelo no devolvió JSON válido para generar el zip.")
                            st.code(resp[:1200], language="json")
                            st.code(str(zip_err), language="text")
                            debug("Fallo al crear ZIP", traceback.format_exc())
                    else:
                        if st.session_state.display_formato == "texto plano":
                            st.text(resp)
                        elif st.session_state.display_formato == "html":
                            st.components.v1.html(resp, height=600, scrolling=True)
                        else:
                            st.markdown(resp)

            st.session_state.messages.append({"role": "assistant", "content": resp})
            st.session_state.response_done = True
            debug("Marcamos response_done True")

            st.toast(
                "Generación completada. Proyecto listo para descargar."
                if zip_mode else "Generación completada.",
                icon="✅"
            )

            st.stop()

        except Exception as e:
            st.error("❌ Error al procesar tu petición.")
            st.code(traceback.format_exc(), language="python")
            debug("Excepción durante la invocación/respuesta", traceback.format_exc())
            st.session_state.locked = False

########################################################
# MOSTRAR RESPUESTA PREVIA (didáctico)
########################################################
if st.session_state.response_done and not zip_mode:
    with st.chat_message("user"):
        st.markdown(st.session_state.messages[0]["content"])

    st.divider()

    st.selectbox(
        label="Formato de visualización:",
        options=["markdown", "texto plano", "html"],
        key="display_formato",
    )

    with st.chat_message("assistant"):
        content = st.session_state.messages[1]["content"]
        fmt = st.session_state.display_formato
        if fmt == "texto plano":
            st.text(content)
        elif fmt == "html":
            st.components.v1.html(content, height=600, scrolling=True)
        else:
            st.markdown(content)

########################################################
# PANEL DEBUG
########################################################
if DEBUG:
    st.divider()
    st.subheader("🔍 Debug log interno")
    if len(st.session_state.debug_logs) == 0:
        st.text("(sin eventos de depuración todavía)")
    else:
        for line in st.session_state.debug_logs:
            st.code(line, language="text")
