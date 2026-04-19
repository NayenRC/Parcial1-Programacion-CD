import pandas as pd

# Constante para normalizar el Sexo del Paciente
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

# Constantes para límites numéricos
PACIENTES_MIN = 0
COSTO_MIN = 0

# Constante para columnas requeridas (dejamos los nombres originales para la validación inicial)
COLUMNAS_REQUERIDAS = {'EstablecimientoCodigo', 'EstablecimientoGlosa', 'RegionCodigo',
       'RegionGlosa', 'ComunaCodigo', 'ComunaGlosa', 'ServicioSaludCodigo',
       'ServicioSaludGlosa', 'TipoEstablecimiento','DependenciaAdministrativa',
       'NivelAtencion', 'TipoUrgencia', 'Latitud','Longitud', 'NivelComplejidad',
       'Anio', 'SemanaEstadistica','OrdenCausa', 'Causa', 'NumTotal', 'NumMenor1Anio', 'Num1a4Anios',
       'Num5a14Anios', 'Num15a64Anios', 'Num65oMas', 'FechaAtencionTexto',
       'SexoPaciente', 'PrioridadTriage', 'CostoAtencionCLP'}


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Validar columnas requeridas (ANTES de pasarlas a minúsculas)
    columnas_faltantes = COLUMNAS_REQUERIDAS - set(df.columns)
    if columnas_faltantes:
        raise ValueError(f"Faltan columnas requeridas: {', '.join(columnas_faltantes)}")

    # 2. Normalizar nombres de columnas a minúsculas
    df.columns = df.columns.str.lower().str.strip()

    # 3. Limpiar espacios en columnas de texto y manejar nulos de texto
    columnas_texto = ['establecimientoglosa', 'regionglosa', 'comunaglosa', 'serviciosaludglosa',
                      'tipoestablecimiento', 'dependenciaadministrativa', 'nivelatencion',
                      'tipourgencia', 'nivelcomplejidad', 'causa']
    for col in columnas_texto:
        # Quitamos espacios
        df[col] = df[col].str.strip()
        # Rellenamos los vacíos/nulos con "Sin Información" (o puedes usar dropna si prefieres eliminarlos)
        df[col] = df[col].fillna("Sin Información")

    # 4. Normalizar Sexo Paciente (Faltaba implementarlo)
    df["sexopaciente"] = (
        df["sexopaciente"]
        .str.lower()
        .str.strip()
        .map(SEXO_VALIDO)
    )
    df["sexopaciente"] = df["sexopaciente"].fillna("Desconocido") # Rellenar nulos de sexo

    # 5. Normalizar prioridad triage quitando guiones, espacios y mapeando
    df["prioridadtriage"] = (
        df["prioridadtriage"]
        .str.replace("-", "", regex=False)
        .str.replace(" ", "", regex=False)
        .str.lower()
        .str.strip()
        .map(TRIAGE_NORMALIZADO)
    )
    df["prioridadtriage"] = df["prioridadtriage"].fillna("Desconocido") # Los 'c-3', 'c3' se mapean, el resto queda nulo/desconocido

    # 6. Validar y normalizar valores numéricos (NumTotal y Costo)
    df['numtotal'] = pd.to_numeric(df['numtotal'], errors='coerce')
    df['costoatencionclp'] = pd.to_numeric(df['costoatencionclp'], errors='coerce')

    # Manejar nulos en numéricos (ejemplo: rellenar con 0)
    df['numtotal'] = df['numtotal'].fillna(0)
    df['costoatencionclp'] = df['costoatencionclp'].fillna(0)

    # Filtrar rangos extraños (Eliminar o ajustar valores negativos)
    df = df[df['numtotal'] >= PACIENTES_MIN]
    df = df[df['costoatencionclp'] >= COSTO_MIN]

    # 7. Manejar Coordenadas (Latitud y Longitud vacíos)
    df['latitud'] = pd.to_numeric(df['latitud'], errors='coerce')
    df['longitud'] = pd.to_numeric(df['longitud'], errors='coerce')
    # Opcional: df = df.dropna(subset=['latitud', 'longitud']) si es obligatorio tener ubicación

    # 8. Convertir fechas (Se corrige el nombre de la columna y se usa formato inferido)
    # dayfirst=True asume que el formato es DD/MM/YYYY o DD.MM.YY que es común en Chile
    df["fechaatenciontexto"] = pd.to_datetime(df["fechaatenciontexto"], errors="coerce", dayfirst=True, format="mixed")

    # 9. Eliminar duplicados
    df = df.drop_duplicates()

    return df