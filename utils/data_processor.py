"""
Módulo de procesamiento de datos para análisis de votaciones
de la Asamblea Nacional
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import re


class VotacionesProcessor:
    """Procesador principal de datos de votaciones"""

    # Definición de las 10 categorías temáticas (V2.1)
    CATEGORIAS_TEMATICAS = {
        'Administrativo/Procedimiento': [
            'orden del día', 'cambio del orden', 'ampliación de convocatoria',
            'suspensión', 'aplazamiento', 'licencia', 'permiso', 'quórum',
            'procedimiento', 'calendario', 'cronograma', 'reglamento interno'
        ],
        'Leyes Sociales': [
            'salud', 'educación', 'vivienda', 'deporte', 'cultura', 'niñez',
            'adolescencia', 'juventud', 'adulto mayor', 'discapacidad',
            'seguridad social', 'protección social', 'derechos humanos',
            'igualdad', 'género', 'familia', 'bienestar'
        ],
        'Leyes Económicas/Fiscales': [
            'presupuesto', 'económico', 'tributario', 'impuesto', 'fiscal',
            'financiero', 'monetario', 'banco', 'crédito', 'deuda',
            'inversión', 'comercio', 'arancel', 'exportación', 'importación',
            'desarrollo productivo', 'pago'
        ],
        'Control Político': [
            'destitución', 'censura', 'interpelación', 'juicio político',
            'investigación', 'comisión de fiscalización',
            'rendición de cuentas', 'control político', 'moción de censura',
            'voto de confianza'
        ],
        'Nombramientos/Designaciones': [
            'nombramiento', 'designación', 'elección', 'ratificación',
            'posesión', 'consejo', 'directorio', 'comisión', 'candidatura',
            'terna', 'vocal', 'presidente', 'vicepresidente', 'delegado'
        ],
        'Reforma Institucional/Legal': [
            'reforma', 'codificación', 'ley orgánica', 'código', 'modificación',
            'derogatoria', 'enmienda', 'constitucional', 'institucional',
            'restructuración', 'reorganización', 'registro oficial'
        ],
        'Relaciones Internacionales': [
            'tratado', 'convenio internacional', 'protocolo', 'acuerdo internacional',
            'relaciones exteriores', 'cooperación internacional', 'diplomático',
            'embajador', 'consulado', 'bilateral', 'multilateral', 'organización internacional'
        ],
        'Transparencia y Anticorrupción': [
            'contraloría', 'auditoría', 'transparencia', 'acceso a información',
            'anticorrupción', 'ética', 'conflicto de interés', 'participación ciudadana',
            'veeduría', 'rendición de cuentas', 'fiscalización de fondos',
            'probidad', 'integridad'
        ],
        'Medio Ambiente y Recursos Naturales': [
            'medio ambiente', 'ambiental', 'ecológico', 'recursos naturales',
            'agua', 'forestal', 'biodiversidad', 'conservación', 'patrimonio natural',
            'cambio climático', 'sostenible', 'sustentable', 'minería', 'petróleo',
            'energía renovable', 'contaminación'
        ],
        'Seguridad y Defensa': [
            'seguridad ciudadana', 'fuerzas armadas', 'policía nacional',
            'defensa', 'militar', 'narcotráfico', 'crimen organizado',
            'seguridad interna', 'orden público', 'estado de excepción',
            'emergencia', 'delincuencia', 'violencia'
        ]
    }

    def __init__(self, excel_path: str):
        """Inicializa el procesador con la ruta del archivo Excel"""
        self.excel_path = excel_path
        self.df = None
        self.df_votaciones = None  # DataFrame agregado por votación

    def cargar_datos(self) -> pd.DataFrame:
        """Carga y limpia los datos (Excel o Parquet)"""
        print("Cargando datos...")

        # Detectar formato por extensión
        if self.excel_path.endswith('.parquet'):
            self.df = pd.read_parquet(self.excel_path)
        elif self.excel_path.endswith('.csv'):
            self.df = pd.read_csv(self.excel_path, encoding='utf-8-sig')
        else:
            # Por defecto, asumir Excel
            self.df = pd.read_excel(self.excel_path)

        # Limpiar nombres de columnas
        self.df.columns = self.df.columns.str.strip()

        # Convertir fecha a datetime
        self.df['Fecha_Sesión'] = pd.to_datetime(self.df['Fecha_Sesión'], errors='coerce')

        # Limpiar valores de texto
        text_columns = ['Asambleísta', 'Bancada', 'Moción', 'Voto']
        for col in text_columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].astype(str).str.strip()

        print(f"Datos cargados: {len(self.df)} registros")
        return self.df

    def clasificar_tematica(self, mocion: str) -> str:
        """
        Clasifica una moción en una de las 7 categorías temáticas
        usando análisis de palabras clave
        """
        if pd.isna(mocion) or mocion == 'nan':
            return 'Sin Clasificar'

        mocion_lower = mocion.lower()

        # Contar coincidencias por categoría
        coincidencias = {}
        for categoria, palabras_clave in self.CATEGORIAS_TEMATICAS.items():
            count = sum(1 for palabra in palabras_clave if palabra in mocion_lower)
            if count > 0:
                coincidencias[categoria] = count

        # Retornar la categoría con más coincidencias
        if coincidencias:
            return max(coincidencias, key=coincidencias.get)
        else:
            # Reglas adicionales si no hay coincidencias
            if 'proyecto de ley' in mocion_lower or 'archivo' in mocion_lower:
                return 'Reforma Institucional/Legal'
            elif 'resolución' in mocion_lower:
                return 'Control Político'
            else:
                return 'Administrativo/Procedimiento'

    def agregar_clasificacion_tematica(self) -> pd.DataFrame:
        """Agrega la columna de clasificación temática al DataFrame"""
        print("Clasificando temáticas...")
        self.df['Categoría_Temática'] = self.df['Moción'].apply(self.clasificar_tematica)

        # Mostrar distribución
        print("\nDistribución de categorías temáticas:")
        print(self.df['Categoría_Temática'].value_counts())

        return self.df

    def crear_df_votaciones(self) -> pd.DataFrame:
        """
        Crea un DataFrame agregado por votación (moción)
        con información resumida
        """
        print("Creando DataFrame de votaciones...")

        # Agrupar por identificador único de votación
        votaciones = []

        grouped = self.df.groupby(['Sesión', 'Número_Punto'])

        for (sesion, num_punto), grupo in grouped:
            votacion_info = {
                'Sesión': sesion,
                'Número_Punto': num_punto,
                'Fecha': grupo['Fecha_Sesión'].iloc[0],
                'Año': grupo['Año'].iloc[0],
                'Mes': grupo['Mes'].iloc[0],
                'Moción': grupo['Moción'].iloc[0],
                'Categoría_Temática': grupo['Categoría_Temática'].iloc[0],
                'Total_SI': grupo['Total_SI'].iloc[0],
                'Total_NO': grupo['Total_NO'].iloc[0],
                'Total_Blanco': grupo['Total_Blanco'].iloc[0],
                'Total_Abstención': grupo['Total_Abstención'].iloc[0],
                'Total_Ausentes': grupo['Total_Ausentes'].iloc[0],
                'Total_Presentes': grupo['Total_Presentes'].iloc[0],
                'Resultado': grupo['Resultado_Votación'].iloc[0]
            }
            votaciones.append(votacion_info)

        self.df_votaciones = pd.DataFrame(votaciones)
        print(f"Total de votaciones únicas: {len(self.df_votaciones)}")

        return self.df_votaciones

    def calcular_disciplina_partidaria(self) -> pd.DataFrame:
        """
        Calcula métricas de disciplina partidaria para cada bancada
        y cada votación
        """
        print("Calculando disciplina partidaria...")

        disciplina_data = []

        # Por cada votación
        grouped = self.df.groupby(['Sesión', 'Número_Punto', 'Bancada'])

        for (sesion, num_punto, bancada), grupo in grouped:
            if bancada == 'nan' or pd.isna(bancada):
                continue

            total_miembros = len(grupo)

            # Contar votos
            votos_si = len(grupo[grupo['Voto'] == 'SI'])
            votos_no = len(grupo[grupo['Voto'] == 'NO'])
            votos_abstencion = len(grupo[grupo['Voto'] == 'ABSTENCION'])
            votos_ausentes = len(grupo[grupo['Voto'] == 'AUSENTE'])
            votos_blanco = len(grupo[grupo['Voto'] == 'BLANCO'])

            # Determinar voto mayoritario (excluyendo ausentes)
            votos_efectivos = {
                'SI': votos_si,
                'NO': votos_no,
                'ABSTENCION': votos_abstencion,
                'BLANCO': votos_blanco
            }

            if sum(votos_efectivos.values()) > 0:
                voto_mayoritario = max(votos_efectivos, key=votos_efectivos.get)
                votos_mayoritarios = votos_efectivos[voto_mayoritario]

                # Índice de disciplina: % que votó con la mayoría de su bancada
                disciplina = (votos_mayoritarios / total_miembros) * 100
            else:
                voto_mayoritario = 'AUSENTE'
                disciplina = 0

            disciplina_data.append({
                'Sesión': sesion,
                'Número_Punto': num_punto,
                'Bancada': bancada,
                'Total_Miembros': total_miembros,
                'Votos_SI': votos_si,
                'Votos_NO': votos_no,
                'Votos_Abstención': votos_abstencion,
                'Votos_Ausentes': votos_ausentes,
                'Votos_Blanco': votos_blanco,
                'Voto_Mayoritario': voto_mayoritario,
                'Índice_Disciplina': round(disciplina, 2)
            })

        df_disciplina = pd.DataFrame(disciplina_data)
        print(f"Calculada disciplina para {len(df_disciplina)} combinaciones votación-bancada")

        return df_disciplina

    def preparar_datos_clustering(self) -> Tuple[pd.DataFrame, np.ndarray]:
        """
        Prepara matriz de votaciones para clustering de asambleístas
        Retorna DataFrame de asambleístas y matriz de votaciones
        """
        print("Preparando datos para clustering...")

        # Crear identificador único de votación
        self.df['ID_Votacion'] = (
            self.df['Sesión'].astype(str) + '_' +
            self.df['Número_Punto'].astype(str)
        )

        # Convertir votos a valores numéricos
        # SI=1, NO=-1, ABSTENCION=0, BLANCO=0, AUSENTE=NaN
        voto_map = {
            'SI': 1,
            'NO': -1,
            'ABSTENCION': 0,
            'BLANCO': 0,
            'AUSENTE': np.nan
        }

        self.df['Voto_Numerico'] = self.df['Voto'].map(voto_map)

        # Crear matriz pivote: filas=asambleístas, columnas=votaciones
        matriz_votaciones = self.df.pivot_table(
            index='Asambleísta',
            columns='ID_Votacion',
            values='Voto_Numerico',
            aggfunc='first'
        )

        # Información de asambleístas
        info_asambleistas = self.df.groupby('Asambleísta').agg({
            'Bancada': 'first',
            'Curul': 'first'
        }).reset_index()

        print(f"Matriz de clustering: {matriz_votaciones.shape[0]} asambleístas x {matriz_votaciones.shape[1]} votaciones")

        return info_asambleistas, matriz_votaciones

    def preparar_datos_clustering_curul(self) -> Tuple[pd.DataFrame, np.ndarray]:
        """
        Prepara matriz de votaciones para clustering por CURUL (no por asambleísta)

        Agrupa todos los votos de una curul independientemente de qué asambleísta votó.
        Esto refleja el comportamiento institucional de la posición, no de la persona.

        Returns:
            Tupla con:
            - info_curules: DataFrame con información de cada curul (Curul, Bancada, Asambleístas)
            - matriz_votaciones: Matriz numérica con curules en filas y votaciones en columnas
        """
        print("Preparando datos para clustering por curul...")

        # Crear identificador único de votación
        self.df['ID_Votacion'] = (
            self.df['Sesión'].astype(str) + '_' +
            self.df['Número_Punto'].astype(str)
        )

        # Convertir votos a valores numéricos
        # SI=1, NO=-1, ABSTENCION=0, BLANCO=0, AUSENTE=NaN
        voto_map = {
            'SI': 1,
            'NO': -1,
            'ABSTENCION': 0,
            'BLANCO': 0,
            'AUSENTE': np.nan
        }

        self.df['Voto_Numerico'] = self.df['Voto'].map(voto_map)

        # Crear matriz pivote: filas=CURULES, columnas=votaciones
        # Para cada curul, tomamos TODOS los votos (de todos los asambleístas que votaron)
        # Usamos 'mean' para agregar múltiples votos en la misma curul/votación
        # (aunque normalmente solo un asambleísta vota por curul en cada votación)
        matriz_votaciones = self.df.pivot_table(
            index='Curul',
            columns='ID_Votacion',
            values='Voto_Numerico',
            aggfunc='mean'  # Promedio si hay múltiples votos (raro pero posible)
        )

        # Información de curules: bancada y lista de asambleístas que han votado
        info_curules_list = []
        for curul in self.df['Curul'].unique():
            df_curul = self.df[self.df['Curul'] == curul]
            bancada = df_curul['Bancada'].iloc[0]
            asambleistas = sorted(df_curul['Asambleísta'].unique())
            asambleistas_str = ', '.join(asambleistas)
            num_asambleistas = len(asambleistas)

            info_curules_list.append({
                'Curul': curul,
                'Bancada': bancada,
                'Num_Asambleístas': num_asambleistas,
                'Asambleístas': asambleistas_str
            })

        info_curules = pd.DataFrame(info_curules_list)

        print(f"Matriz de clustering por curul: {matriz_votaciones.shape[0]} curules x {matriz_votaciones.shape[1]} votaciones")
        print(f"Promedio de asambleístas por curul: {info_curules['Num_Asambleístas'].mean():.2f}")
        print(f"Curules con múltiples asambleístas: {(info_curules['Num_Asambleístas'] > 1).sum()} ({(info_curules['Num_Asambleístas'] > 1).sum() / len(info_curules) * 100:.1f}%)")

        return info_curules, matriz_votaciones

    def procesar_todo(self) -> Dict:
        """Ejecuta todo el pipeline de procesamiento"""
        self.cargar_datos()
        self.agregar_clasificacion_tematica()

        df_votaciones = self.crear_df_votaciones()
        df_disciplina = self.calcular_disciplina_partidaria()
        info_asambleistas, matriz_votaciones = self.preparar_datos_clustering()
        info_curules, matriz_votaciones_curul = self.preparar_datos_clustering_curul()

        return {
            'df_principal': self.df,
            'df_votaciones': df_votaciones,
            'df_disciplina': df_disciplina,
            'info_asambleistas': info_asambleistas,
            'matriz_votaciones': matriz_votaciones,
            'info_curules': info_curules,
            'matriz_votaciones_curul': matriz_votaciones_curul
        }


def obtener_resumen_estadistico(df: pd.DataFrame) -> Dict:
    """Genera resumen estadístico general"""
    return {
        'total_votaciones': df['Moción'].nunique(),
        'total_asambleistas': df['Asambleísta'].nunique(),
        'total_sesiones': df['Sesión'].nunique(),
        'total_bancadas': df['Bancada'].nunique(),
        'fecha_inicio': df['Fecha_Sesión'].min(),
        'fecha_fin': df['Fecha_Sesión'].max(),
        'total_registros': len(df)
    }


def calcular_disciplina_individual(df: pd.DataFrame, df_disciplina: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula el índice de disciplina individual para cada asambleísta.

    Para cada asambleísta, calcula cuántas veces votó con la mayoría de su bancada
    vs el total de votaciones en las que participó (excluyendo ausencias).

    Args:
        df: DataFrame principal con todos los votos
        df_disciplina: DataFrame con disciplina por bancada-votación

    Returns:
        DataFrame con índice de disciplina por asambleísta
    """
    # Crear ID de votación
    df = df.copy()
    df['ID_Votacion'] = df['Sesión'].astype(str) + '_' + df['Número_Punto'].astype(str)

    # Merge con disciplina de bancada para obtener voto mayoritario
    df_merge = df.merge(
        df_disciplina[['Sesión', 'Número_Punto', 'Bancada', 'Voto_Mayoritario']],
        on=['Sesión', 'Número_Punto', 'Bancada'],
        how='left',
        suffixes=('', '_Mayoritario')
    )

    # Calcular disciplina por asambleísta
    resultados = []

    for asambleista in df_merge['Asambleísta'].unique():
        df_asam = df_merge[df_merge['Asambleísta'] == asambleista]

        # Filtrar solo votos efectivos (no ausencias)
        df_efectivos = df_asam[df_asam['Voto'] != 'AUSENTE']

        if len(df_efectivos) == 0:
            continue

        # Contar cuántas veces votó con la mayoría de su bancada
        votos_con_mayoria = len(df_efectivos[
            df_efectivos['Voto'] == df_efectivos['Voto_Mayoritario']
        ])

        total_votos_efectivos = len(df_efectivos)

        # Calcular índice
        indice = (votos_con_mayoria / total_votos_efectivos) * 100

        # Obtener bancada
        bancada = df_asam['Bancada'].iloc[0]

        resultados.append({
            'Asambleísta': asambleista,
            'Bancada': bancada,
            'Votos_Total': total_votos_efectivos,
            'Votos_con_Mayoría': votos_con_mayoria,
            'Votos_Contra_Mayoría': total_votos_efectivos - votos_con_mayoria,
            'Índice_Disciplina_Individual': round(indice, 2)
        })

    df_resultado = pd.DataFrame(resultados)
    df_resultado = df_resultado.sort_values('Índice_Disciplina_Individual', ascending=False)

    return df_resultado


