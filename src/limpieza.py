import pandas as pd
#Constante para normalizar el Sexo del Paciente
SEXO_VALIDO = {
    "femenino": "F",
    "f": "F",
    "masculino": "M",
    "m": "M"
}

# Constante para normalizar los niveles de Triage
TRIAGE_NORMALIZADO = {
    "c1": "C1",
    "c2": "C2",
    "c3": "C3",
    "c4": "C4",
    "c5": "C5"
}

#Constantes para límites numéricos
PACIENTES_MIN = 0
COSTO_MIN = 0

# Constante para columnas requeridas
COLUMNAS_REQUERIDAS = {"EstablecimientoCodigo", "FechaAtencionTexto", "NumTotal", "SexoPaciente", "PrioridadTriage"}

def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    #normalizar nombres de columnas
    df.columns = df.columns.str.lower().str.strip()

    # Validar columnas requeridas
    if not COLUMNAS_REQUERIDAS.issubset(df.columns):
        raise ValueError(f"Faltan columnas requeridas: {COLUMNAS_REQUERIDAS - set(df.columns)}")

    #limpiar espacios de valores en columnas de texto
    df['sexopaciente'] = df['sexopaciente'].str.strip().str.lower()
    df['prioridadtriage'] = df['prioridadtriage'].str.strip().str.upper()

    # Normalizar Sexo del Paciente
    df['sexopaciente'] = df['sexopaciente'].map(SEXO_VALIDO).fillna(df['sexopaciente'])

    # Normalizar Prioridad Triage (quitando guiones, espacios y mapeando)
    df["PrioridadTriage"] = (
    df["PrioridadTriage"]
    .str.replace("-", "", regex=False)
    .str.replace(" ", "", regex=False)
    .str.lower()
    .str.strip()
    .map(TRIAGE_NORMALIZADO)
)
    # Validar valores numéricos
    df['numtotal'] = pd.to_numeric(df['numtotal'], errors='coerce')
    df['numtotal'] = df['numtotal'].where(df['numtotal'] >= PACIENTES_MIN, other=pd.NA)
    df['numtotal'] = df['numtotal'].where(df['numtotal'] >= COSTO_MIN, other=pd.NA)

    # Convertir fechas
    df["date of admission"] = pd.to_datetime(df["date of admission"], errors="coerce")
    df["discharge date"] = pd.to_datetime(df["discharge date"], errors="coerce")

    # Eliminar duplicados
    df = df.drop_duplicates()

    return df
