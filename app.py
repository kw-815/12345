"""
Tablero Interactivo de Análisis de Votaciones
Asamblea Nacional

Dashboard multipágina con análisis avanzados de:
- Disciplina partidaria
- Clustering de asambleístas
- Análisis por categoría temática
- Votaciones individuales

Versión 2.0 - Mejorado con explicaciones detalladas y colores personalizados
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

# Agregar directorio utils al path
sys.path.append(str(Path(__file__).parent))

from utils import (
    VotacionesProcessor,
    ClusteringAnalyzer,
    obtener_resumen_estadistico,
    calcular_disciplina_individual,
    obtener_ranking_disciplina,
    calcular_disciplina_por_curul,
    obtener_ranking_disciplina_curul,
    COLORES_BANCADAS,
    CATEGORIAS_EXPLICACIONES,
    METRICAS_EXPLICACIONES,
    CLUSTERING_EXPLICACIONES
)

# Configuración de la página
st.set_page_config(
    page_title="Tablero Votaciones AN",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
    h1 {
        color: #1f77b4;
        font-weight: 600;
    }
    h2 {
        color: #2c3e50;
        font-weight: 500;
    }
    h3 {
        color: #34495e;
        font-weight: 500;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        background-color: #f0f2f6;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white;
    }
    .explicacion {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
        margin: 10px 0;
    }
    .formula {
        background-color: #f5f5f5;
        padding: 10px;
        border-radius: 5px;
        font-family: 'Courier New', monospace;
        margin: 5px 0;
    }
    </style>
""", unsafe_allow_html=True)


def mostrar_explicacion(titulo, contenido, tipo="info"):
    """Muestra un cuadro de explicación formateado"""
    color = "#e8f4f8" if tipo == "info" else "#fff3cd"
    st.markdown(f"""
    <div class="explicacion" style="background-color: {color};">
        <strong>{titulo}</strong><br>
        {contenido}
    </div>
    """, unsafe_allow_html=True)


def obtener_colores_bancadas(bancadas):
    """Retorna lista de colores en el orden de las bancadas proporcionadas"""
    return [COLORES_BANCADAS.get(b, '#808080') for b in bancadas]


@st.cache_data
def cargar_datos():
    """Carga y procesa los datos (con cache)"""
    processor = VotacionesProcessor('proy-tablero.xlsx')
    datos = processor.procesar_todo()

    # Calcular disciplina individual (deprecated - mantener por compatibilidad)
    disciplina_individual = calcular_disciplina_individual(
        datos['df_principal'],
        datos['df_disciplina']
    )
    datos['df_disciplina_individual'] = disciplina_individual

    # Calcular disciplina por curul (NUEVO - análisis correcto)
    disciplina_curul = calcular_disciplina_por_curul(
        datos['df_principal'],
        datos['df_disciplina']
    )
    datos['df_disciplina_curul'] = disciplina_curul

    return datos


def ejecutar_clustering_curul(matriz_votaciones_curul, info_curules, n_clusters=5):
    """
    Ejecuta análisis de clustering POR CURUL (sin cache para responder a cambios en n_clusters)

    Versión 2.1: Analiza patrones de votación por posición institucional (curul)
    en lugar de por asambleísta individual.

    Nota: No usa cache para permitir cambios dinámicos en el número de clusters.
    """
    analyzer = ClusteringAnalyzer(matriz_votaciones_curul, info_curules)
    resultados = analyzer.analisis_completo(n_clusters=n_clusters)
    return resultados


