"""
SEPARAR EL PREFIJO "TÍTULO I, II, III..." DE "Delito Genérico"

Ejemplo:
Delito Genérico antes:
  "Título I Delitos Contra la Vida y la Integridad Personal"

Después:
  Titulo = "Título I"
  Delito Genérico = "Delitos Contra la Vida y la Integridad Personal"

El script:
- Extrae el título romano inicial de "Delito Genérico".
- Lo coloca en una columna nueva llamada "Titulo".
- Elimina ese prefijo de "Delito Genérico", dejando la descripción restante.
- Si ya existe la columna "Titulo", la actualiza.
- No agrega Latitud ni Longitud.
- Conserva las demás columnas, hojas y registros.

Instalar:
  python -m pip install openpyxl

Ejecutar:
  python Separar_Titulo_Delito_Generico.py
"""

import re
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from openpyxl import load_workbook
from copy import copy


def clave_encabezado(valor):
    return re.sub(r"\s+", " ", str(valor or "")).strip().casefold()


def encontrar_columna(ws, encabezado):
    objetivo = clave_encabezado(encabezado)
    for col in range(1, ws.max_column + 1):
        if clave_encabezado(ws.cell(1, col).value) == objetivo:
            return col
    return None


def copiar_estilo(origen, destino):
    if origen.has_style:
        destino._style = copy(origen._style)
    if origen.number_format:
        destino.number_format = origen.number_format
    if origen.alignment:
        destino.alignment = copy(origen.alignment)
    if origen.protection:
        destino.protection = copy(origen.protection)


def main():
    root = tk.Tk()
    root.withdraw()

    archivo = filedialog.askopenfilename(
        title="Selecciona la base de delitos",
        filetypes=[("Archivos Excel", "*.xlsx")],
    )
    if not archivo:
        return

    wb = None
    try:
        wb = load_workbook(archivo)
        ws = wb["Base_Consolidada"] if "Base_Consolidada" in wb.sheetnames else wb.active

        col_generico = encontrar_columna(ws, "Delito Genérico")
        if col_generico is None:
            raise ValueError("No se encontró la columna 'Delito Genérico'.")

        col_titulo = encontrar_columna(ws, "Titulo")
        if col_titulo is None:
            # Insertar Titulo inmediatamente antes de Delito Genérico.
            ws.insert_cols(col_generico, 1)
            col_titulo = col_generico
            col_generico += 1
            ws.cell(1, col_titulo).value = "Titulo"
            copiar_estilo(ws.cell(1, col_generico), ws.cell(1, col_titulo))
            # Copiar ancho aproximado de la columna de Delito Genérico.
            letra_generico = ws.cell(1, col_generico).column_letter
            letra_titulo = ws.cell(1, col_titulo).column_letter
            if ws.column_dimensions[letra_generico].width:
                ws.column_dimensions[letra_titulo].width = ws.column_dimensions[letra_generico].width
        else:
            ws.cell(1, col_titulo).value = "Titulo"

        # Captura únicamente el prefijo Título + número romano al inicio.
        patron = re.compile(
            r"^\s*(t[ií]tulo\s+[ivxlcdm]+)\b\s*[-:–—]?\s*",
            re.IGNORECASE
        )

        filas_con_titulo = 0
        filas_sin_titulo = 0
        filas_modificadas = 0

        for fila in range(2, ws.max_row + 1):
            celda_gen = ws.cell(fila, col_generico)
            celda_tit = ws.cell(fila, col_titulo)
            valor = celda_gen.value

            if valor is None or not str(valor).strip():
                celda_tit.value = None
                filas_sin_titulo += 1
                continue

            texto = str(valor).strip()
            coincidencia = patron.match(texto)

            if coincidencia:
                titulo_extraido = coincidencia.group(1).strip()
                titulo_extraido = re.sub(
                    r"^t[ií]tulo", "Título", titulo_extraido, flags=re.IGNORECASE
                )
                titulo_extraido = re.sub(
                    r"\s+", " ", titulo_extraido
                )
                descripcion = texto[coincidencia.end():].strip()
                # Eliminar separadores residuales al inicio de la descripción.
                descripcion = re.sub(r"^[-:–—\s]+", "", descripcion).strip()

                celda_tit.value = titulo_extraido
                celda_gen.value = descripcion if descripcion else None
                filas_con_titulo += 1
                filas_modificadas += 1
            else:
                # No inventar un título para textos como "Falta Administrativa".
                celda_tit.value = None
                filas_sin_titulo += 1

        salida = filedialog.asksaveasfilename(
            title="Guardar base con la variable Titulo separada",
            defaultextension=".xlsx",
            initialfile=f"{Path(archivo).stem}_Titulo_Separado.xlsx",
            filetypes=[("Archivos Excel", "*.xlsx")],
        )
        if not salida:
            return

        wb.save(salida)

        messagebox.showinfo(
            "Separación finalizada",
            "Se separó el título de la descripción de 'Delito Genérico'.\n\n"
            "Ejemplo:\n"
            "Titulo = Título I\n"
            "Delito Genérico = Delitos Contra la Vida y la Integridad Personal\n\n"
            f"Registros con título extraído: {filas_con_titulo:,}\n"
            f"Registros sin título o no aplicables: {filas_sin_titulo:,}\n\n"
            "No se agregaron Latitud ni Longitud.\n"
            "Las demás variables y hojas se conservaron.\n\n"
            f"Archivo guardado:\n{salida}",
        )

    except Exception as exc:
        messagebox.showerror(
            "Error al separar Titulo",
            "No se pudo completar el proceso.\n\n"
            f"Detalle: {exc}\n\n"
            "Cierra el archivo Excel antes de ejecutar nuevamente.",
        )
    finally:
        if wb is not None:
            wb.close()


if __name__ == "__main__":
    main()
