import streamlit as st
import re
import zipfile
import io

# Configuración de la página web
st.set_page_config(page_title="Invoice Name Trimmer", page_icon="📄", layout="centered")

st.title("📄 Invoice Name Trimmer")
st.write("Sube tus archivos PDF y XML de SUNAT para renombrarlos automáticamente al formato **Serie-Correlativo**.")

# 1. Componente para subir múltiples archivos
uploaded_files = st.file_uploader(
    "Selecciona o arrastra tus archivos aquí", 
    type=["pdf", "xml"], 
    accept_multiple_files=True
)

# Función para procesar y limpiar el nombre usando Expresiones Regulares (Regex)
def limpiar_nombre(nombre_original):
    # Corrección del patrón: Busca una letra seguida de 3 números (o números/letras) y el correlativo
    # Captura estructuras como F031-37962, E001-456, F999-0912835
    patron = r"([A-Z][A-Z0-9]{3}-\d+)"
    resultado = re.search(patron, nombre_original)
    
    if resultado:
        return resultado.group(1)
    return None

# Si el usuario ha subido archivos
if uploaded_files:
    st.subheader("Archivos Procesados")
    
    # Creamos un archivo ZIP en memoria para almacenar los archivos renombrados
    zip_buffer = io.BytesIO()
    exito = False
    
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for file in uploaded_files:
            nombre_original = file.name
            
            # Separamos el nombre de la extensión de forma segura (.pdf o .xml)
            if '.' in nombre_original:
                nombre_base, extension = nombre_original.rsplit('.', 1)
            else:
                nombre_base, extension = nombre_original, ""
            
            # Extraemos la parte importante (ej. F031-37962)
            nuevo_nombre_base = limpiar_nombre(nombre_base)
            
            if nuevo_nombre_base:
                nuevo_nombre_completo = f"{nuevo_nombre_base}.{extension}" if extension else nuevo_nombre_base
                st.success(f"🔄 `{nombre_original}` ➡️ **`{nuevo_nombre_completo}`**")
                
                # Leemos el contenido original del archivo (sin modificarlo)
                contenido = file.read()
                
                # Lo guardamos en el ZIP con el nuevo nombre
                zip_file.writestr(nuevo_nombre_completo, contenido)
                exito = True
            else:
                st.error(f"⚠️ El archivo `{nombre_original}` no cumple con el formato esperado.")
    
    # 2. Botón de descarga si se procesó correctamente al menos un archivo
    if exito:
        st.markdown("---")
        st.write("### ¡Listo! Descarga tus archivos procesados:")
        
        # Volvemos al inicio del buffer de memoria para la descarga
        zip_buffer.seek(0)
        
        st.download_button(
            label="📦 Descargar archivos renombrados (.ZIP)",
            data=zip_buffer,
            file_name="comprobantes_renombrados.zip",
            mime="application/zip"
        )
