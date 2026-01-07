"""
Configuración global del tablero
Colores, constantes y definiciones
"""

# Colores por bancada (formato hexadecimal)
COLORES_BANCADAS = {
    'PSC': '#FFD700',           # Amarillo
    'ADN': '#9370DB',           # Morado
    'RC': '#87CEEB',            # Azul celeste
    'Independiente': '#FFB6C1', # Rosado
    'PK': '#FF8C00'             # Naranja
}

# Definiciones de categorías temáticas con explicaciones detalladas
CATEGORIAS_EXPLICACIONES = {
    'Administrativo/Procedimiento': {
        'descripcion': 'Votaciones relacionadas con la gestión interna y procedimientos del pleno',
        'ejemplos': [
            'Cambios del orden del día',
            'Ampliación de convocatoria',
            'Suspensión o aplazamiento de sesiones',
            'Aprobación de calendarios legislativos',
            'Licencias y permisos para asambleístas',
            'Verificación de quórum'
        ],
        'importancia': 'Estas votaciones son necesarias para el funcionamiento operativo de la Asamblea, pero no representan decisiones legislativas sustantivas.'
    },
    'Leyes Sociales': {
        'descripcion': 'Proyectos de ley que afectan derechos sociales y bienestar de la población',
        'ejemplos': [
            'Leyes de salud pública',
            'Reformas educativas',
            'Políticas de vivienda',
            'Protección de grupos vulnerables (niñez, adultos mayores, personas con discapacidad)',
            'Derechos humanos e igualdad',
            'Cultura y deporte'
        ],
        'importancia': 'Representan el compromiso del Estado con el bienestar social y la protección de derechos fundamentales.'
    },
    'Leyes Económicas/Fiscales': {
        'descripcion': 'Legislación sobre economía, finanzas públicas y sistema tributario',
        'ejemplos': [
            'Aprobación de presupuestos',
            'Reformas tributarias',
            'Políticas de inversión pública',
            'Regulación del sistema financiero',
            'Comercio exterior y aranceles',
            'Desarrollo productivo y económico'
        ],
        'importancia': 'Determinan la política económica del país y la distribución de recursos públicos.'
    },
    'Control Político': {
        'descripcion': 'Ejercicio de fiscalización y control sobre el ejecutivo y otras instituciones',
        'ejemplos': [
            'Mociones de censura',
            'Juicios políticos',
            'Interpelaciones a autoridades',
            'Investigaciones parlamentarias',
            'Comisiones de fiscalización',
            'Pedidos de rendición de cuentas'
        ],
        'importancia': 'Función de contrapeso del poder legislativo para supervisar al ejecutivo y garantizar transparencia.'
    },
    'Nombramientos/Designaciones': {
        'descripcion': 'Elección y ratificación de autoridades y funcionarios públicos',
        'ejemplos': [
            'Nombramiento de autoridades de control',
            'Designación de miembros de consejos y directorios',
            'Ratificación de candidaturas',
            'Elección de vocales de organismos',
            'Aprobación de ternas'
        ],
        'importancia': 'Garantiza la participación legislativa en la conformación de instituciones clave del Estado.'
    },
    'Reforma Institucional/Legal': {
        'descripcion': 'Modificaciones al marco legal e institucional del país',
        'ejemplos': [
            'Reformas constitucionales',
            'Codificaciones legales',
            'Leyes orgánicas',
            'Derogatorias de normativa',
            'Reestructuración institucional',
            'Enmiendas a leyes existentes'
        ],
        'importancia': 'Moldean el marco jurídico e institucional del Estado, con efectos de largo plazo.'
    },
    'Relaciones Internacionales': {
        'descripcion': 'Aprobación de instrumentos internacionales y política exterior',
        'ejemplos': [
            'Ratificación de tratados internacionales',
            'Convenios bilaterales y multilaterales',
            'Protocolos diplomáticos',
            'Acuerdos de cooperación internacional',
            'Decisiones sobre organismos internacionales'
        ],
        'importancia': 'Define la posición del país en el escenario internacional y sus compromisos externos.'
    },
    'Transparencia y Anticorrupción': {
        'descripcion': 'Medidas para garantizar transparencia, acceso a información y combatir la corrupción',
        'ejemplos': [
            'Fiscalización de fondos públicos',
            'Auditorías a instituciones',
            'Leyes de acceso a la información',
            'Normas de ética pública',
            'Regulación de conflictos de interés',
            'Mecanismos de participación ciudadana y veeduría'
        ],
        'importancia': 'Fortalece la integridad institucional y la confianza ciudadana en el sistema democrático.'
    },
    'Medio Ambiente y Recursos Naturales': {
        'descripcion': 'Legislación sobre protección ambiental, recursos naturales y desarrollo sostenible',
        'ejemplos': [
            'Leyes de protección ambiental',
            'Gestión de recursos hídricos',
            'Conservación de biodiversidad',
            'Regulación de actividades extractivas (minería, petróleo)',
            'Políticas de cambio climático',
            'Energías renovables y sustentabilidad'
        ],
        'importancia': 'Determina el equilibrio entre desarrollo económico y preservación del patrimonio natural para futuras generaciones.'
    },
    'Seguridad y Defensa': {
        'descripcion': 'Asuntos relacionados con seguridad ciudadana, defensa nacional y orden público',
        'ejemplos': [
            'Leyes de seguridad ciudadana',
            'Fortalecimiento de Fuerzas Armadas y Policía Nacional',
            'Lucha contra narcotráfico y crimen organizado',
            'Estados de excepción y emergencia',
            'Políticas de prevención de violencia',
            'Seguridad interna y defensa territorial'
        ],
        'importancia': 'Garantiza la protección de los ciudadanos y la soberanía nacional frente a amenazas internas y externas.'
    }
}

