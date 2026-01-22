import streamlit as st
import pandas as pd
from groq import Groq

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Asistente Lab", page_icon="🔬")
st.title("🔬 Mentor de Lecciones Aprendidas")

# TU API KEY (Ya está puesta la correcta)
client = client = Groq(api_key=st.secrets["GROQ_API_KEY"])
# TU LINK CSV
SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTvj9cn1ql9m8eSih00RJ5LJSKvB9k1K9l9OqmPfXHVwt0LjPp56aPWz-IjRU4LS5tlNmDiRSFfDsOk/pub?gid=602113031&single=true&output=csv"

# --- FUNCIÓN DE CARGA ---
def cargar_conocimiento():
    print("--- INTENTANDO LEER GOOGLE SHEET ---") # ESTO SALDRÁ EN LA TERMINAL
    try:
        df = pd.read_csv(SHEET_URL)
        print(f"--- ÉXITO: Se encontraron {len(df)} filas en el Excel ---")
        
        # Unimos todo el texto para ver si no está vacío
        texto = df.to_string()
        return texto
    except Exception as e:
        print(f"--- ERROR LEYENDO EXCEL: {e} ---")
        return ""

# --- INTERFAZ ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Escribe tu duda aquí..."):
    # 1. Mostrar mensaje usuario
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generar respuesta
    with st.chat_message("assistant"):
        with st.status("Consultando base de datos...", expanded=True) as status:
            
            # PASO A: CARGAR DATOS
            datos = cargar_conocimiento()
            
            if not datos:
                st.error("¡No pude leer el Excel! Revisa la terminal.")
                st.stop()
            
            status.write("Datos leídos correctamente. Consultando a la IA...")
            print("--- ENVIANDO A GROQ ---")
            
            # PASO B: CONSULTAR GROQ
            try:
                completion = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {
                            "role": "system", 
                            "content": f"Eres un experto analizando estas tablas de datos: \n{datos}\n Respondé la duda del usuario basándote en ellas."
                        },
                        {"role": "user", "content": prompt}
                    ]
                )
                response = completion.choices[0].message.content
                print("--- GROQ RESPONDIÓ ---")
                status.update(label="¡Respuesta lista!", state="complete", expanded=False)
                st.markdown(response)
                
                # Guardar en historial
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                status.update(label="Error", state="error")
                st.error(f"Error hablando con Groq: {e}")
                print(f"--- ERROR GROQ: {e} ---")