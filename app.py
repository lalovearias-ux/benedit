import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb, to_hex
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.image as mpimg
import os
import time

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Prueba de Benedict", layout="wide")

st.title("🧪 Simulación: Prueba de Benedict")
st.markdown("""
El reactivo de Benedict cambia de color (**Azul → Verde → Amarillo → Naranja → Rojo Ladrillo**) 
al calentarse en presencia de azúcares reductores. Selecciona tus sustancias y enciende el baño maría.
""")

# --- 1. BASE DE DATOS QUÍMICA ---
sustancias = {
    "Agua Destilada (Control)": 0,
    "Orina de persona sana": 0,
    "Orina de persona con diabetes": 4,
    "Sprite (Jarabe Maíz)": 4,
    "Leche Entera": 1,
    "Leche Deslactosada": 3,
    "Miel de abeja": 4,
    "Azúcar/Sacarosa": 0,
    "Almidón (Disolución)": 0,
    "Jugo de Manzana": 3
}

colores_benedict = ["#2196F3", "#4CAF50", "#FFEB3B", "#FF9800", "#D84315"]
lista_nombres = list(sustancias.keys())

def obtener_color_reaccion(nivel_azucar, progreso):
    if nivel_azucar == 0 or progreso == 0:
        return colores_benedict[0] 
    
    idx_actual = progreso * nivel_azucar
    idx_bajo = int(np.floor(idx_actual))
    idx_alto = int(np.ceil(idx_actual))
    
    if idx_bajo == idx_alto: return colores_benedict[idx_bajo]
        
    peso = idx_actual - idx_bajo
    rgb_bajo = np.array(to_rgb(colores_benedict[idx_bajo]))
    rgb_alto = np.array(to_rgb(colores_benedict[idx_alto]))
    
    rgb_mezcla = rgb_bajo * (1 - peso) + rgb_alto * peso
    return to_hex(rgb_mezcla)

# --- 2. INTERFAZ: SELECTORES ---
st.header("1. Prepara tus tubos de ensayo")
cols = st.columns(6)
selecciones = []

# Distribuimos los 6 selectores en 6 columnas
for i in range(6):
    with cols[i]:
        sel = st.selectbox(f"Tubo {i+1}", lista_nombres, index=i)
        selecciones.append(sel)

# --- 3. ESTADO DE LA ANIMACIÓN ---
# Streamlit necesita "recordar" en qué parte del tiempo vamos
if 'progreso' not in st.session_state:
    st.session_state.progreso = 0.0

st.divider()
st.header("2. Controles del Baño María")

col_btn1, col_btn2 = st.columns([1, 1])
iniciar = col_btn1.button("▶️ ENCENDER BAÑO MARÍA (Animación)", use_container_width=True, type="primary")
reiniciar = col_btn2.button("🔄 VACIAR Y LIMPIAR TUBOS (Reiniciar)", use_container_width=True)

if reiniciar:
    st.session_state.progreso = 0.0

# El espacio vacío donde vivirá nuestra gráfica sin parpadear
espacio_grafica = st.empty()

# --- 4. FUNCIÓN DE DIBUJO ---
def dibujar_laboratorio(progreso_actual):
    tiempo_minutos = progreso_actual * 5.0 
    
    fig, ax = plt.subplots(figsize=(14, 6))
    posiciones_x = np.arange(1, 7)
    
    for i, sustancia in enumerate(selecciones):
        nivel = sustancias[sustancia]
        color_actual = obtener_color_reaccion(nivel, progreso_actual)
        
        # Líquido y cristal
        ax.bar(posiciones_x[i], 6, width=0.6, color=color_actual, edgecolor='black', linewidth=1.5, align='center', bottom=0.5)
        ax.bar(posiciones_x[i], 7.5, width=0.65, color='none', edgecolor='#B0BEC5', linewidth=3, align='center', bottom=0.2, alpha=0.7)
        ax.plot([posiciones_x[i]-0.2, posiciones_x[i]-0.2], [1, 7], color='white', linewidth=2, alpha=0.6)

    ax.set_xticks(posiciones_x)
    ax.set_xticklabels(selecciones, rotation=0, ha='center', fontsize=10, fontweight='bold')

    # Reloj Digital
    mins = int(tiempo_minutos)
    segs = int((tiempo_minutos - mins) * 60)
    estilo_reloj = dict(boxstyle='round,pad=0.4', facecolor='black', edgecolor='#00FF00', linewidth=2)
    ax.text(3.5, 9.5, f"⏱️ {mins:02d}:{segs:02d}", color='#00FF00', fontsize=26, fontweight='bold', ha='center', va='center', bbox=estilo_reloj, family='monospace')

    # Logo (Busca logo.png en tu GitHub)
    if os.path.exists('logo.png'):
        try:
            img = mpimg.imread('logo.png')
            imagebox = OffsetImage(img, zoom=0.3)
            ab = AnnotationBbox(imagebox, (6.8, 10.5), frameon=False, box_alignment=(1, 1))
            ax.add_artist(ab)
        except Exception:
            pass

    # Fijamos los límites estrictamente para que los tubos NUNCA cambien de tamaño
    ax.set_ylim(0, 11)
    ax.set_xlim(0.2, 7.8)
    ax.axis('off')
    
    return fig

# --- 5. EJECUCIÓN DE LA ANIMACIÓN ---
if iniciar:
    # Bucle de animación: Dibuja, espera 0.1s, y vuelve a dibujar encima
    for paso in range(int(st.session_state.progreso * 100), 101, 2):
        st.session_state.progreso = paso / 100.0
        figura = dibujar_laboratorio(st.session_state.progreso)
        
        # Manda la foto al espacio vacío
        espacio_grafica.pyplot(figura)
        plt.close(figura) # Limpia la memoria
        time.sleep(0.1) # Pausa para que el ojo humano vea la animación
else:
    # Si no estamos animando, solo dibuja el estado actual (estático)
    figura = dibujar_laboratorio(st.session_state.progreso)
    espacio_grafica.pyplot(figura)
    plt.close(figura)
