import streamlit as st
import traceback
import json
import io
import zipfile

from patrones.factory import build_prompt_for_pattern, get_pattern_help
from proveedores.factory import make_provider

import re
from typing import Any

DEBUG = True




def _response_to_text(resp: Any) -> str:
    """
    Intenta extraer texto plano del objeto devuelto por el proveedor.
    Compatible con respuestas típicas de LangChain/Anthropic/OpenAI.
    """
    # Ya es string
    if isinstance(resp, str):
        return resp

    # LangChain BaseMessage: resp.content puede ser str o lista de bloques
    if hasattr(resp, "content"):
        c = getattr(resp, "content")
        if isinstance(c, str):
            return c
        # Anthropic/LangChain a veces devuelven lista de bloques con 'text'
        if isinstance(c, (list, tuple)):
            parts = []
            for p in c:
                # p puede ser dict {'type':'text','text':'...'} o un objeto con attr .text
                t = None
                if isinstance(p, dict):
                    t = p.get("text") or p.get("content")
                else:
                    t = getattr(p, "text", None) or getattr(p, "content", None)
                if t:
                    parts.append(t)
            if parts:
                return "".join(parts)

    # OpenAI SDK (nuevo): resp.choices[0].message.content
    if hasattr(resp, "choices"):
        try:
            return resp.choices[0].message.content
        except Exception:
            pass

    # Último recurso: representación en string (no ideal)
    return str(resp)


_JSON_FENCE_RE = re.compile(
    r"```(?:json)?\s*(.*?)```",
    re.DOTALL | re.IGNORECASE
)

def _sanitize_json_text(txt: str) -> str:
    """
    Quita BOM, fences y espacios externos. Si detecta bloque ```json, extrae ese bloque.
    """
    if not isinstance(txt, str):
        txt = str(txt)
    # BOM al inicio
    txt = txt.lstrip("\ufeff").strip()

    # Si hay bloque entre fences, usa ese contenido
    m = _JSON_FENCE_RE.search(txt)
    if m:
        return m.group(1).strip()

    # Si empieza con prefix tipo "Aquí tienes el JSON:" intenta cortar hasta la 1ª llave/corchete
    first_brace = txt.find("{")
    first_brack = txt.find("[")
    first = min([i for i in [first_brace, first_brack] if i >= 0], default=-1)
    if first > 0:
        # Sólo si antes hay texto “no JSON”
        prefix = txt[:first]
        # Heurística simple: si el prefacio contiene muchas letras y no '{'/'[', recorta
        if any(ch.isalpha() for ch in prefix) and ("{" not in prefix and "[" not in prefix):
            return txt[first:].strip()

    return txt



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
_ensure_key("proveedor_nombre", "Anthropic")
_ensure_key("proveedor_modelo", "claude-haiku-4-5-20251001")
_ensure_key("output_mode", "Proyecto descargable (.zip)")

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

            # ...
            with st.chat_message("assistant"):
                with st.spinner("Generando respuesta..."):
                    debug("Invocando LLM ahora")
                    resp_raw = provider.invoke(final_prompt)
                    debug("LLM respondió (tipo)", str(type(resp_raw)))

                    # 1) Texto limpio del proveedor
                    resp_text = _response_to_text(resp_raw)
                    debug("Longitud respuesta texto", len(resp_text))

                    if zip_mode:
                        try:
                            # (opcional) guarda el bruto para inspección
                            with open("respuesta_llm.txt", "w", encoding="utf-8") as f:
                                f.write(resp_text)

                            # 2) Saneamos: fuera BOM/fences/prefacios
                            json_text = _sanitize_json_text(resp_text)

                            # 3) Intento de parseo
                            try:
                                data = json.loads(json_text)
                            except json.JSONDecodeError as e:
                                # Plan B: si tenía múltiples bloques de fences, intenta el primero válido
                                matches = _JSON_FENCE_RE.findall(resp_text)
                                parsed = None
                                for candidate in matches:
                                    try:
                                        parsed = json.loads(candidate.strip())
                                        json_text = candidate.strip()
                                        break
                                    except Exception:
                                        continue
                                if parsed is None:
                                    # Traza útil en debug:
                                    debug("JSON decode error", f"{e}\nPrimeros 300 chars: {json_text[:300]}")
                                    raise
                                data = parsed

                            debug("JSON parse OK", list(data.keys()))

                            # 4) Construcción del ZIP
                            zip_buffer = io.BytesIO()
                            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as z:
                                for fobj in data["files"]:
                                    file_path = fobj["path"]
                                    file_content = fobj["content"]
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
                                file_name=f"{st.session_state.proveedor_nombre}_{st.session_state.proveedor_modelo}_{st.session_state.pattern_name}_{st.session_state.target_lang}.zip",
                                mime="application/zip"
                            )

                        except Exception as zip_err:
                            st.error("El modelo no devolvió JSON válido para generar el zip.")
                            # Muestra el texto saneado (o el bruto) para inspección
                            st.code(_sanitize_json_text(resp_text)[:4000], language="json")
                            st.code(str(zip_err), language="text")
                            debug("Fallo al crear ZIP", traceback.format_exc())
                    else:
                        # Render didáctico
                        if st.session_state.display_formato == "texto plano":
                            st.text(resp_text)
                        elif st.session_state.display_formato == "html":
                            st.components.v1.html(resp_text, height=600, scrolling=True)
                        else:
                            st.markdown(resp_text)

                with st.spinner("Generando respuesta..."):
                    debug("Invocando LLM ahora")
                    resp = provider.invoke(final_prompt)
                    debug("LLM respondió", resp)

                    if zip_mode:
                        try:
                            with open("respuesta_llm.txt", "w", encoding="utf-8") as f:
                                f.write(resp)

                            with open("./respuesta_llm.txt", "r", encoding="utf-8") as f:
                                resp = f.read()
                                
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
                            st.code(resp, language="json")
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
