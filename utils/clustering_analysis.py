"""
Módulo de análisis de clustering para asambleístas
Identifica patrones de votación y similitudes entre asambleístas
"""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import pdist, squareform
from typing import Dict, Tuple, List
import warnings
warnings.filterwarnings('ignore')


class ClusteringAnalyzer:
    """Analizador de clustering para votaciones de asambleístas"""

    def __init__(self, matriz_votaciones: pd.DataFrame, info_asambleistas: pd.DataFrame):
        """
        Inicializa el analizador

        Args:
            matriz_votaciones: DataFrame con asambleístas/curules en filas y votaciones en columnas
            info_asambleistas: DataFrame con información de cada asambleísta/curul (bancada, etc.)
        """
        self.matriz_votaciones = matriz_votaciones
        self.info_asambleistas = info_asambleistas
        self.matriz_procesada = None
        self.pca_results = None

        # Detectar si estamos analizando por Asambleísta o Curul
        # El primer campo del info DataFrame determina el tipo de análisis
        self.id_column = info_asambleistas.columns[0]  # 'Asambleísta' o 'Curul'

    def preparar_matriz(self) -> np.ndarray:
        """
        Prepara la matriz para clustering:
        - Rellena valores faltantes (ausencias) con la media del asambleísta
        - Normaliza los datos
        """
        print("Preparando matriz para clustering...")

        # Copiar matriz
        matriz = self.matriz_votaciones.copy()

        # Rellenar NaN con 0 (ausencias se tratan como neutrales)
        # Alternativa: rellenar con la media del asambleísta
        matriz_filled = matriz.fillna(0)

        # Normalizar por asambleísta (estandarizar)
        scaler = StandardScaler()
        self.matriz_procesada = scaler.fit_transform(matriz_filled)

        print(f"Matriz procesada: {self.matriz_procesada.shape}")

        return self.matriz_procesada

    def calcular_similitudes(self) -> pd.DataFrame:
        """
        Calcula la matriz de similitud entre asambleístas
        usando similitud de coseno
        """
        print("Calculando similitudes entre asambleístas...")

        if self.matriz_procesada is None:
            self.preparar_matriz()

        # Calcular similitud de coseno
        similitud = cosine_similarity(self.matriz_procesada)

        # Convertir a DataFrame
        df_similitud = pd.DataFrame(
            similitud,
            index=self.matriz_votaciones.index,
            columns=self.matriz_votaciones.index
        )

        return df_similitud

    def encontrar_mas_cercanos(self, asambleista, n: int = 10) -> pd.DataFrame:
        """
        Encuentra los N elementos más cercanos a uno dado
        basado en patrones de votación

        Args:
            asambleista: ID del asambleísta o curul (int o str)
            n: Número de elementos más cercanos a retornar

        Returns:
            DataFrame con los elementos más cercanos y su similitud
        """
        df_similitud = self.calcular_similitudes()

        if asambleista not in df_similitud.index:
            raise ValueError(f"{self.id_column} '{asambleista}' no encontrado")

        # Obtener similitudes para el elemento
        similitudes = df_similitud[asambleista].sort_values(ascending=False)

        # Excluir el mismo elemento
        similitudes = similitudes[similitudes.index != asambleista]

        # Tomar top N
        top_n = similitudes.head(n)

        # Agregar información de bancada
        resultado = pd.DataFrame({
            self.id_column: top_n.index,
            'Similitud': top_n.values
        })

        resultado = resultado.merge(
            self.info_asambleistas[[self.id_column, 'Bancada']],
            on=self.id_column,
            how='left'
        )

        return resultado

    def encontrar_mas_lejanos(self, asambleista, n: int = 10) -> pd.DataFrame:
        """
        Encuentra los N elementos más lejanos (diferentes) a uno dado

        Args:
            asambleista: ID del asambleísta o curul (int o str)
            n: Número de elementos más lejanos a retornar

        Returns:
            DataFrame con los elementos más lejanos y su similitud
        """
        df_similitud = self.calcular_similitudes()

        if asambleista not in df_similitud.index:
            raise ValueError(f"{self.id_column} '{asambleista}' no encontrado")

        # Obtener similitudes para el elemento
        similitudes = df_similitud[asambleista].sort_values(ascending=True)

        # Tomar top N
        top_n = similitudes.head(n)

        # Agregar información de bancada
        resultado = pd.DataFrame({
            self.id_column: top_n.index,
            'Similitud': top_n.values
        })

        resultado = resultado.merge(
            self.info_asambleistas[[self.id_column, 'Bancada']],
            on=self.id_column,
            how='left'
        )

        return resultado

    def aplicar_pca(self, n_components: int = 2) -> pd.DataFrame:
        """
        Aplica PCA para reducir dimensionalidad y visualización

        Args:
            n_components: Número de componentes principales

        Returns:
            DataFrame con coordenadas PCA y metadatos
        """
        print(f"Aplicando PCA con {n_components} componentes...")

        if self.matriz_procesada is None:
            self.preparar_matriz()

        # Aplicar PCA
        pca = PCA(n_components=n_components)
        pca_coords = pca.fit_transform(self.matriz_procesada)

        # Crear DataFrame
        columns = [f'PC{i+1}' for i in range(n_components)]
        df_pca = pd.DataFrame(
            pca_coords,
            index=self.matriz_votaciones.index,
            columns=columns
        )

        # Agregar información (Asambleísta o Curul)
        df_pca = df_pca.reset_index()
        df_pca.rename(columns={'index': self.id_column}, inplace=True)

        # Mergear con campos disponibles (Bancada siempre presente)
        merge_cols = [self.id_column, 'Bancada']
        # Si estamos analizando asambleístas, también incluir Curul si existe
        if self.id_column == 'Asambleísta' and 'Curul' in self.info_asambleistas.columns:
            merge_cols.append('Curul')

        df_pca = df_pca.merge(
            self.info_asambleistas[merge_cols],
            on=self.id_column,
            how='left'
        )

        # Guardar varianza explicada
        self.pca_variance = pca.explained_variance_ratio_

        print(f"Varianza explicada: {sum(self.pca_variance[:n_components]):.2%}")

        self.pca_results = df_pca

        return df_pca

    def clustering_kmeans(self, n_clusters: int = 5) -> pd.DataFrame:
        """
        Aplica K-means clustering

        Args:
            n_clusters: Número de clusters

        Returns:
            DataFrame con asignación de clusters
        """
        print(f"Aplicando K-means con {n_clusters} clusters...")

        if self.matriz_procesada is None:
            self.preparar_matriz()

        # Aplicar K-means
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(self.matriz_procesada)

        # Crear DataFrame
        df_clusters = pd.DataFrame({
            self.id_column: self.matriz_votaciones.index,
            'Cluster': clusters
        })

        # Agregar información
        df_clusters = df_clusters.merge(
            self.info_asambleistas,
            on=self.id_column,
            how='left'
        )

        return df_clusters

    def clustering_jerarquico(self, n_clusters: int = 5) -> Tuple[pd.DataFrame, np.ndarray]:
        """
        Aplica clustering jerárquico

        Args:
            n_clusters: Número de clusters

        Returns:
            Tupla con DataFrame de clusters y matriz de linkage para dendrograma
        """
        print(f"Aplicando clustering jerárquico con {n_clusters} clusters...")

        if self.matriz_procesada is None:
            self.preparar_matriz()

        # Calcular linkage
        linkage_matrix = linkage(self.matriz_procesada, method='ward')

        # Aplicar clustering
        agg_cluster = AgglomerativeClustering(n_clusters=n_clusters, linkage='ward')
        clusters = agg_cluster.fit_predict(self.matriz_procesada)

        # Crear DataFrame
        df_clusters = pd.DataFrame({
            self.id_column: self.matriz_votaciones.index,
            'Cluster': clusters
        })

        # Agregar información
        df_clusters = df_clusters.merge(
            self.info_asambleistas,
            on=self.id_column,
            how='left'
        )

        return df_clusters, linkage_matrix

    def analizar_coherencia_bancadas(self, df_clusters: pd.DataFrame) -> pd.DataFrame:
        """
        Analiza qué tan coherentes son las bancadas con los clusters encontrados
        (¿Los miembros de una bancada tienden a estar en el mismo cluster?)

        Args:
            df_clusters: DataFrame con asignación de clusters

        Returns:
            DataFrame con análisis de coherencia por bancada
        """
        print("Analizando coherencia bancada-cluster...")

        coherencia = []

        for bancada in df_clusters['Bancada'].unique():
            if pd.isna(bancada):
                continue

            # Filtrar por bancada
            df_bancada = df_clusters[df_clusters['Bancada'] == bancada]

            # Contar distribución de clusters
            cluster_counts = df_bancada['Cluster'].value_counts()

            # Cluster mayoritario
            cluster_mayoritario = cluster_counts.idxmax()
            miembros_mayoritario = cluster_counts.max()
            total_miembros = len(df_bancada)

            # Porcentaje de coherencia
            coherencia_pct = (miembros_mayoritario / total_miembros) * 100

            coherencia.append({
                'Bancada': bancada,
                'Total_Miembros': total_miembros,
                'Cluster_Mayoritario': cluster_mayoritario,
                'Miembros_en_Cluster_Mayoritario': miembros_mayoritario,
                'Coherencia_%': round(coherencia_pct, 2)
            })

        df_coherencia = pd.DataFrame(coherencia)
        df_coherencia = df_coherencia.sort_values('Coherencia_%', ascending=False)

        return df_coherencia

    def analisis_completo(self, n_clusters: int = 5) -> Dict:
        """
        Ejecuta un análisis completo de clustering

        Args:
            n_clusters: Número de clusters a usar

        Returns:
            Diccionario con todos los resultados
        """
        # Preparar datos
        self.preparar_matriz()

        # Similitudes
        df_similitud = self.calcular_similitudes()

        # PCA
        df_pca = self.aplicar_pca(n_components=3)

        # K-means
        df_kmeans = self.clustering_kmeans(n_clusters=n_clusters)

        # Jerárquico
        df_jerarquico, linkage_matrix = self.clustering_jerarquico(n_clusters=n_clusters)

        # Coherencia bancadas (usando k-means)
        df_coherencia = self.analizar_coherencia_bancadas(df_kmeans)

        return {
            'similitud': df_similitud,
            'pca': df_pca,
            'kmeans': df_kmeans,
            'jerarquico': df_jerarquico,
            'linkage': linkage_matrix,
            'coherencia_bancadas': df_coherencia,
            'pca_variance': self.pca_variance
        }


def calcular_indice_rice(df_votos: pd.DataFrame, bancada: str, votacion_id: str) -> float:
    """
    Calcula el índice de Rice para medir cohesión en una votación específica

    Índice Rice = |%SI - %NO|
    Varía de 0 (sin cohesión) a 100 (cohesión perfecta)

    Args:
        df_votos: DataFrame con votos individuales
        bancada: Bancada a analizar
        votacion_id: ID de la votación

    Returns:
        Índice de Rice (0-100)
    """
    # Filtrar votos de la bancada en esa votación
    votos = df_votos[
        (df_votos['Bancada'] == bancada) &
        (df_votos['ID_Votacion'] == votacion_id) &
        (df_votos['Voto'].isin(['SI', 'NO']))  # Solo votos efectivos
    ]

    if len(votos) == 0:
        return 0

    # Calcular porcentajes
    total = len(votos)
    pct_si = (votos['Voto'] == 'SI').sum() / total * 100
    pct_no = (votos['Voto'] == 'NO').sum() / total * 100

    # Índice Rice
    rice = abs(pct_si - pct_no)

    return round(rice, 2)
