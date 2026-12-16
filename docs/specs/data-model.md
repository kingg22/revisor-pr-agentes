# Modelo de datos

No hay base de datos relacional: una carpeta por revisión en `datos/reportes/<id>/`, una bitácora JSONL y un índice vectorial ChromaDB.

```mermaid
erDiagram
    REVISION ||--|| CONTEXTO : "lee de la base"
    REVISION ||--o| PRUEBAS : ejecuta
    REVISION ||--o{ ALERTA : detecta
    REVISION ||--o{ RESPUESTA_AGENTE : recibe
    REVISION ||--o| RESULTADO : produce
    REVISION ||--o| DECISION : cierra
    REVISION ||--o{ EVENTO_BITACORA : registra
    CONTEXTO ||--|{ CRITERIO : contiene
    CONTEXTO ||--o{ TAREA : contiene
    CONTEXTO ||--o{ ESTANDAR : contiene
    CONTEXTO ||--o{ APROBADOR : contiene
    CRITERIO ||--o{ TAREA : "se implementa con"
    RESULTADO ||--|{ FILA_MATRIZ : tiene
    CRITERIO ||--|| FILA_MATRIZ : "se traza en"
    REVISION {
        string id
        string repo
        string sha_base
        string sha_pr
        string autor
        string descripcion
    }
    FILA_MATRIZ {
        string criterio
        string tarea
        string archivo
        int linea
        string prueba
        string resultado
        string estado
    }
    RESULTADO {
        string veredicto
        list motivos
    }
    DECISION {
        string usuario
        string decision
        string comentario
        datetime fecha
    }
```

Los formatos de respuesta de los agentes están en `agentes/esquemas/modelos.py`.
