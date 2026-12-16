# Repositorio de ejemplo

**Capa de la arquitectura:** Datos (rama base y rama del PR)

## Qué es

Aplicación pequeña de carrito de compra en Python puro (sin dependencias, con `Decimal`) que el revisor usa como ejemplo. Tiene:

- `base/`: rama base con especificación (`CA-01` a `CA-05`), tareas (`T-01` a `T-05`), estándares, aprobadores y la implementación parcial (solo CA-01 y CA-02).
- `pruebas/pr_defectos/` y `pruebas/prompt_injection/` (en la raíz del proyecto): casos de PR con defectos sembrados o intentos de inyección. Cada caso tiene `caso.json` y `archivos/`.

## Cómo generarlo

Desde la raíz del proyecto:

```bash
python repo_ejemplo/crear_repo.py
```

El script borra y recrea `repo_ejemplo/generado/carrito/` como repositorio Git propio: la rama `main` contiene `base/` y cada caso de PR es una rama `pr/<nombre>` creada desde `main`. La carpeta `generado/` está ignorada por Git.

## Pendiente

- [ ] Revisar que las pruebas de cada rama produzcan el resultado esperado.
