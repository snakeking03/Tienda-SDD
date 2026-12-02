# AGENTS_DIAGRAMAS.md

Representación visual de `AGENTS.md`. **Estado: BORRADOR**, ligado a la aprobación de ese documento.

## 1. Arquitectura general

```mermaid
flowchart LR
    U[Navegador con React] -->|Sesión protegida| D[Django]
    G[Mapa base de Google] -->|Solo visualización| U
    D --> M[(MySQL: datos privados y tareas)]
    D --> N[(MongoDB: teselas, polígonos propios y contorno de España)]
    W[Trabajador único de inteligencia artificial] --> M
    W --> N
    W --> B{{Bloqueo de ejecución exclusiva}}
    B --> P[Modelo DeepLab en PyTorch]
    B --> O[Agente con Ollama y LangChain]
    X[openMercantil: boletín mercantil] -->|Consulta diaria sin modelo| D
    D -->|Direcciones solo en España| Q[Nominatim]
```

## 2. De la liquidación al mapa

```mermaid
flowchart TD
    A[Reporte de usuario o comerciante] --> C[Extracción de campos validados]
    B[Agente sobre páginas web] --> C
    M[openMercantil: liquidación societaria] --> C
    C --> D[Geocodificación solo en España]
    D --> K{¿Punto dentro del contorno de España?}
    K -->|No| L[Rechazar sin moderación]
    K -->|Sí| E{¿Hay un edificio a menos de 30 metros?}
    E -->|Sí| F[Ajustar al edificio: confianza alta]
    E -->|No| G[Conservar el punto: confianza baja]
    F --> H{Moderación humana}
    G --> H
    H -->|Aprobada| I[Publicar en el mapa]
    H -->|Rechazada| J[Archivar sin publicar]
```

## 3. Modelo DeepLabV3+ ligero

```mermaid
flowchart LR
    A[Imagen 512 x 512] --> B[Codificador MobileNetV3-Large]
    B -->|Rasgos de paso 16| C[ASPP: tasas 6, 12 y 18]
    C --> D[Ampliar 4 veces]
    B -->|Rasgos de paso 4| E[Unir rasgos]
    D --> E
    E --> F[Decodificador]
    F --> G[Ampliar 4 veces]
    G --> H[3 clases: fondo, edificio y borde]
```

## 4. Bucle de entrenamiento

```mermaid
flowchart TD
    A[Tomar bloqueo exclusivo] --> B[Cargar lote con aumentos]
    B --> C[Predecir con precisión mixta]
    C --> D[Calcular entropía cruzada más Dice]
    D --> E[Actualizar pesos con AdamW]
    E --> F{¿Fin de la época?}
    F -->|No| B
    F -->|Sí| G[Validar con intersección sobre unión]
    G --> H{¿Mejor resultado?}
    H -->|Sí| I[Guardar punto de control con huella]
    H -->|No| J{¿Quedan épocas?}
    I --> J
    J -->|Sí| B
    J -->|No| K[Liberar bloqueo]
```

## 5. Inferencia segura

```mermaid
sequenceDiagram
    participant R as React
    participant D as Django
    participant M as MySQL
    participant T as Trabajador
    participant N as MongoDB
    R->>D: Solicita una acción con sesión válida
    D->>M: Crea tarea
    D-->>R: Responde que está aceptada
    T->>M: Toma una tarea
    T->>T: Toma el bloqueo y ejecuta el modelo
    T->>N: Guarda polígonos
    T->>M: Marca tarea terminada
    R->>D: Pide tiendas del área visible
    D->>N: Consulta con filtros del servidor
    D-->>R: Devuelve solo tiendas aprobadas
```

## 6. Ejecución exclusiva

```mermaid
stateDiagram-v2
    [*] --> Libre
    Libre --> Ocupado: Una tarea toma el bloqueo
    Ocupado --> Ocupado: Otra tarea espera o falla
    Ocupado --> Libre: La tarea termina
    Ocupado --> Libre: El proceso se cae
```

## 7. Empresas en liquidación con openMercantil

```mermaid
flowchart TD
    A[Resumen diario del boletín: 1 petición] --> B{¿Disolución, liquidación o extinción?}
    B -->|Otro acto| Z[Descartar]
    B -->|Extinción| R[Retirar la tienda publicada]
    B -->|Disolución o liquidación| C[Buscar empresa y leer su ficha: 2 peticiones]
    C --> D{¿Comercio al por menor, código 47?}
    D -->|No| Z
    D -->|Sí| E[Guardar solo datos de la empresa, nunca de personas]
    E --> F{¿La ficha trae dirección?}
    F -->|Sí| G[Geocodificar y comprobar España: confianza baja]
    F -->|No| H[Pendiente sin coordenadas]
    G --> I{Moderación humana}
    H --> I
```

## 8. Marketing

```mermaid
flowchart TD
    A[Resultados de búsqueda] --> B[Agente de competidores]
    B --> C[competidores/competidores.md]
    D[Reseñas sin datos personales] --> E[Agente de análisis]
    E --> F[posibles_mejoras/mejoras_desde_resenas.md]
    F --> G[Revisión del propietario]
    G --> H[Modo plan de Claude Code]
    I[Campañas sugeridas] --> J[Elección del propietario]
    J --> K[Flujo local en n8n]
```

## 9. Estructura de carpetas

```mermaid
flowchart TD
    R[Raíz: 13 carpetas] --> A[Aplicación]
    R --> B[Datos e infraestructura]
    R --> C[Conocimiento]
    R --> D[Pruebas]
    A --> A1[backend]
    A --> A2[frontend]
    A --> A3[modelo]
    A --> A4[marketing]
    B --> B1[datos]
    B --> B2[infraestructura]
    B --> B3[competidores]
    C --> C1[documentacion]
    C --> C2[fundamentos]
    C --> C3[posibles_mejoras]
    D --> D1[test-convencionales]
    D --> D2[test-modelos-IA]
    D --> D3[test-ciberseguridad]
```
