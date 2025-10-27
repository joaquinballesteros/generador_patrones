# streamlit run app.py

import streamlit as st
import traceback
import json
import os
import uuid
import zipfile

from patrones.factory import build_prompt_for_pattern
from proveedores.factory import make_provider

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

def _ensure_key(k, v):
    if k not in st.session_state:
        st.session_state[k] = v

# Estado global UI
_ensure_key("locked", False)
_ensure_key("messages", [])
_ensure_key("response_done", False)
_ensure_key("pattern_name", "Strategy")
_ensure_key("target_lang", "Python")
_ensure_key("contexto_extra", "")
_ensure_key("display_formato", "markdown")
_ensure_key("proveedor_nombre", "OpenAI")
_ensure_key("proveedor_modelo", "gpt-5-nano")
_ensure_key("output_mode", "Explicación didáctica")  # or "Proyecto descargable (.zip)"
_ensure_key("zip_download_path", "")

# Sidebar (proveedor / modelo)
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

    st.session_state.proveedor_nombre = st.selectbox(
        "Proveedor",
        proveedores_disponibles,
        index=proveedores_disponibles.index(st.session_state.proveedor_nombre)
        if st.session_state.proveedor_nombre in proveedores_disponibles
        else 0,
        disabled=disable_controls
    )

    st.session_state.proveedor_modelo = st.selectbox(
        "Modelo",
        modelos_por_proveedor[st.session_state.proveedor_nombre],
        index=modelos_por_proveedor[st.session_state.proveedor_nombre].index(
            st.session_state.proveedor_modelo
        ) if st.session_state.proveedor_modelo in modelos_por_proveedor[st.session_state.proveedor_nombre] else 0,
        disabled=disable_controls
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
        st.session_state.zip_download_path = ""
        st.rerun()

# Form principal
st.header("Generador de patrón")

with st.form("pattern_form", clear_on_submit=False):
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

    st.session_state.pattern_name = st.selectbox(
        "Patrón de diseño",
        patrones_disponibles,
        index=patrones_disponibles.index(st.session_state.pattern_name)
        if st.session_state.pattern_name in patrones_disponibles
        else 0,
        disabled=st.session_state.locked
    )

    st.session_state.target_lang = st.selectbox(
        "Lenguaje objetivo",
        ["Python", "Java", "C"],
        index=["Python","Java","C"].index(st.session_state.target_lang)
        if st.session_state.target_lang in ["Python","Java","C"]
        else 0,
        disabled=st.session_state.locked
    )

    st.session_state.contexto_extra = st.text_area(
        "Contexto opcional (dominio / restricciones / requisitos)",
        placeholder="Ej: Servicio con caché distribuida, multihilo, bajo consumo de RAM...",
        height=180,
        disabled=st.session_state.locked,
        key="contexto_extra_textarea"
    )

    st.session_state.output_mode = st.selectbox(
        "Salida deseada",
        ["Explicación didáctica", "Proyecto descargable (.zip)"],
        index=["Explicación didáctica", "Proyecto descargable (.zip)"].index(st.session_state.output_mode)
        if st.session_state.output_mode in ["Explicación didáctica", "Proyecto descargable (.zip)"]
        else 0,
        disabled=st.session_state.locked
    )

    enviar = st.form_submit_button(
        "Generar con el LLM",
        type="primary",
        use_container_width=True,
        disabled=st.session_state.locked
    )

final_prompt = None
enviado = False
zip_mode = (st.session_state.output_mode == "Proyecto descargable (.zip)")

if enviar:
    enviado = True
    final_prompt = build_prompt_for_pattern(
        st.session_state.pattern_name,
        st.session_state.target_lang,
        st.session_state.contexto_extra,
        zip_mode=zip_mode
    )

if enviado and not st.session_state.locked:
    if not final_prompt or not final_prompt.strip():
        st.warning("No se ha podido construir el prompt.", icon="⚠️")
    else:
        st.session_state.locked = True
        provider = make_provider(
            st.session_state.proveedor_nombre,
            st.session_state.proveedor_modelo,
            temperature=0.2
        )
        st.session_state.messages = [{"role": "user", "content": final_prompt}]

        try:
            with st.chat_message("user"):
                st.markdown(final_prompt)

            with st.chat_message("assistant"):
                with st.spinner("Generando respuesta..."):
                    resp = provider.invoke(final_prompt)

                    if zip_mode:
                        # Intentar parsear el JSON y generar ZIP
                        try:
                            data = json.loads(resp)

                            project_id = str(uuid.uuid4())[:8]
                            base_dir = f"/mnt/data/project_{project_id}"
                            os.makedirs(base_dir, exist_ok=True)

                            # Crear ficheros
                            for f in data["files"]:
                                file_path = os.path.join(base_dir, f["path"])
                                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                                with open(file_path, "w", encoding="utf-8") as fh:
                                    fh.write(f["content"])

                            # README
                            with open(os.path.join(base_dir, "README.txt"), "w", encoding="utf-8") as fh:
                                fh.write(data.get("readme", ""))

                            # Empaquetar ZIP
                            zip_path = f"/mnt/data/{project_id}.zip"
                            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
                                for root_dir, _, files in os.walk(base_dir):
                                    for name in files:
                                        full = os.path.join(root_dir, name)
                                        arc = os.path.relpath(full, base_dir)
                                        z.write(full, arc)

                            st.session_state.zip_download_path = zip_path

                            st.markdown(f"Proyecto generado ✅\n\n[Descargar ZIP](sandbox:{zip_path})")
                        except Exception as zip_err:
                            st.error("El modelo no devolvió JSON válido para generar el zip.")
                            st.code(resp, language="json")
                            st.code(str(zip_err), language="text")

                    else:
                        # modo explicación normal
                        if st.session_state.display_formato == "texto plano":
                            st.text(resp)
                        elif st.session_state.display_formato == "html":
                            st.components.v1.html(resp, height=600, scrolling=True)
                        else:
                            st.markdown(resp)

            st.session_state.messages.append({"role": "assistant", "content": resp})
            st.session_state.response_done = True

            if not zip_mode:
                st.toast("Generación completa. Usa 'Reiniciar' para otra petición.", icon="✅")
            else:
                st.toast("ZIP generado. Usa el enlace para descargar.", icon="📦")

            st.rerun()

        except Exception as e:
            st.error(f"❌ Error al procesar tu petición.\n\n{str(e)}")
            st.code(traceback.format_exc(), language="python")
            st.session_state.locked = False

# Mostrar último resultado cuando no es zip_mode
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

# Si ya generamos zip, vuelve a mostrar enlace aunque se haya hecho rerun
if st.session_state.zip_download_path:
    st.divider()
    st.markdown(f"📦 Último ZIP generado: [Descargar](sandbox:{st.session_state.zip_download_path})")