# Explicación de índices y métricas
METRICAS_EXPLICACIONES = {
    'indice_disciplina': {
        'nombre': 'Índice de Disciplina Partidaria',
        'formula': '(Votos con Mayoría / Total Miembros) × 100',
        'interpretacion': {
            '90-100%': 'Cohesión muy alta - La bancada vota como bloque unificado',
            '70-89%': 'Cohesión alta - La mayoría vota de forma consistente',
            '50-69%': 'Cohesión moderada - Hay diversidad de opiniones pero tendencia clara',
            '30-49%': 'Cohesión baja - La bancada está dividida',
            '0-29%': 'Sin cohesión - No hay línea partidaria identificable'
        },
        'que_mide': 'Qué tan unificadamente vota una bancada. Un índice alto indica que los miembros siguen una línea partidaria clara.',
        'ejemplo': 'Si una bancada tiene 100 miembros y 85 votan SÍ (mayoría), mientras 15 votan NO, el índice es 85%.'
    },
    'similitud_coseno': {
        'nombre': 'Similitud de Coseno entre Asambleístas',
        'formula': 'cos(θ) = (A · B) / (||A|| × ||B||)',
        'interpretacion': {
            '80-100%': 'Muy similares - Votan casi idéntico',
            '60-79%': 'Similares - Comparten mayoría de posiciones',
            '40-59%': 'Moderadamente similares - Coinciden en algunos temas',
            '20-39%': 'Poco similares - Pocas coincidencias',
            '0-19%': 'Muy diferentes - Posiciones opuestas'
        },
        'que_mide': 'Qué tan parecidos son los patrones de votación de dos asambleístas, ignorando ausencias.',
        'ejemplo': 'Si dos asambleístas votan igual en 9 de 10 votaciones, su similitud será cercana a 90%.'
    },
    'varianza_pca': {
        'nombre': 'Varianza Explicada por PCA',
        'formula': 'Varianza de cada componente / Varianza total',
        'interpretacion': {
            '>80%': 'Excelente - Los primeros componentes capturan la mayoría de patrones',
            '60-80%': 'Bueno - Se capturan los patrones principales',
            '40-60%': 'Moderado - Se pierden algunos patrones',
            '<40%': 'Bajo - La visualización 2D/3D pierde mucha información'
        },
        'que_mide': 'Cuánta información de las votaciones originales se preserva en la visualización reducida.',
        'ejemplo': 'Si la varianza explicada es 75%, significa que la visualización 2D captura 75% de los patrones de votación.'
    },
    'coherencia_bancada': {
        'nombre': 'Coherencia Bancada-Cluster',
        'formula': '(Miembros en Cluster Mayoritario / Total Miembros) × 100',
        'interpretacion': {
            '80-100%': 'Muy coherente - La bancada vota como bloque',
            '60-79%': 'Coherente - La mayoría sigue la línea partidaria',
            '40-59%': 'Moderadamente coherente - Hay subgrupos importantes',
            '20-39%': 'Poco coherente - La bancada está fragmentada',
            '0-19%': 'No coherente - No existe línea partidaria clara'
        },
        'que_mide': 'Qué tan bien coinciden las bancadas oficiales con los grupos identificados por patrones de votación.',
        'ejemplo': 'Si 80 de 100 miembros de una bancada están en el mismo cluster, la coherencia es 80%.'
    }
}

