# 🏛️ Tablero Interactivo de Análisis de Votaciones - Asamblea Nacional

Dashboard profesional e interactivo para analizar votaciones de la Asamblea Nacional, con análisis avanzados de disciplina partidaria, clustering de asambleístas y clasificación temática automatizada.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

## 🌟 Demo en Vivo

**[👉 Ver Dashboard en Vivo](TU_URL_AQUI)** *(Actualizar después del deployment)*

## 📊 Características Principales

### Vista General
- 📈 KPIs principales de votaciones y participación
- 📅 Evolución temporal de votaciones
- 🎨 Distribución por bancadas y categorías temáticas
- ✅ Análisis de resultados (aprobadas/rechazadas)

### 🎯 Disciplina Partidaria (Análisis por Curul)
- **Versión 2.1**: Análisis por posición institucional (curul), no por persona
- **Índice de Disciplina**: Mide la cohesión de cada bancada
- **Rankings**: Top 5 curules más/menos disciplinadas por bancada
- Análisis comparativo entre bancadas y por categoría temática
- Mapas de calor interactivos

### 🔍 Clustering de Asambleístas
- Análisis de similitud en patrones de votación
- Visualización PCA (Análisis de Componentes Principales)
- Clustering con K-means (configurable de 3-10 clusters)
- Análisis de coherencia entre bancadas oficiales y clusters de votación
- Búsqueda de asambleístas más cercanos/lejanos por patrón de votación

### 📁 Análisis por Categoría Temática

Las votaciones se clasifican automáticamente en **10 categorías**:

1. 📋 Administrativo/Procedimiento
2. 👥 Leyes Sociales
3. 💰 Leyes Económicas/Fiscales
4. 🔍 Control Político
5. 👔 Nombramientos/Designaciones
6. ⚖️ Reforma Institucional/Legal
7. 🌍 Relaciones Internacionales
8. 🔒 Transparencia y Anticorrupción
9. 🌳 Medio Ambiente y Recursos Naturales
10. 🛡️ Seguridad y Defensa

### 🗳️ Explorador de Votaciones
- Búsqueda y filtrado avanzado
- Desglose detallado por bancada
- Filtros por categoría, resultado y fecha

## 🚀 Instalación Local

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/TU_USUARIO/tablero-asamblea-nacional.git
cd tablero-asamblea-nacional

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar el dashboard
streamlit run app.py
```

El dashboard se abrirá automáticamente en `http://localhost:8501`

## 📁 Estructura del Proyecto

```
proyecto-tablero/
│
├── app.py                              # Dashboard principal (Streamlit)
├── proy-tablero.xlsx                   # Datos de votaciones
├── requirements.txt                    # Dependencias Python
├── README.md                           # Este archivo
│
├── .streamlit/
│   └── config.toml                     # Configuración de Streamlit
│
├── utils/                              # Módulos de análisis
│   ├── __init__.py
│   ├── data_processor.py               # Procesamiento y cálculo por curul
│   ├── clustering_analysis.py          # Análisis de clustering
│   └── config.py                       # Configuración y explicaciones
│
└── docs/                               # Documentación adicional
    ├── GUIA_RAPIDA.md
    ├── EJEMPLOS_DE_ANALISIS.md
    ├── MEJORAS_V2.md
    └── CAMBIO_METODOLOGICO_CURULES.md
```

## 🎨 Tecnologías Utilizadas

- **[Streamlit](https://streamlit.io/)** - Framework para dashboard interactivo
- **[Pandas](https://pandas.pydata.org/)** - Manipulación y análisis de datos
- **[Plotly](https://plotly.com/)** - Visualizaciones interactivas
- **[Scikit-learn](https://scikit-learn.org/)** - Algoritmos de clustering y PCA
- **[NumPy](https://numpy.org/)** - Operaciones numéricas
- **[SciPy](https://scipy.org/)** - Análisis estadístico

## 📊 Metodología

### Índice de Disciplina Partidaria (Por Curul)

**V2.1**: El análisis se realiza por **curul** (posición institucional) ya que el 83% de las curules tienen múltiples asambleístas (principales + alternos).

**Fórmula por Bancada:**
```
Índice = (Votos con Mayoría / Total Miembros) × 100
```

**Interpretación:**
- **90-100%**: Cohesión muy alta
- **70-89%**: Cohesión alta
- **50-69%**: Cohesión moderada
- **<50%**: Bancada dividida

### Clustering

1. Matriz de votaciones (curules × votaciones)
2. Codificación: SÍ=1, NO=-1, ABSTENCIÓN=0
3. Normalización y reducción dimensional (PCA)
4. K-means para identificar grupos
5. Similitud de coseno para medir cercanía

## 💡 Casos de Uso

### Para Analistas Políticos
- Identificar coaliciones informales
- Detectar cambios en disciplina partidaria
- Analizar comportamiento por temas

### Para Periodistas
- Encontrar votaciones controversiales
- Identificar asambleístas independientes
- Análisis comparativo entre bancadas

### Para Ciudadanía
- Transparencia en votaciones
- Seguimiento de representantes
- Comprensión de dinámicas legislativas

## 🔧 Configuración

### Ajustar Número de Clusters

En la página de Clustering, use el slider para cambiar los grupos:
- **3-4 clusters**: Visión macro
- **5-7 clusters**: Identificar sub-grupos
- **8-10 clusters**: Análisis detallado

### Modificar Categorías Temáticas

Edite `utils/data_processor.py`, sección `CATEGORIAS_TEMATICAS`.

## 📈 Roadmap

- [ ] Exportación de reportes en PDF
- [ ] Análisis de tendencias temporales
- [ ] Predicción de votaciones con ML
- [ ] Análisis de redes de influencia
- [ ] API REST
- [ ] Integración con datos en tiempo real

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto es de código abierto para fines educativos y de transparencia.

## 📧 Contacto

**Proyecto**: [https://github.com/TU_USUARIO/tablero-asamblea-nacional](https://github.com/TU_USUARIO/tablero-asamblea-nacional)

---

**Desarrollado con Python, Streamlit y análisis de datos avanzado** 🐍📊

*Última actualización: Enero 2026*
