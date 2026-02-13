import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

# ----- Título -----
st.title("Calculadora de periodo de prácticas")

# ----- Datos del alumno -----
nombre_alumno = st.text_input("Nombre del alumno", value="Alumno")
fecha_inicio = st.date_input("Fecha de inicio de prácticas")
total_horas = st.number_input("Total de horas requeridas", min_value=1, value=200)

# ----- Horas por día -----
st.markdown("### Horas por día de la semana")
horas_por_dia = {
    "Lunes": st.number_input("Lunes", min_value=0.0, value=8.0, step=0.5),
    "Martes": st.number_input("Martes", min_value=0.0, value=8.0, step=0.5),
    "Miércoles": st.number_input("Miércoles", min_value=0.0, value=8.0, step=0.5),
    "Jueves": st.number_input("Jueves", min_value=0.0, value=8.0, step=0.5),
    "Viernes": st.number_input("Viernes", min_value=0.0, value=8.0, step=0.5)
}

# ----- Carga CSV de festivos -----
st.markdown("### Carga un archivo CSV con los festivos del curso")
uploaded_file = st.file_uploader("Elige un archivo CSV", type="csv")

lista_festivos = []
if uploaded_file is not None:
    df_festivos = pd.read_csv(uploaded_file)
    lista_festivos = pd.to_datetime(df_festivos['fecha']).dt.date.tolist()

# ----- Cálculo de la fecha de finalización -----
if st.button("Calcular fecha de finalización"):

    horas_acumuladas = 0
    fecha_actual = fecha_inicio
    dias_practicas = 0

    while horas_acumuladas < total_horas:

        dia_semana = fecha_actual.weekday()  # 0 = lunes, 6 = domingo

        # Solo lunes a viernes y no festivo
        if dia_semana < 5 and fecha_actual not in lista_festivos:
            dia_nombre = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"][dia_semana]
            horas_acumuladas += horas_por_dia[dia_nombre]
            dias_practicas += 1

        fecha_actual += timedelta(days=1)

    fecha_final = fecha_actual - timedelta(days=1)

    st.success(f"Fecha de finalización: {fecha_final}")
    st.info(f"Días efectivos de prácticas: {dias_practicas}")

    # ----- Crear PDF -----
    pdf_buffer = io.BytesIO()
    c = canvas.Canvas(pdf_buffer, pagesize=letter)
    c.setFont("Helvetica", 12)

    c.drawString(100, 750, f"Periodo de prácticas - Alumno: {nombre_alumno}")
    c.drawString(100, 730, f"Fecha de inicio: {fecha_inicio}")
    c.drawString(100, 710, f"Fecha de finalización: {fecha_final}")
    c.drawString(100, 690, f"Días efectivos de prácticas: {dias_practicas}")
    c.drawString(100, 670, "Horas por día:")

    y = 650
    for dia, horas in horas_por_dia.items():
        c.drawString(120, y, f"{dia}: {horas} horas")
        y -= 20

    c.showPage()
    c.save()
    pdf_buffer.seek(0)

    # ----- Botón para descargar PDF -----
    st.download_button(
        label="Descargar PDF",
        data=pdf_buffer,
        file_name=f"{nombre_alumno}_practicas.pdf",
        mime="application/pdf"
    )