# Explicación de métodos de clustering
CLUSTERING_EXPLICACIONES = {
    'pca': {
        'nombre': 'PCA (Análisis de Componentes Principales)',
        'que_es': 'Técnica matemática que reduce cientos de votaciones a 2-3 dimensiones visualizables.',
        'como_funciona': [
            '1. Se toma la matriz de votaciones (292 asambleístas × 239 votaciones)',
            '2. Se identifican las "direcciones" de mayor variación en los datos',
            '3. Se proyectan los asambleístas en estas nuevas dimensiones',
            '4. El resultado: cada punto en el gráfico representa un asambleísta'
        ],
        'interpretacion_grafico': {
            'Cercanía': 'Asambleístas cercanos en el gráfico votan de forma similar',
            'Lejanía': 'Asambleístas lejanos tienen patrones de votación opuestos',
            'Grupos': 'Nubes de puntos indican coaliciones o bloques de votación'
        },
        'limitaciones': 'La visualización 2D/3D pierde información. Ver la varianza explicada para saber cuánto se conserva.'
    },
    'kmeans': {
        'nombre': 'K-means Clustering',
        'que_es': 'Algoritmo que agrupa automáticamente a los asambleístas en K grupos según similitud de votación.',
        'como_funciona': [
            '1. Se especifica el número de clusters deseado (ej: 5 grupos)',
            '2. El algoritmo busca K "centroides" óptimos',
            '3. Asigna cada asambleísta al centroide más cercano',
            '4. Resultado: grupos de asambleístas que votan de forma similar'
        ],
        'interpretacion': 'Los clusters NO son las bancadas oficiales. Son grupos identificados por patrones reales de votación.',
        'uso': 'Permite identificar coaliciones informales más allá de las líneas partidarias oficiales.'
    },
    'similitud': {
        'nombre': 'Matriz de Similitud',
        'que_es': 'Tabla que muestra qué tan parecido vota cada asambleísta respecto a todos los demás.',
        'como_funciona': [
            '1. Se compara el voto de cada par de asambleístas en todas las votaciones',
            '2. SI=1, NO=-1, ABSTENCIÓN=0, AUSENTE se ignora',
            '3. Se calcula similitud de coseno (qué tan "paralelos" son sus votos)',
            '4. Resultado: porcentaje de similitud entre 0% y 100%'
        ],
        'interpretacion': {
            'Más cercanos': 'Asambleístas con mayor % de similitud - son "aliados naturales"',
            'Más lejanos': 'Asambleístas con menor % de similitud - tienen posiciones opuestas'
        },
        'uso': 'Identificar quiénes son los aliados y opositores naturales de cada asambleísta.'
    }
}