def main():
    """Función principal del dashboard"""

    # Sidebar - Navegación
    st.sidebar.title("🏛️ Tablero AN")
    st.sidebar.markdown("---")

    # Cargar datos
    with st.spinner("Cargando datos..."):
        try:
            datos = cargar_datos()
            df = datos['df_principal']
            df_votaciones = datos['df_votaciones']
            df_disciplina = datos['df_disciplina']
            info_asambleistas = datos['info_asambleistas']
            matriz_votaciones = datos['matriz_votaciones']
            df_disciplina_individual = datos['df_disciplina_individual']
            df_disciplina_curul = datos['df_disciplina_curul']
            info_curules = datos['info_curules']  # NUEVO V2.1
            matriz_votaciones_curul = datos['matriz_votaciones_curul']  # NUEVO V2.1

            # Resumen estadístico
            resumen = obtener_resumen_estadistico(df)

        except Exception as e:
            st.error(f"Error al cargar datos: {e}")
            st.stop()

    # Menú de navegación
    pagina = st.sidebar.radio(
        "Navegación",
        [
            "📊 Vista General",
            "🎯 Disciplina Partidaria",
            "🔍 Clustering de Asambleístas",
            "📋 Detalle por Curul",
            "📁 Análisis por Temática",
            "🗳️ Votaciones Detalladas"
        ]
    )

    st.sidebar.markdown("---")

    # Información general en sidebar
    with st.sidebar.expander("ℹ️ Información General", expanded=False):
        st.metric("Total Votaciones", f"{resumen['total_votaciones']:,}")
        st.metric("Total Asambleístas", f"{resumen['total_asambleistas']:,}")
        st.metric("Total Sesiones", f"{resumen['total_sesiones']:,}")
        st.metric("Período", f"{resumen['fecha_inicio'].strftime('%d/%m/%Y')} - {resumen['fecha_fin'].strftime('%d/%m/%Y')}")

    # ============================================
    # PÁGINA: VISTA GENERAL
    # ============================================
    if pagina == "📊 Vista General":
        st.title("📊 Vista general - Votaciones Asamblea Nacional")

        st.markdown("""
        Este dashboard analiza **{:,} registros de votaciones** de la Asamblea Nacional,
        abarcando **{} votaciones únicas** realizadas por **{} asambleístas**
        en **{} sesiones**.
        """.format(
            resumen['total_registros'],
            resumen['total_votaciones'],
            resumen['total_asambleistas'],
            resumen['total_sesiones']
        ))

        # KPIs principales
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Votaciones",
                f"{resumen['total_votaciones']:,}",
                help="Número total de mociones votadas en el período analizado"
            )

        with col2:
            st.metric(
                "Total Asambleístas",
                f"{resumen['total_asambleistas']:,}",
                help="Asambleístas que han participado en al menos una votación"
            )

        with col3:
            st.metric(
                "Total Sesiones",
                f"{resumen['total_sesiones']:,}",
                help="Sesiones plenarias realizadas"
            )

        with col4:
            aprobadas = len(df_votaciones[df_votaciones['Resultado'] == 'APROBADO'])
            pct_aprobadas = (aprobadas / len(df_votaciones)) * 100
            st.metric(
                "Mociones Aprobadas",
                f"{pct_aprobadas:.1f}%",
                help=f"{aprobadas} de {len(df_votaciones)} mociones fueron aprobadas"
            )

        st.markdown("---")

        # Explicación de los datos
        with st.expander("ℹ️ ¿Qué información contiene este tablero?"):
            st.markdown("""
            **Fuente de datos:** Registros oficiales de votaciones de la Asamblea Nacional

            **Cada registro incluye:**
            - Información de la votación (sesión, fecha, moción)
            - Voto individual de cada asambleísta (SÍ, NO, ABSTENCIÓN, AUSENTE, BLANCO)
            - Bancada a la que pertenece el asambleísta
            - Resultado final de la votación

            **Análisis realizados:**
            1. **Disciplina Partidaria:** Mide qué tan unificadamente vota cada bancada
            2. **Clustering:** Identifica grupos de asambleístas por patrones de votación
            3. **Clasificación Temática:** Categoriza votaciones automáticamente
            4. **Rankings:** Identifica asambleístas más/menos disciplinados
            """)

        # Gráficos principales
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Distribución de votaciones por bancada")
            st.caption("Total de votos registrados por cada bancada (un asambleísta puede registrar múltiples votos)")

            # Contar votos por bancada
            votos_bancada = df.groupby('Bancada').size().reset_index(name='Total_Votos')
            votos_bancada = votos_bancada.sort_values('Total_Votos', ascending=True)

            fig_bancadas = px.bar(
                votos_bancada,
                x='Total_Votos',
                y='Bancada',
                orientation='h',
                color='Bancada',
                title="Participación por bancada (votos registrados)",
                color_discrete_map=COLORES_BANCADAS
            )
            fig_bancadas.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_bancadas, use_container_width=True)

        with col2:
            st.subheader("Distribución por categoría temática")
            st.caption("Las votaciones se clasifican automáticamente en 10 categorías")

            cat_dist = df_votaciones['Categoría_Temática'].value_counts().reset_index()
            cat_dist.columns = ['Categoría', 'Cantidad']

            fig_categorias = px.pie(
                cat_dist,
                values='Cantidad',
                names='Categoría',
                title="Votaciones por categoría temática",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_categorias.update_traces(textposition='inside', textinfo='percent+label')
            fig_categorias.update_layout(height=400)
            st.plotly_chart(fig_categorias, use_container_width=True)

        # Línea de tiempo
        st.subheader("Evolución de votaciones en el tiempo")
        st.caption("Número de votaciones realizadas por mes")

        votaciones_tiempo = df_votaciones.groupby(
            df_votaciones['Fecha'].dt.to_period('M')
        ).size().reset_index(name='Cantidad')
        votaciones_tiempo['Fecha'] = votaciones_tiempo['Fecha'].dt.to_timestamp()

        fig_tiempo = px.line(
            votaciones_tiempo,
            x='Fecha',
            y='Cantidad',
            title="Votaciones por mes",
            markers=True
        )
        fig_tiempo.update_layout(
            xaxis_title="Mes",
            yaxis_title="Número de Votaciones",
            hovermode='x unified'
        )
        st.plotly_chart(fig_tiempo, use_container_width=True)

        # Tabla de resultados por tipo
        st.subheader("Resultados de votaciones")

        col1, col2 = st.columns(2)

        with col1:
            st.caption("**Resultados de votaciones**")
            resultado_counts = df_votaciones['Resultado'].value_counts().reset_index()
            resultado_counts.columns = ['Resultado', 'Cantidad']
            resultado_counts['Porcentaje'] = (resultado_counts['Cantidad'] / resultado_counts['Cantidad'].sum() * 100).round(2)

            st.dataframe(
                resultado_counts,
                use_container_width=True,
                hide_index=True
            )

        with col2:
            st.caption("**Tipos de voto registrados**")
            voto_counts = df['Voto'].value_counts().reset_index()
            voto_counts.columns = ['Tipo de Voto', 'Cantidad']
            voto_counts['Porcentaje'] = (voto_counts['Cantidad'] / voto_counts['Cantidad'].sum() * 100).round(2)

            st.dataframe(
                voto_counts,
                use_container_width=True,
                hide_index=True
            )

    # ============================================
    # PÁGINA: DISCIPLINA PARTIDARIA
    # ============================================
    elif pagina == "🎯 Disciplina Partidaria":
        st.title("🎯 Análisis de disciplina partidaria")

        # Explicación del índice
        with st.expander("📖 ¿Qué es el Índice de Disciplina Partidaria?", expanded=True):
            metrica = METRICAS_EXPLICACIONES['indice_disciplina']

            st.markdown(f"### {metrica['nombre']}")
            st.markdown(f"**¿Qué mide?** {metrica['que_mide']}")

            st.markdown("**Fórmula de cálculo:**")
            st.code(metrica['formula'], language='text')

            st.markdown(f"**Ejemplo:** {metrica['ejemplo']}")

            st.markdown("**Interpretación de los valores:**")
            for rango, significado in metrica['interpretacion'].items():
                st.markdown(f"- **{rango}:** {significado}")

        st.markdown("---")

        # Calcular disciplina promedio por bancada
        disciplina_promedio = df_disciplina.groupby('Bancada').agg({
            'Índice_Disciplina': 'mean',
            'Total_Miembros': 'mean'
        }).reset_index()
        disciplina_promedio = disciplina_promedio.sort_values('Índice_Disciplina', ascending=False)

        # Métricas de disciplina
        st.subheader("Índice de disciplina promedio por bancada")

        cols = st.columns(len(disciplina_promedio))
        for i, (idx, row) in enumerate(disciplina_promedio.iterrows()):
            with cols[i]:
                # Determinar categoría de cohesión
                disc = row['Índice_Disciplina']
                if disc >= 70:
                    nivel = "Alta"
                    delta_color = "normal"
                elif disc >= 50:
                    nivel = "Moderada"
                    delta_color = "off"
                else:
                    nivel = "Baja"
                    delta_color = "inverse"

                st.metric(
                    row['Bancada'],
                    f"{disc:.1f}%",
                    delta=f"Cohesión {nivel}",
                    help=f"Promedio de {int(row['Total_Miembros'])} miembros"
                )

        st.markdown("---")

        # Rankings por curul
        st.subheader("Rankings de disciplina por curul")

        with st.expander("ℹ️ ¿Por qué analizamos por curul y no por asambleísta?", expanded=True):
            st.markdown("""
            ### Análisis por Curul vs Por Asambleísta

            **Problema del análisis por asambleísta:**
            En la Asamblea Nacional, una misma curul puede ser ocupada por diferentes asambleístas:
            - **Asambleísta principal**
            - **Asambleístas alternos/suplentes** (puede haber hasta 2-3 alternos)

            En nuestros datos, **126 de 151 curules (83%)** tienen más de un asambleísta votando.
            Algunas curules tienen hasta **4 asambleístas diferentes**.

            **¿Por qué esto es importante?**
            - Si calculamos disciplina por persona, mezclamos votos de diferentes personas
            - Una curul puede tener alta disciplina aunque cambien las personas
            - El análisis por curul refleja la **posición institucional**, no la persona

            **Solución: Análisis por Curul**
            - Analizamos cada curul como unidad de votación
            - Todos los votos emitidos desde una curul se consideran juntos
            - Mostramos quiénes han votado en cada curul
            - Resultado más preciso y representativo

            **Método de cálculo:**
            1. Para cada curul, se toman TODOS los votos emitidos desde esa curul
            2. Se identifica si cada voto coincidió con la mayoría de su bancada
            3. Índice = (Votos con mayoría / Total votos efectivos) × 100

            **Ejemplo:**
            - Curul 95 (RC): Han votado 2 asambleístas
            - Total votos efectivos: 235
            - Votos con mayoría de bancada: 205
            - Disciplina de la curul: 205/235 × 100 = 87.2%
            """)

        # Mostrar estadísticas de curules
        total_curules = len(df_disciplina_curul)
        curules_multiples = (df_disciplina_curul['Num_Asambleístas'] > 1).sum()
        promedio_asam = df_disciplina_curul['Num_Asambleístas'].mean()

        col_stat1, col_stat2, col_stat3 = st.columns(3)
        with col_stat1:
            st.metric("Total Curules", total_curules)
        with col_stat2:
            st.metric("Curules con Múltiples Asambleístas",
                     f"{curules_multiples} ({curules_multiples/total_curules*100:.0f}%)")
        with col_stat3:
            st.metric("Promedio Asambleístas/Curul", f"{promedio_asam:.1f}")

        # Selector de bancada para rankings
        bancadas_lista = ['Todas'] + sorted(df_disciplina_curul['Bancada'].unique())
        bancada_sel_ranking = st.selectbox(
            "Seleccione una bancada para ver sus rankings:",
            bancadas_lista
        )

        # Obtener rankings
        mas_disc, menos_disc = obtener_ranking_disciplina_curul(
            df_disciplina_curul,
            bancada=bancada_sel_ranking if bancada_sel_ranking != 'Todas' else None,
            top_n=5
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🏆 Top 5 curules más disciplinadas")
            st.caption("Curules que más siguen la línea de su bancada")

            # Formatear para mostrar - Tabla principal
            mas_disc_display = mas_disc[['Curul', 'Bancada', 'Índice_Disciplina_Curul', 'Votos_Total']].copy()
            mas_disc_display.columns = ['Curul', 'Bancada', 'Disciplina %', 'Votos']
            mas_disc_display = mas_disc_display.reset_index(drop=True)
            mas_disc_display.index = mas_disc_display.index + 1

            st.dataframe(
                mas_disc_display,
                use_container_width=True
            )

            # Mostrar asambleístas por curul
            st.caption("**Asambleístas que han votado:**")
            for idx, row in mas_disc.iterrows():
                with st.expander(f"Curul {row['Curul']} ({row['Num_Asambleístas']} asambleísta/s)"):
                    st.write(row['Asambleístas'])

        with col2:
            st.markdown("### ⚠️ Top 5 curules menos disciplinadas")
            st.caption("Curules que más votan diferente a su bancada")

            # Formatear para mostrar - Tabla principal
            menos_disc_display = menos_disc[['Curul', 'Bancada', 'Índice_Disciplina_Curul', 'Votos_Total']].copy()
            menos_disc_display.columns = ['Curul', 'Bancada', 'Disciplina %', 'Votos']
            menos_disc_display = menos_disc_display.reset_index(drop=True)
            menos_disc_display.index = menos_disc_display.index + 1

            st.dataframe(
                menos_disc_display,
                use_container_width=True
            )

            # Mostrar asambleístas por curul
            st.caption("**Asambleístas que han votado:**")
            for idx, row in menos_disc.iterrows():
                with st.expander(f"Curul {row['Curul']} ({row['Num_Asambleístas']} asambleísta/s)"):
                    st.write(row['Asambleístas'])

        st.markdown("---")

        # Gráficos
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Comparación entre bancadas")

            fig_disc_bar = px.bar(
                disciplina_promedio,
                x='Bancada',
                y='Índice_Disciplina',
                color='Bancada',
                title="Disciplina partidaria promedio",
                color_discrete_map=COLORES_BANCADAS
            )
            fig_disc_bar.update_layout(showlegend=False, yaxis_title="Índice de Disciplina (%)")
            fig_disc_bar.add_hline(y=70, line_dash="dash", line_color="green",
                                    annotation_text="Cohesión Alta (70%)")
            fig_disc_bar.add_hline(y=50, line_dash="dash", line_color="orange",
                                    annotation_text="Cohesión Moderada (50%)")
            st.plotly_chart(fig_disc_bar, use_container_width=True)

        with col2:
            st.subheader("Distribución de disciplina")
            st.caption("Cómo varía la disciplina en diferentes votaciones")

            fig_box = px.box(
                df_disciplina,
                x='Bancada',
                y='Índice_Disciplina',
                color='Bancada',
                title="Distribución de disciplina por votación",
                color_discrete_map=COLORES_BANCADAS
            )
            fig_box.update_layout(showlegend=False, yaxis_title="Índice de Disciplina (%)")
            st.plotly_chart(fig_box, use_container_width=True)

        # Análisis por categoría temática
        st.subheader("Disciplina partidaria por categoría temática")
        st.caption("¿En qué temas las bancadas votan más unificadamente?")

        # Merge con votaciones para obtener categoría
        df_disc_cat = df_disciplina.merge(
            df_votaciones[['Sesión', 'Número_Punto', 'Categoría_Temática']],
            on=['Sesión', 'Número_Punto'],
            how='left'
        )

        disciplina_categoria = df_disc_cat.groupby(['Bancada', 'Categoría_Temática']).agg({
            'Índice_Disciplina': 'mean'
        }).reset_index()

        # Crear matriz pivote para el heatmap
        pivot_disc = disciplina_categoria.pivot(
            index='Bancada',
            columns='Categoría_Temática',
            values='Índice_Disciplina'
        )

        # Reordenar filas según el orden de colores
        bancadas_ordenadas = [b for b in disciplina_promedio['Bancada'] if b in pivot_disc.index]
        pivot_disc = pivot_disc.loc[bancadas_ordenadas]

        fig_heatmap = px.imshow(
            pivot_disc,
            labels=dict(x="Categoría Temática", y="Bancada", color="Disciplina %"),
            x=pivot_disc.columns,
            y=pivot_disc.index,
            color_continuous_scale='RdYlGn',
            aspect="auto",
            title="Mapa de calor: disciplina por bancada y categoría"
        )
        fig_heatmap.update_xaxes(tickangle=45)
        fig_heatmap.update_layout(height=500)
        st.plotly_chart(fig_heatmap, use_container_width=True)

        # Tabla detallada
        st.subheader("Detalle de disciplina por bancada y categoría")

        bancada_seleccionada = st.selectbox(
            "Seleccione una bancada:",
            options=sorted(disciplina_categoria['Bancada'].unique())
        )

        df_detalle = disciplina_categoria[disciplina_categoria['Bancada'] == bancada_seleccionada].copy()
        df_detalle = df_detalle.sort_values('Índice_Disciplina', ascending=False)
        df_detalle['Índice_Disciplina'] = df_detalle['Índice_Disciplina'].round(2)

        st.dataframe(
            df_detalle[['Categoría_Temática', 'Índice_Disciplina']],
            use_container_width=True,
            hide_index=True
        )

    # ============================================
    # PÁGINA: CLUSTERING
    # ============================================
    elif pagina == "🔍 Clustering de Asambleístas":
        st.title("🔍 Clustering por Curul (V2.1)")

        # Nota metodológica V2.1
        st.info("""
        **Versión 2.1**: El clustering ahora se realiza por **curul** (posición institucional)
        en lugar de por asambleísta individual. Esto refleja el comportamiento institucional
        de cada posición, independientemente de quién la ocupe.
        """)

        # Explicación general del clustering
        with st.expander("📖 ¿Qué es el Clustering y para qué sirve?", expanded=True):
            st.markdown("""
            ### ¿Qué es el Clustering por Curul?

            El **clustering** (agrupamiento) es una técnica de análisis de datos que identifica
            **grupos de curules que votan de forma similar**, independientemente de su bancada oficial.

            **Análisis por Curul (V2.1):**
            - Cada punto representa una **curul** (posición institucional)
            - Se agregan todos los votos emitidos desde esa curul (principales + alternos)
            - Refleja el comportamiento institucional, no personal
            - Al pasar el mouse se muestran los asambleístas que han votado en esa curul

            **¿Por qué es útil?**
            - Revela **coaliciones informales** que no son evidentes en las bancadas oficiales
            - Identifica curules que votan diferente a su bancada
            - Muestra la **verdadera estructura de votación** del pleno
            - Permite predecir alianzas en votaciones futuras

            **Ejemplo:**
            Si el clustering muestra que algunas curules de la bancada A y la bancada B
            están en el mismo grupo, significa que votan de forma muy similar, revelando una
            posible coalición informal.
            """)

        # Parámetros
        col1, col2 = st.columns([1, 3])

        with col1:
            n_clusters = st.slider(
                "Número de clusters:",
                min_value=3,
                max_value=10,
                value=5,
                help="Número de grupos a identificar. Más clusters = análisis más detallado"
            )

            st.info(f"""
            **Sugerencias:**
            - 3-4: Visión macro (oficialismo/oposición)
            - 5-6: Identificar sub-grupos
            - 7-10: Análisis muy detallado
            """)

        # Ejecutar clustering POR CURUL (V2.1)
        # Nota: Se recalcula cada vez que cambia n_clusters
        with st.spinner(f"Ejecutando análisis de clustering por curul (k={n_clusters})..."):
            # Crear nueva instancia del analyzer para evitar estado previo
            from utils.clustering_analysis import ClusteringAnalyzer
            analyzer_curul = ClusteringAnalyzer(matriz_votaciones_curul, info_curules)
            resultados_clustering = analyzer_curul.analisis_completo(n_clusters=n_clusters)

        df_pca = resultados_clustering['pca']
        df_kmeans = resultados_clustering['kmeans']
        df_coherencia = resultados_clustering['coherencia_bancadas']
        pca_variance = resultados_clustering['pca_variance']

        # Explicación de PCA
        with st.expander("🔬 ¿Qué es PCA y cómo interpretar el gráfico?"):
            explicacion_pca = CLUSTERING_EXPLICACIONES['pca']

            st.markdown(f"### {explicacion_pca['nombre']}")
            st.markdown(f"**¿Qué es?** {explicacion_pca['que_es']}")

            st.markdown("**¿Cómo funciona?**")
            for paso in explicacion_pca['como_funciona']:
                st.markdown(f"- {paso}")

            st.markdown("**¿Cómo interpretar el gráfico?**")
            for concepto, significado in explicacion_pca['interpretacion_grafico'].items():
                st.markdown(f"- **{concepto}:** {significado}")

            st.warning(f"**Limitación:** {explicacion_pca['limitaciones']}")

        # Visualización PCA 2D
        st.subheader("Visualización de curules en espacio 2D (PCA)")

        st.markdown(f"""
        **Varianza explicada:** PC1: {pca_variance[0]:.1%}, PC2: {pca_variance[1]:.1%}
        (Total: {sum(pca_variance[:2]):.1%} de la información original se conserva en esta visualización)
        """)

        # Selector de color
        color_by = st.radio(
            "Colorear por:",
            ["Bancada Original", "Cluster Identificado"],
            horizontal=True,
            key=f"color_by_k{n_clusters}",
            help="Bancada Original: colores oficiales. Cluster: grupos identificados por votación"
        )

        # Merge PCA con info de curules para el hover
        df_pca_plot = df_pca.merge(
            info_curules[['Curul', 'Asambleístas', 'Num_Asambleístas']],
            left_on='Curul',
            right_on='Curul',
            how='left'
        )

        if color_by == "Bancada Original":
            color_col = 'Bancada'
            color_map = COLORES_BANCADAS
        else:
            # Merge con clusters
            df_pca_plot = df_pca_plot.merge(
                df_kmeans[['Curul', 'Cluster']],
                on='Curul',
                how='left'
            )
            df_pca_plot['Cluster'] = df_pca_plot['Cluster'].astype(str)
            df_pca_plot['Cluster'] = 'Grupo ' + df_pca_plot['Cluster']
            color_col = 'Cluster'
            color_map = None

        # Crear hover personalizado mostrando curul y asambleístas
        df_pca_plot['Curul_Label'] = 'Curul ' + df_pca_plot['Curul'].astype(str)

        fig_pca = px.scatter(
            df_pca_plot,
            x='PC1',
            y='PC2',
            color=color_col,
            hover_data={
                'Curul_Label': True,
                'Bancada': True,
                'Num_Asambleístas': ':.0f',
                'Asambleístas': True,
                'PC1': False,
                'PC2': False
            },
            title="Curules en espacio de componentes principales (hover para ver asambleístas)",
            color_discrete_map=color_map,
            opacity=0.7
        )
        fig_pca.update_traces(marker=dict(size=10))
        fig_pca.update_layout(
            height=700,
            legend=dict(
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02
            )
        )
        # Usar key única basada en n_clusters para forzar re-render
        st.plotly_chart(fig_pca, use_container_width=True, key=f"pca_plot_k{n_clusters}")

        st.caption("""
        **Interpretación del gráfico (V2.1 - Por Curul):**
        - Cada punto representa una **curul** (posición institucional)
        - **Pase el mouse** sobre un punto para ver qué asambleístas han votado en esa curul
        - Puntos cercanos = patrones de votación similares
        - Puntos lejanos = patrones de votación opuestos
        - Grupos de puntos = coaliciones o bloques de votación
        """)

        # Coherencia bancadas
        st.subheader("Coherencia entre bancadas y clusters")

        with st.expander("ℹ️ ¿Qué significa la coherencia bancada-cluster?"):
            metrica = METRICAS_EXPLICACIONES['coherencia_bancada']

            st.markdown(f"**¿Qué mide?** {metrica['que_mide']}")

            st.markdown("**Fórmula:**")
            st.code(metrica['formula'], language='text')

            st.markdown(f"**Ejemplo:** {metrica['ejemplo']}")

            st.markdown("**Interpretación:**")
            for rango, significado in metrica['interpretacion'].items():
                st.markdown(f"- **{rango}:** {significado}")

        st.markdown("""
        Esta tabla muestra qué tan bien se alinean las bancadas oficiales con los clusters identificados
        por patrones de votación.

        - **Alta coherencia (>70%):** La bancada vota como bloque unificado
        - **Baja coherencia (<50%):** Existen subgrupos importantes dentro de la bancada
        """)

        st.info("""
        **Nota sobre Independientes:** Los asambleístas/curules clasificados como "Independiente"
        no conforman una bancada política formal. Por lo tanto, su métrica de coherencia no refleja
        disciplina partidaria sino la coincidencia en patrones de votación entre curules que comparten
        esta clasificación. Una alta coherencia entre independientes indicaría que, a pesar de no estar
        formalmente organizados, votan de manera similar.
        """)

        # Agregar columna de interpretación
        df_coherencia_display = df_coherencia.copy()

        def interpretar_coherencia(valor):
            if valor >= 80:
                return "Muy coherente"
            elif valor >= 60:
                return "Coherente"
            elif valor >= 40:
                return "Moderadamente coherente"
            else:
                return "Poco coherente"

        df_coherencia_display['Interpretación'] = df_coherencia_display['Coherencia_%'].apply(interpretar_coherencia)

        st.dataframe(
            df_coherencia_display,
            use_container_width=True,
            hide_index=True
        )

        # Análisis de similitudes POR CURUL
        st.subheader("Análisis de similitudes entre curules (V2.1)")

        with st.expander("🔬 ¿Cómo funciona el análisis de similitud por curul?"):
            explicacion_sim = CLUSTERING_EXPLICACIONES['similitud']

            st.markdown(f"### {explicacion_sim['nombre']} (Adaptado a Curules)")
            st.markdown(f"**¿Qué es?** {explicacion_sim['que_es'].replace('asambleístas', 'curules')}")

            st.markdown("""
            **Análisis por Curul (V2.1):**
            - Compara patrones de votación entre **curules** (posiciones institucionales)
            - Identifica qué curules votan de forma similar o diferente
            - Refleja coaliciones institucionales, no personales
            - Útil para identificar curules que consistentemente votan juntas o en oposición
            """)

            st.markdown("**¿Cómo funciona?**")
            for paso in explicacion_sim['como_funciona']:
                st.markdown(f"- {paso.replace('asambleístas', 'curules')}")

            st.markdown("**Interpretación:**")
            for concepto, significado in explicacion_sim['interpretacion'].items():
                st.markdown(f"- **{concepto}:** {significado}")

            st.markdown(f"**Uso práctico:** {explicacion_sim['uso'].replace('asambleístas', 'curules')}")

        # Crear opciones para el selector con info de curul
        opciones_curul = []
        for _, row in info_curules.iterrows():
            label = f"Curul {row['Curul']} ({row['Bancada']}) - {row['Num_Asambleístas']} asambleísta(s)"
            opciones_curul.append((label, row['Curul']))

        opciones_curul_sorted = sorted(opciones_curul, key=lambda x: x[1])

        curul_seleccionada_label = st.selectbox(
            "Seleccione una curul para analizar:",
            options=[label for label, _ in opciones_curul_sorted],
            key=f"curul_selector_k{n_clusters}"
        )

        # Extraer el número de curul seleccionado
        curul_seleccionada = int(curul_seleccionada_label.split(' ')[1].split(' ')[0])

        # Mostrar asambleístas de la curul seleccionada
        curul_info = info_curules[info_curules['Curul'] == curul_seleccionada].iloc[0]
        st.info(f"**Asambleístas en Curul {curul_seleccionada}:** {curul_info['Asambleístas']}")

        col1, col2 = st.columns(2)

        from utils.clustering_analysis import ClusteringAnalyzer
        analyzer_curul = ClusteringAnalyzer(matriz_votaciones_curul, info_curules)

        with col1:
            st.markdown("**🤝 Curules Más Cercanas (Votan Similar)**")
            st.caption("Estas curules votan de forma muy similar - posibles coaliciones")

            cercanos = analyzer_curul.encontrar_mas_cercanos(curul_seleccionada, n=10)
            cercanos_display = cercanos.merge(
                info_curules[['Curul', 'Asambleístas']],
                left_on='Curul',
                right_on='Curul',
                how='left'
            )
            cercanos_display['Similitud'] = (cercanos_display['Similitud'] * 100).round(2)
            cercanos_display = cercanos_display[['Curul', 'Similitud', 'Bancada', 'Asambleístas']]
            cercanos_display.columns = ['Curul', 'Similitud %', 'Bancada', 'Asambleístas']
            st.dataframe(cercanos_display, use_container_width=True, hide_index=True)

        with col2:
            st.markdown("**↔️ Curules Más Lejanas (Votan Diferente)**")
            st.caption("Estas curules tienen posiciones opuestas - rara vez coinciden")

            lejanos = analyzer_curul.encontrar_mas_lejanos(curul_seleccionada, n=10)
            lejanos_display = lejanos.merge(
                info_curules[['Curul', 'Asambleístas']],
                left_on='Curul',
                right_on='Curul',
                how='left'
            )
            lejanos_display['Similitud'] = (lejanos_display['Similitud'] * 100).round(2)
            lejanos_display = lejanos_display[['Curul', 'Similitud', 'Bancada', 'Asambleístas']]
            lejanos_display.columns = ['Curul', 'Similitud %', 'Bancada', 'Asambleístas']
            st.dataframe(lejanos_display, use_container_width=True, hide_index=True)

        # Explicación de K-means
        with st.expander("📊 ¿Cómo funciona el algoritmo K-means?"):
            explicacion_kmeans = CLUSTERING_EXPLICACIONES['kmeans']

            st.markdown(f"### {explicacion_kmeans['nombre']}")
            st.markdown(f"**¿Qué es?** {explicacion_kmeans['que_es']}")

            st.markdown("**¿Cómo funciona?**")
            for paso in explicacion_kmeans['como_funciona']:
                st.markdown(f"- {paso}")

            st.info(f"**Importante:** {explicacion_kmeans['interpretacion']}")
            st.markdown(f"**Uso:** {explicacion_kmeans['uso']}")

    # ============================================
    # PÁGINA: DETALLE POR CURUL
    # ============================================
    elif pagina == "📋 Detalle por Curul":
        st.title("📋 Detalle de asambleístas por curul")

        st.info("""
        **Versión 2.1**: Este módulo muestra el detalle de participación de asambleístas
        en cada curul. Recuerde que el 83% de las curules tienen múltiples asambleístas
        (principales y alternos) votando en diferentes momentos.
        """)

        # Calcular detalle
        with st.spinner("Calculando detalle de participación..."):
            from utils import obtener_detalle_asambleistas_por_curul
            df_detalle = obtener_detalle_asambleistas_por_curul(df)

        # Filtros
        col1, col2 = st.columns(2)

        with col1:
            bancada_filtro = st.selectbox(
                "Filtrar por Bancada:",
                ["Todas"] + sorted(df_detalle['Bancada'].unique().tolist()),
                help="Seleccione una bancada para filtrar las curules"
            )

        with col2:
            curul_filtro = st.selectbox(
                "Filtrar por Curul:",
                ["Todas"] + sorted(df_detalle['Curul'].unique().tolist()),
                help="Seleccione una curul específica"
            )

        # Aplicar filtros
        df_filtrado = df_detalle.copy()
        if bancada_filtro != "Todas":
            df_filtrado = df_filtrado[df_filtrado['Bancada'] == bancada_filtro]
        if curul_filtro != "Todas":
            df_filtrado = df_filtrado[df_filtrado['Curul'] == curul_filtro]

        # Mostrar estadísticas
        st.markdown("### Estadísticas generales")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_curules = df_detalle['Curul'].nunique()
            st.metric("Total Curules", total_curules)

        with col2:
            curules_multiples = df_detalle.groupby('Curul').size()
            curules_con_multiples = (curules_multiples > 1).sum()
            st.metric("Curules con Múltiples Asambleístas",
                     f"{curules_con_multiples} ({curules_con_multiples/total_curules*100:.1f}%)")

        with col3:
            total_asambleistas = df_detalle['Asambleísta'].nunique()
            st.metric("Total Asambleístas", total_asambleistas)

        with col4:
            promedio_por_curul = df_detalle.groupby('Curul')['Asambleísta'].count().mean()
            st.metric("Promedio Asambleístas/Curul", f"{promedio_por_curul:.2f}")

        st.markdown("---")

        # Tabla de detalle
        st.markdown("### Detalle de participación")

        st.info("""
        **Importante:** El porcentaje de participación se calcula respecto al **total de votos
        emitidos desde cada curul**, no del período completo. Esto significa que los porcentajes
        de todos los asambleístas de una misma curul suman 100%, reflejando cómo se distribuye
        la participación entre principal y alternos.
        """)

        st.markdown(f"""
        Mostrando **{len(df_filtrado)}** registros de participación.
        Cada fila representa un asambleísta que ha votado en una curul específica.
        """)

        # Configurar el dataframe para mostrar
        df_display = df_filtrado.copy()
        df_display = df_display.sort_values(
            ['Curul', 'Porcentaje_Participacion'],
            ascending=[True, False]
        )

        # Renombrar columnas para mejor presentación
        df_display = df_display.rename(columns={
            'Num_Votaciones': 'Votaciones',
            'Porcentaje_Participacion': 'Participación (%)',
            'Total_Votos_Curul': 'Votos Curul',
            'Total_Votaciones_Periodo': 'Votaciones Período'
        })

        # Mostrar tabla con formato
        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Curul": st.column_config.NumberColumn("Curul", format="%d"),
                "Votaciones": st.column_config.NumberColumn("Votaciones", format="%d"),
                "Participación (%)": st.column_config.NumberColumn("Participación (%)", format="%.2f%%"),
                "Votos Curul": st.column_config.NumberColumn("Votos Curul", format="%d", help="Total de votos emitidos desde esta curul"),
                "Votaciones Período": st.column_config.NumberColumn("Votaciones Período", format="%d", help="Total de votaciones en el período analizado")
            }
        )

        # Explicación adicional
        with st.expander("📖 ¿Cómo interpretar esta tabla?"):
            st.markdown("""
            ### Interpretación de los datos

            **Columnas:**
            - **Curul**: Número de la curul (posición institucional)
            - **Bancada**: Bancada política a la que pertenece la curul
            - **Asambleísta**: Nombre del asambleísta que ha votado en esa curul
            - **Votaciones**: Número de votaciones en las que este asambleísta participó desde esta curul
            - **Participación (%)**: Porcentaje respecto al total de votos de **esa curul** (no del período completo)
            - **Votos Curul**: Total de votos emitidos desde esa curul específica
            - **Votaciones Período**: Total de votaciones del período analizado (235)

            **Cálculo del porcentaje:**
            El porcentaje se calcula como: `(Votaciones del asambleísta / Total votos de la curul) × 100`

            Esto significa que **los porcentajes de todos los asambleístas de una misma curul suman 100%**.

            **Ejemplos de interpretación:**

            **Caso 1: Curul con un solo asambleísta al 100%**
            - Solo un asambleísta (principal) ha votado en esa curul
            - Alta estabilidad en la representación

            **Caso 2: Curul con múltiples asambleístas (ej: 60% y 40%)**
            - El asambleísta con 60% es típicamente el principal
            - El asambleísta con 40% es el alterno/suplente
            - La distribución muestra cuándo actuó cada uno

            **Uso práctico:**
            - Identificar curules con alta rotación de asambleístas
            - Verificar la distribución de participación entre principales y alternos
            - Analizar la estabilidad institucional por curul
            """)

        # Visualización de curules con más asambleístas
        st.markdown("---")
        st.markdown("### Curules con mayor número de asambleístas")

        curules_por_num_asam = df_detalle.groupby('Curul').agg({
            'Asambleísta': 'count',
            'Bancada': 'first'
        }).reset_index()
        curules_por_num_asam.columns = ['Curul', 'Num_Asambleístas', 'Bancada']
        curules_por_num_asam = curules_por_num_asam.sort_values('Num_Asambleístas', ascending=False)

        top_curules = curules_por_num_asam.head(10)

        fig_top = px.bar(
            top_curules,
            x='Curul',
            y='Num_Asambleístas',
            color='Bancada',
            color_discrete_map=COLORES_BANCADAS,
            title="Top 10 curules con más asambleístas",
            labels={'Num_Asambleístas': 'Número de Asambleístas', 'Curul': 'Curul'}
        )
        fig_top.update_layout(height=400)
        st.plotly_chart(fig_top, use_container_width=True)

    # ============================================
    # PÁGINA: ANÁLISIS POR TEMÁTICA
    # ============================================
    elif pagina == "📁 Análisis por Temática":
        st.title("📁 Análisis por categoría temática")

        with st.expander("📖 ¿Cómo se clasifican las votaciones?", expanded=False):
            st.markdown("""
            Las votaciones se clasifican **automáticamente** en 10 categorías usando análisis de texto
            de las mociones. El sistema busca palabras clave en cada moción y la asigna a la categoría más relevante.

            A continuación se muestran las 10 categorías con sus descripciones.
            """)

        # Mostrar categorías fuera del expander para evitar anidamiento
        st.markdown("### Categorías temáticas")

        for categoria, info in CATEGORIAS_EXPLICACIONES.items():
            with st.expander(f"**{categoria}**"):
                st.markdown(f"**Descripción:** {info['descripcion']}")
                st.markdown("**Ejemplos de votaciones incluidas:**")
                for ejemplo in info['ejemplos']:
                    st.markdown(f"- {ejemplo}")
                st.info(f"**Importancia:** {info['importancia']}")

        st.markdown("---")

        # Selector de categoría
        categorias = sorted(df_votaciones['Categoría_Temática'].unique())
        categoria_sel = st.selectbox("Seleccione una categoría:", categorias)

        # Mostrar info de la categoría seleccionada
        if categoria_sel in CATEGORIAS_EXPLICACIONES:
            info_cat = CATEGORIAS_EXPLICACIONES[categoria_sel]
            st.info(f"**{categoria_sel}:** {info_cat['descripcion']}")

        # Filtrar por categoría
        df_cat = df_votaciones[df_votaciones['Categoría_Temática'] == categoria_sel]
        df_votos_cat = df[df['Categoría_Temática'] == categoria_sel]

        # Métricas
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Votaciones", f"{len(df_cat):,}")

        with col2:
            aprobadas = len(df_cat[df_cat['Resultado'] == 'APROBADO'])
            pct_aprobadas = (aprobadas / len(df_cat) * 100) if len(df_cat) > 0 else 0
            st.metric("% Aprobadas", f"{pct_aprobadas:.1f}%")

        with col3:
            rechazadas = len(df_cat[df_cat['Resultado'] == 'RECHAZADO'])
            pct_rechazadas = (rechazadas / len(df_cat) * 100) if len(df_cat) > 0 else 0
            st.metric("% Rechazadas", f"{pct_rechazadas:.1f}%")

        with col4:
            promedio_si = df_cat['Total_SI'].mean()
            st.metric("Promedio Votos SÍ", f"{promedio_si:.0f}")

        st.markdown("---")

        # Gráficos
        col1, col2 = st.columns(2)

        with col1:
            # Resultados
            resultado_counts = df_cat['Resultado'].value_counts().reset_index()
            resultado_counts.columns = ['Resultado', 'Cantidad']

            fig_resultados = px.pie(
                resultado_counts,
                values='Cantidad',
                names='Resultado',
                title=f"Resultados en {categoria_sel}",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            st.plotly_chart(fig_resultados, use_container_width=True)

        with col2:
            # Participación por bancada
            votos_bancada_cat = df_votos_cat.groupby(['Bancada', 'Voto']).size().unstack(fill_value=0)
            votos_bancada_cat = votos_bancada_cat.reset_index()

            # Asegurar que las columnas existan
            for col in ['SI', 'NO', 'ABSTENCION']:
                if col not in votos_bancada_cat.columns:
                    votos_bancada_cat[col] = 0

            fig_bancada = px.bar(
                votos_bancada_cat,
                x='Bancada',
                y=['SI', 'NO', 'ABSTENCION'],
                title=f"Votación por Bancada en {categoria_sel}",
                barmode='stack',
                color_discrete_sequence=['#2ecc71', '#e74c3c', '#95a5a6']
            )
            st.plotly_chart(fig_bancada, use_container_width=True)

        # Votaciones más controversiales
        st.subheader("Votaciones más controversiales")
        st.caption("Votaciones con menor diferencia entre votos SÍ y NO (mayor división)")

        df_cat['Margen'] = abs(df_cat['Total_SI'] - df_cat['Total_NO'])
        df_controversiales = df_cat.nsmallest(10, 'Margen')[
            ['Fecha', 'Moción', 'Total_SI', 'Total_NO', 'Resultado', 'Margen']
        ]

        st.dataframe(
            df_controversiales,
            use_container_width=True,
            hide_index=True
        )

    # ============================================
    # PÁGINA: VOTACIONES DETALLADAS
    # ============================================
    elif pagina == "🗳️ Votaciones Detalladas":
        st.title("🗳️ Explorador de votaciones detalladas")

        st.markdown("""
        Explore votaciones específicas usando los filtros a continuación.
        Puede filtrar por categoría, resultado y rango de fechas.
        """)

        # Filtros
        col1, col2, col3 = st.columns(3)

        with col1:
            categorias_filtro = ['Todas'] + sorted(df_votaciones['Categoría_Temática'].unique())
            categoria_filtro = st.selectbox("Categoría:", categorias_filtro)

        with col2:
            resultados_filtro = ['Todos'] + sorted(df_votaciones['Resultado'].unique())
            resultado_filtro = st.selectbox("Resultado:", resultados_filtro)

        with col3:
            fecha_min = df_votaciones['Fecha'].min()
            fecha_max = df_votaciones['Fecha'].max()
            fecha_filtro = st.date_input(
                "Rango de fechas:",
                value=(fecha_min, fecha_max),
                min_value=fecha_min,
                max_value=fecha_max
            )

        # Aplicar filtros
        df_filtrado = df_votaciones.copy()

        if categoria_filtro != 'Todas':
            df_filtrado = df_filtrado[df_filtrado['Categoría_Temática'] == categoria_filtro]

        if resultado_filtro != 'Todos':
            df_filtrado = df_filtrado[df_filtrado['Resultado'] == resultado_filtro]

        if len(fecha_filtro) == 2:
            df_filtrado = df_filtrado[
                (df_filtrado['Fecha'] >= pd.Timestamp(fecha_filtro[0])) &
                (df_filtrado['Fecha'] <= pd.Timestamp(fecha_filtro[1]))
            ]

        st.markdown(f"**{len(df_filtrado):,} votaciones encontradas**")

        # Tabla de votaciones
        df_display = df_filtrado[[
            'Fecha', 'Sesión', 'Categoría_Temática', 'Moción',
            'Total_SI', 'Total_NO', 'Total_Abstención', 'Resultado'
        ]].copy()

        df_display = df_display.sort_values('Fecha', ascending=False)

        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            height=400
        )

        # Detalle de votación específica
        st.subheader("Detalle de votación")

        # Crear identificador para mostrar
        df_filtrado['Display'] = (
            df_filtrado['Fecha'].dt.strftime('%Y-%m-%d') + ' - ' +
            df_filtrado['Moción'].str[:100]
        )

        votacion_sel = st.selectbox(
            "Seleccione una votación para ver detalle:",
            options=df_filtrado['Display'].values,
            key='votacion_detail'
        )

        if votacion_sel:
            # Obtener la votación seleccionada
            idx_sel = df_filtrado[df_filtrado['Display'] == votacion_sel].index[0]
            vot_sel = df_filtrado.loc[idx_sel]

            # Mostrar información
            col1, col2 = st.columns([2, 1])

            with col1:
                st.markdown(f"**Moción:** {vot_sel['Moción']}")
                st.markdown(f"**Fecha:** {vot_sel['Fecha'].strftime('%d/%m/%Y')}")
                st.markdown(f"**Categoría:** {vot_sel['Categoría_Temática']}")
                st.markdown(f"**Resultado:** {vot_sel['Resultado']}")

            with col2:
                st.metric("SÍ", vot_sel['Total_SI'])
                st.metric("NO", vot_sel['Total_NO'])
                st.metric("Abstención", vot_sel['Total_Abstención'])
                st.metric("Ausentes", vot_sel['Total_Ausentes'])

            # Desglose por bancada
            st.markdown("**Desglose por Bancada:**")

            # Filtrar votos de esta votación específica
            df_votos_det = df[
                (df['Sesión'] == vot_sel['Sesión']) &
                (df['Número_Punto'] == vot_sel['Número_Punto'])
            ]

            votos_bancada = df_votos_det.groupby(['Bancada', 'Voto']).size().unstack(fill_value=0)

            # Crear gráfico de barras
            votos_bancada_reset = votos_bancada.reset_index()

            fig_detalle = px.bar(
                votos_bancada_reset,
                x='Bancada',
                y=votos_bancada.columns.tolist(),
                title="Desglose de votos por bancada",
                barmode='group',
                color_discrete_map=COLORES_BANCADAS
            )

            st.plotly_chart(fig_detalle, use_container_width=True)

            st.dataframe(votos_bancada, use_container_width=True)

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
        <div style='text-align: center; color: #7f8c8d; font-size: 0.8em;'>
            <p><strong>Tablero de Análisis de Votaciones</strong></p>
            <p>Asamblea Nacional</p>
            <p>Versión 2.0 - Mejorado</p>
            <p>Desarrollado con Streamlit & Python</p>
        </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
