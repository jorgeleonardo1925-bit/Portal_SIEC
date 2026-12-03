
import pandas as pd
import os
import tkinter as tk
from tkinter import filedialog, messagebox


def limpiar_espacios_texto(valor):
    if pd.isna(valor):
        return valor

    if isinstance(valor, str):
        return " ".join(valor.split())

    return valor


def normalizar_mes(valor):
    if pd.isna(valor):
        return valor

    if isinstance(valor, str):
        meses = {
            "enero": "Enero", "ene": "Enero",
            "febrero": "Febrero", "feb": "Febrero",
            "marzo": "Marzo", "mar": "Marzo",
            "abril": "Abril", "abr": "Abril",
            "mayo": "Mayo", "may": "Mayo",
            "junio": "Junio", "jun": "Junio",
            "julio": "Julio", "jul": "Julio",
            "agosto": "Agosto", "ago": "Agosto",
            "septiembre": "Septiembre",
            "setiembre": "Septiembre",
            "sep": "Septiembre", "set": "Septiembre",
            "octubre": "Octubre", "oct": "Octubre",
            "noviembre": "Noviembre", "nov": "Noviembre",
            "diciembre": "Diciembre", "dic": "Diciembre"
        }

        return meses.get(valor.strip().lower(), valor.strip())

    return valor


def limpiar_dataframe(df):
    df = df.copy()

    # Limpiar nombres de columnas
    df.columns = [" ".join(str(col).split()) for col in df.columns]

    # Limpiar valores de texto
    columnas_texto = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for columna in columnas_texto:
        df[columna] = df[columna].map(limpiar_espacios_texto)

    # Normalizar columna Mes
    columna_mes = next(
        (
            col for col in df.columns
            if str(col).strip().lower() == "mes"
        ),
        None
    )

    if columna_mes is not None:
        df[columna_mes] = df[columna_mes].map(normalizar_mes)

    return df


def consolidar_archivos():

    # Seleccionar archivos Excel
    archivos = filedialog.askopenfilenames(
        title="Selecciona los archivos Excel que deseas consolidar",
        filetypes=[("Archivos Excel", "*.xlsx *.xls")]
    )

    if not archivos:
        return

    lista_datos = []

    for archivo in archivos:

        try:
            # Leer primera hoja del Excel
            df = pd.read_excel(archivo, sheet_name=0)

            # Limpiar datos
            df = limpiar_dataframe(df)

            # Agregar nombre del archivo de origen
            df["archivo_origen"] = os.path.basename(archivo)

            lista_datos.append(df)

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No se pudo leer:\n{archivo}\n\n{error}"
            )
            return

    # Unir todos los archivos
    consolidado = pd.concat(
        lista_datos,
        ignore_index=True
    )

    # Seleccionar ubicación de salida
    archivo_salida = filedialog.asksaveasfilename(
        title="Guardar base consolidada",
        defaultextension=".xlsx",
        initialfile="base_consolidada.xlsx",
        filetypes=[("Excel", "*.xlsx")]
    )

    if not archivo_salida:
        return

    # Exportar consolidado
    consolidado.to_excel(
        archivo_salida,
        index=False
    )

    messagebox.showinfo(
        "Consolidación completada",
        f"Archivos procesados: {len(archivos)}\n"
        f"Total de registros: {len(consolidado):,}\n\n"
        f"Guardado en:\n{archivo_salida}"
    )


# Ejecutar programa
if __name__ == "__main__":
    ventana = tk.Tk()
    ventana.withdraw()

    consolidar_archivos()