def obtener_ranking_disciplina(
    df_disciplina_individual: pd.DataFrame,
    bancada: str = None,
    top_n: int = 5
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Obtiene el ranking de asambleístas más y menos disciplinados.

    Args:
        df_disciplina_individual: DataFrame con disciplina individual
        bancada: Bancada a filtrar (None para todas)
        top_n: Número de asambleístas a retornar en cada ranking

    Returns:
        Tupla con (top más disciplinados, top menos disciplinados)
    """
    df = df_disciplina_individual.copy()

    # Filtrar por bancada si se especifica
    if bancada and bancada != 'Todas':
        df = df[df['Bancada'] == bancada]

    # Top más disciplinados
    mas_disciplinados = df.nlargest(top_n, 'Índice_Disciplina_Individual')

    # Top menos disciplinados
    menos_disciplinados = df.nsmallest(top_n, 'Índice_Disciplina_Individual')

    return mas_disciplinados, menos_disciplinados


def calcular_disciplina_por_curul(df: pd.DataFrame, df_disciplina: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula el índice de disciplina por CURUL (no por asambleísta individual).

    Esto es importante porque en una curul pueden votar diferentes asambleístas
    (principal y alternos/suplentes). El análisis por curul es más preciso ya que
    representa la posición institucional, no la persona.

    Para cada curul, calcula cuántas veces los votos emitidos desde esa curul
    coincidieron con la mayoría de su bancada.

    Args:
        df: DataFrame principal con todos los votos
        df_disciplina: DataFrame con disciplina por bancada-votación

    Returns:
        DataFrame con índice de disciplina por curul, incluyendo lista de asambleístas
        que han votado en cada curul
    """
    # Crear ID de votación
    df = df.copy()
    df['ID_Votacion'] = df['Sesión'].astype(str) + '_' + df['Número_Punto'].astype(str)

    # Merge con disciplina de bancada para obtener voto mayoritario
    df_merge = df.merge(
        df_disciplina[['Sesión', 'Número_Punto', 'Bancada', 'Voto_Mayoritario']],
        on=['Sesión', 'Número_Punto', 'Bancada'],
        how='left',
        suffixes=('', '_Mayoritario')
    )

    # Calcular disciplina por curul
    resultados = []

    for curul in df_merge['Curul'].unique():
        df_curul = df_merge[df_merge['Curul'] == curul]

        # Obtener lista de asambleístas que han votado en esta curul
        asambleistas = df_curul['Asambleísta'].unique()
        asambleistas_str = ', '.join(sorted(asambleistas))

        # Filtrar solo votos efectivos (no ausencias)
        df_efectivos = df_curul[df_curul['Voto'] != 'AUSENTE']

        if len(df_efectivos) == 0:
            continue

        # Contar cuántas veces votó con la mayoría de su bancada
        votos_con_mayoria = len(df_efectivos[
            df_efectivos['Voto'] == df_efectivos['Voto_Mayoritario']
        ])

        total_votos_efectivos = len(df_efectivos)

        # Calcular índice
        indice = (votos_con_mayoria / total_votos_efectivos) * 100

        # Obtener bancada (debería ser única por curul)
        bancada = df_curul['Bancada'].iloc[0]

        resultados.append({
            'Curul': curul,
            'Bancada': bancada,
            'Num_Asambleístas': len(asambleistas),
            'Asambleístas': asambleistas_str,
            'Votos_Total': total_votos_efectivos,
            'Votos_con_Mayoría': votos_con_mayoria,
            'Votos_Contra_Mayoría': total_votos_efectivos - votos_con_mayoria,
            'Índice_Disciplina_Curul': round(indice, 2)
        })

    df_resultado = pd.DataFrame(resultados)
    df_resultado = df_resultado.sort_values('Índice_Disciplina_Curul', ascending=False)

    return df_resultado


def obtener_ranking_disciplina_curul(
    df_disciplina_curul: pd.DataFrame,
    bancada: str = None,
    top_n: int = 5
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Obtiene el ranking de curules más y menos disciplinadas.

    Args:
        df_disciplina_curul: DataFrame con disciplina por curul
        bancada: Bancada a filtrar (None para todas)
        top_n: Número de curules a retornar en cada ranking

    Returns:
        Tupla con (top más disciplinadas, top menos disciplinadas)
    """
    df = df_disciplina_curul.copy()

    # Filtrar por bancada si se especifica
    if bancada and bancada != 'Todas':
        df = df[df['Bancada'] == bancada]

    # Top más disciplinadas
    mas_disciplinadas = df.nlargest(top_n, 'Índice_Disciplina_Curul')

    # Top menos disciplinadas
    menos_disciplinadas = df.nsmallest(top_n, 'Índice_Disciplina_Curul')

    return mas_disciplinadas, menos_disciplinadas


def obtener_detalle_asambleistas_por_curul(df: pd.DataFrame) -> pd.DataFrame:
    """
    Obtiene el detalle de participación de asambleístas en cada curul.

    Para cada curul, lista todos los asambleístas que han votado,
    el número de votaciones en las que participaron y el porcentaje
    de participación relativo al total de votos emitidos desde esa curul.

    IMPORTANTE: El porcentaje se calcula respecto al total de votos de la curul,
    no del período completo. Esto asegura que los porcentajes sumen 100% dentro
    de cada curul cuando hay múltiples asambleístas (principal + alternos).

    Args:
        df: DataFrame principal con todos los votos

    Returns:
        DataFrame con columnas:
        - Curul: Número de curul
        - Bancada: Bancada a la que pertenece
        - Asambleísta: Nombre del asambleísta
        - Num_Votaciones: Cantidad de veces que votó desde esa curul
        - Porcentaje_Participacion: % respecto al total de votos de la curul
        - Total_Votos_Curul: Total de votos emitidos desde la curul
        - Total_Votaciones_Periodo: Total de votaciones del período analizado
    """
    # Total de votaciones únicas
    total_votaciones = df.groupby(['Sesión', 'Número_Punto']).ngroups

    resultados = []

    for curul in sorted(df['Curul'].unique()):
        df_curul = df[df['Curul'] == curul]
        bancada = df_curul['Bancada'].iloc[0]

        # Contar participación por asambleísta en esta curul
        participacion = df_curul[df_curul['Voto'] != 'AUSENTE'].groupby('Asambleísta').agg({
            'Moción': 'count'  # Número de votaciones
        }).reset_index()

        participacion.columns = ['Asambleísta', 'Num_Votaciones']

        # Calcular porcentaje respecto al total de votos de ESTA CURUL (no del período completo)
        # Esto asegura que los porcentajes sumen 100% dentro de cada curul
        total_votos_curul = participacion['Num_Votaciones'].sum()
        participacion['Porcentaje_Participacion'] = (
            participacion['Num_Votaciones'] / total_votos_curul * 100
        ).round(2)

        # Ordenar por número de votaciones (mayor a menor)
        participacion = participacion.sort_values('Num_Votaciones', ascending=False)

        # Agregar info de curul
        participacion['Curul'] = curul
        participacion['Bancada'] = bancada
        participacion['Total_Votaciones_Periodo'] = total_votaciones
        participacion['Total_Votos_Curul'] = total_votos_curul

        resultados.append(participacion)

    # Concatenar todos los resultados
    df_detalle = pd.concat(resultados, ignore_index=True)

    # Reordenar columnas
    df_detalle = df_detalle[[
        'Curul',
        'Bancada',
        'Asambleísta',
        'Num_Votaciones',
        'Porcentaje_Participacion',
        'Total_Votos_Curul',
        'Total_Votaciones_Periodo'
    ]]

    return df_detalle
