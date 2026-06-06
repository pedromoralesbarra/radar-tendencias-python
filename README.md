# Radar de tendencias con Python

API y CLI para investigar un tema reciente en varias fuentes publicas, puntuar senales por relevancia, engagement y recencia, guardar resultados en SQLite y generar reportes Markdown.

Este proyecto esta inspirado en herramientas de investigacion tipo "last 30 days", pero construido desde cero como proyecto de portafolio para demostrar backend, consumo de APIs externas, scoring, persistencia, reportes y pruebas automatizadas.

## Por que sirve para portafolio

Este no es un script basico. Demuestra habilidades que aparecen en ofertas reales:

- Desarrollo de API REST con FastAPI.
- Consumo asincrono de APIs externas con `httpx`.
- Persistencia con SQLite.
- Arquitectura separada por modulos.
- Manejo de errores por fuente.
- Algoritmo de scoring propio.
- Generacion de reportes Markdown.
- CLI para uso desde terminal.
- Tests automatizados.
- GitHub Actions para CI.

## Fuentes consultadas

La version actual consulta:

- Hacker News via Algolia API.
- GitHub Search API.
- Reddit public JSON.

GitHub funciona sin token, pero puedes agregar `GITHUB_TOKEN` para mejorar limites de uso.

## Funcionalidades

- Investigar un tema en los ultimos 1 a 90 dias.
- Elegir fuentes especificas.
- Consultar varias fuentes en paralelo.
- Puntuar resultados por:
  - Relevancia del texto.
  - Engagement.
  - Recencia.
  - Peso de la fuente.
- Guardar investigaciones en SQLite.
- Consultar historico de investigaciones.
- Generar reportes Markdown.
- Exponer documentacion interactiva en `/docs`.

## Estructura

```text
radar-tendencias-python/
├── app/
│   ├── sources/
│   │   ├── github.py
│   │   ├── hackernews.py
│   │   └── reddit.py
│   ├── cli.py
│   ├── database.py
│   ├── main.py
│   ├── repository.py
│   ├── reporting.py
│   ├── researcher.py
│   ├── schemas.py
│   └── scoring.py
├── tests/
├── examples/
├── .github/workflows/tests.yml
├── requirements.txt
├── requirements-dev.txt
├── iniciar-api.bat
├── investigar.bat
└── README.md
```

## Instalacion

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

## Ejecutar API

```powershell
python -m uvicorn app.main:app --reload --port 8010
```

Tambien puedes abrir:

```text
iniciar-api.bat
```

Luego abre:

```text
http://127.0.0.1:8010/docs
```

## Usar desde la API

Endpoint principal:

```text
POST /research
```

Ejemplo:

```json
{
  "topic": "fastapi jobs",
  "days": 30,
  "limit_per_source": 5,
  "sources": ["hackernews", "github", "reddit"]
}
```

Endpoints disponibles:

```text
GET  /health
GET  /sources
POST /research
GET  /runs
GET  /runs/{run_id}
GET  /runs/{run_id}/report
GET  /runs/{run_id}/report.md
```

Puedes ver un ejemplo de salida en:

```text
examples/sample-report.md
```

## Usar desde terminal

```powershell
python -m app.cli "fastapi jobs"
```

Con parametros:

```powershell
python -m app.cli "python backend" --days 14 --limit-per-source 5 --sources github hackernews
```

Tambien puedes abrir:

```text
investigar.bat
```

## Ejecutar tests

```powershell
python -m pytest
```

## Variables de entorno

Puedes copiar `.env.example` como referencia:

```text
RADAR_DB_PATH=data/radar.db
RADAR_REPORTS_DIR=reports
RADAR_TIMEOUT_SECONDS=12
RADAR_USER_AGENT=radar-tendencias-python/1.0
RADAR_API_KEY=
GITHUB_TOKEN=
```

Para proteger los endpoints que crean o leen investigaciones, define una API key:

```powershell
$env:RADAR_API_KEY="cambia-este-valor"
```

Luego envia la cabecera en cada solicitud protegida:

```text
X-API-Key: cambia-este-valor
```

Si `RADAR_API_KEY` no esta definida, la API funciona sin autenticacion para uso local.

## Datos generados

La base de datos local se guarda en:

```text
data/radar.db
```

Los reportes se guardan en:

```text
reports/
```

Ambas carpetas estan ignoradas por Git para no subir datos temporales.

## Seguridad

- Los datos locales en `data/`, reportes en `reports/`, `.env` y bases SQLite estan ignorados por Git.
- GitHub Actions ejecuta pruebas y auditoria de dependencias con `pip-audit`.
- Dependabot revisa dependencias Python y acciones de GitHub cada semana.
- No expongas esta API en internet sin definir `RADAR_API_KEY`.

## Proximas mejoras

- Agregar resumen con LLM opcional.
- Exportar reportes a HTML.
- Agregar jobs en background.
- Agregar cache por fuente.
- Crear dashboard con Streamlit.
- Dockerizar la aplicacion.
