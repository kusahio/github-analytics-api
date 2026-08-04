# GitHub Analytics API

## Propósito

**github-analytics-api** es una plataforma backend cuyo objetivo es recopilar, procesar y exponer métricas sobre repositorios de GitHub mediante una API REST.

A diferencia de proyectos que simplemente consumen y devuelven la respuesta de la API de GitHub, este proyecto busca transformar esa información en métricas e indicadores útiles mediante técnicas de procesamiento y análisis de datos.

- GitHub será únicamente la fuente de datos.
- El verdadero valor del proyecto estará en el procesamiento, análisis y generación de información.
- El producto principal es la API.

---

## Objetivos

- Desarrollo Backend con Python.
- Diseño de APIs REST con FastAPI.
- Arquitectura de software mantenible.
- Integración con APIs externas.
- Procesamiento y análisis de datos utilizando Pandas y NumPy.
- Persistencia de información.
- Docker.
- Testing.
- Integración continua (CI/CD).

---

## Índice

- [Propósito](#propósito)
- [Objetivos](#objetivos)
- [Características](#características)
- [Arquitectura](#arquitectura)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Dominios](#dominios)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Endpoints de la API](#endpoints-de-la-api)
- [Testing](#testing)
- [CI/CD](#cicd)
- [Roadmap](#roadmap)

---

## Características

- **Arquitectura por dominios**: Cada feature es un módulo autocontenido (schemas, repository, service, router)
- **GitHub Client** con autenticación, paginación, manejo de rate limits y reintentos
- **Persistencia** en PostgreSQL con SQLAlchemy (async)
- **Motor Analítico** con Pandas y NumPy que genera métricas a partir de datos crudos
- **Health Score** sistema extensible de puntuación de salud con 6 factores individuales
- **API REST** documentada automáticamente con OpenAPI (Swagger/ReDoc)
- **Type hints** en todo el código
- **Logging** estructurado
- **Tests** automatizados con Pytest
- **Docker** y Docker Compose para desarrollo y despliegue
- **CI/CD** con GitHub Actions

### Por qué Pandas y NumPy

- **Pandas**: Motor principal de procesamiento. Transforma los datos crudos de la API de GitHub en DataFrames estructurados para realizar limpieza, normalización, agrupaciones, agregaciones y cálculo de estadísticas. Permite transformar datos en bruto en métricas útiles de forma eficiente y declarativa.
- **NumPy**: Se utiliza para operaciones numéricas de bajo nivel donde aporta ventajas de rendimiento, como cálculos de percentiles, tendencias temporales y métricas del Health Score.

---

## Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    API (FastAPI)                             │
│              Agrega routers de cada dominio                  │
├─────────────────────────────────────────────────────────────┤
│                       Domains                                │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │repository│ │  commit  │ │  issue   │ │   pr     │ ...   │
│  │ router   │ │ router   │ │ router   │ │ router   │       │
│  │ service  │ │ service  │ │ service  │ │ service  │       │
│  │schemas   │ │schemas   │ │schemas   │ │schemas   │       │
│  │repository│ │repository│ │repository│ │repository│       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
├─────────────────────────────────────────────────────────────┤
│           Transversales (Analytics + Health Score)           │
│           Leen de múltiples dominios                        │
├─────────────────────────────────────────────────────────────┤
│              Infrastructure (config, DB, GitHub)             │
│              Compartido por todos los dominios               │
└─────────────────────────────────────────────────────────────┘
```

### Principios de diseño

- **API First**: Toda la funcionalidad está disponible mediante la API
- **Separación de responsabilidades**: Cada módulo tiene una única responsabilidad
- **Arquitectura por dominios**: Código relacionado vive junto, no separado por tipo de archivo
- **Arquitectura mantenible**: Fácil de evolucionar sin modificar componentes existentes
- **Tipado**: Type hints en todo el código
- **Fuera del alcance inicial**: autenticación, cuentas de usuario, dashboard web, OAuth, ML, notificaciones, WebSockets

---

## Estructura del proyecto

```
github-analytics-api/
├── alembic/                          # Migraciones de base de datos
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── app/
│   ├── infrastructure/               # Infraestructura compartida
│   │   ├── config.py                 # Variables de entorno (pydantic-settings)
│   │   ├── database.py               # Engine y sesión async de SQLAlchemy
│   │   ├── logging.py                # Configuración de logging
│   │   └── github/
│   │       └── client.py             # Cliente HTTP para la API de GitHub
│   ├── models/                       # Modelos ORM (compartidos por dominios)
│   │   └── base.py                   # 7 modelos con relationships
│   ├── domains/                      # 7 dominios autocontenidos
│   │   ├── repository/               # Repositorios de GitHub
│   │   │   ├── schemas.py            # RepositoryResponse, RepositoryListResponse
│   │   │   ├── repository.py         # RepositoryRepository (CRUD)
│   │   │   ├── service.py            # Sync completo desde GitHub
│   │   │   └── router.py             # GET /, GET /{owner}/{repo}, POST /sync
│   │   ├── commit/                   # Commits / Actividad
│   │   │   ├── schemas.py            # ActivityResponse
│   │   │   ├── repository.py         # CommitRepository
│   │   │   ├── service.py            # Compute activity metrics (Pandas)
│   │   │   └── router.py             # GET .../activity
│   │   ├── contributor/              # Colaboradores
│   │   │   ├── schemas.py            # ContributorResponse, ContributorsResponse
│   │   │   ├── repository.py         # ContributorRepository
│   │   │   ├── service.py            # Compute contributor metrics
│   │   │   └── router.py             # GET .../contributors
│   │   ├── issue/                    # Issues
│   │   │   ├── schemas.py            # IssueResponse, IssuesResponse
│   │   │   ├── repository.py         # IssueRepository
│   │   │   ├── service.py            # Compute issue metrics
│   │   │   └── router.py             # GET .../issues
│   │   ├── pull_request/             # Pull Requests
│   │   │   ├── schemas.py            # PullRequestResponse, PullRequestsResponse
│   │   │   ├── repository.py         # PullRequestRepository
│   │   │   ├── service.py            # Compute PR metrics
│   │   │   └── router.py             # GET .../pull-requests
│   │   ├── release/                  # Releases
│   │   │   ├── schemas.py            # ReleaseResponse, ReleasesResponse
│   │   │   ├── repository.py         # ReleaseRepository
│   │   │   ├── service.py            # Compute release metrics
│   │   │   └── router.py             # GET .../releases
│   │   └── language/                 # Lenguajes
│   │       ├── schemas.py            # LanguageResponse, LanguagesResponse
│   │       ├── repository.py         # LanguageRepository
│   │       ├── service.py            # Compute language metrics
│   │       └── router.py             # GET .../languages
│   ├── analytics/                    # Transversal - Motor analítico
│   │   └── engine.py                 # AnalyticsEngine (Pandas/NumPy)
│   ├── health_score/                 # Transversal - Puntuación de salud
│   │   ├── calculator.py             # HealthScoreCalculator
│   │   └── factors/                  # 6 factores extensibles
│   │       ├── base.py               # Interfaz HealthFactor (ABC)
│   │       ├── commit_frequency.py   # 20%
│   │       ├── recent_activity.py    # 20%
│   │       ├── contributor_diversity.py # 15%
│   │       ├── release_frequency.py  # 15%
│   │       ├── issue_resolution.py   # 15%
│   │       └── community_engagement.py # 15%
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py           # Agrega routers de cada dominio
│   │       ├── statistics.py         # Endpoint compuesto (todos los dominios)
│   │       └── health.py             # Health Score endpoint
│   └── main.py                       # Punto de entrada FastAPI
├── tests/
│   ├── conftest.py                   # Fixtures de pytest
│   └── test_analytics.py            # Tests de services y health score
├── .github/workflows/
│   └── ci.yml                        # GitHub Actions CI
├── .env.example
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── requirements.txt
```

---

## Dominios

Cada dominio es un módulo **autocontenido** que contiene todo lo necesario:

| Dominio | Schemas | Repository | Service | Router |
|---|---|---|---|---|
| **repository** | `RepositoryResponse` | `RepositoryRepository` | `RepositoryService` (sync) | `GET /`, `GET /{o}/{r}`, `POST /sync` |
| **commit** | `ActivityResponse` | `CommitRepository` | `CommitService` (Pandas) | `GET .../activity` |
| **contributor** | `ContributorsResponse` | `ContributorRepository` | `ContributorService` | `GET .../contributors` |
| **issue** | `IssuesResponse` | `IssueRepository` | `IssueService` | `GET .../issues` |
| **pull_request** | `PullRequestsResponse` | `PullRequestRepository` | `PullRequestService` | `GET .../pull-requests` |
| **release** | `ReleasesResponse` | `ReleaseRepository` | `ReleaseService` | `GET .../releases` |
| **language** | `LanguagesResponse` | `LanguageRepository` | `LanguageService` | `GET .../languages` |

### Qué vive en cada archivo

- **schemas.py**: Modelos Pydantic para validación y serialización de respuestas
- **repository.py**: Operaciones CRUD en la base de datos (SELECT, INSERT, UPDATE)
- **service.py**: Lógica de negocio (cálculos con Pandas/NumPy)
- **router.py**: Endpoints HTTP (define `APIRouter`)

### Módulos transversales

- **analytics/**: `AnalyticsEngine` - Lee de múltiples dominios para calcular métricas
- **health_score/**: `HealthScoreCalculator` - Sistema extensible de puntuación con 6 factores

---

## Instalación

### Opción 1: Docker (Recomendado)

Docker levanta todo automáticamente: PostgreSQL, la API, migraciones y dependencias. No necesita entorno virtual local.

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/github-analytics-api.git
cd github-analytics-api

# 2. Crear archivo de configuración
cp .env.example .env

# 3. Levantar servicios
docker compose up --build
```

La API estará disponible en:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

**Comandos útiles:**
```bash
docker compose up -d          # Ejecutar en segundo plano
docker compose logs -f        # Ver logs en tiempo real
docker compose down           # Detener servicios
docker compose down -v        # Detener y borrar datos
```

#### Uso sin Docker Compose

Si prefieres construir y ejecutar la imagen Docker directamente:

```bash
# Construir imagen
docker build -t github-analytics-api .

# Ejecutar contenedor
docker run -p 8000:8000 --env-file .env github-analytics-api
```

### Opción 2: Instalación local

Requiere Python 3.13+ y PostgreSQL instalado localmente.

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/github-analytics-api.git
cd github-analytics-api

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar entorno virtual
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (CMD):
.\venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Configurar variables de entorno
cp .env.example .env
# Editar .env con tu configuración de PostgreSQL

# 6. Ejecutar migraciones
alembic upgrade head

# 7. Iniciar el servidor
uvicorn app.main:app --reload
```

---

## Configuración

### Variables de entorno

Todas las variables se configuran en el archivo `.env` (copiado desde `.env.example`):

| Variable | Descripción | Por defecto |
|---|---|---|
| `POSTGRES_USER` | Usuario de PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL | `postgres` |
| `POSTGRES_DB` | Nombre de la base de datos | `github_analytics` |
| `DATABASE_URL` | URL de conexión a PostgreSQL | `postgresql+asyncpg://postgres:postgres@localhost:5432/github_analytics` |
| `GITHUB_TOKEN` | Token de acceso personal de GitHub (opcional) | Vacío |
| `LOG_LEVEL` | Nivel de logging | `INFO` |

### GitHub Token (Opcional pero recomendado)

La API funciona sin token, pero con limitaciones importantes:

| Característica | Sin token | Con token |
|---|---|---|
| Rate limit | 60 requests/hora | 5,000 requests/hora |
| Repos públicos | Consultar y sincronizar | Consultar y sincronizar |
| Repos privados | No accesible | Accesible |
| Sincronización completa | Limitada para repos grandes | Sin problemas |

**Sin token**: El sync funciona, pero para repos con muchos commits, issues y PRs (como `pallets/click` con +1700 issues), el rate limit se agota rápidamente y la sincronización queda incompleta.

**Con token**: Sincronización completa sin problemas. Se recomienda para uso regular.

#### Crear un token de GitHub

1. Ir a [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens)
2. Click en **Generate new token (classic)**
3. Seleccionar permisos de lectura:
   - `repo` (solo si necesitas repos privados)
   - `public_repo` (para repos públicos)
4. Copiar el token generado
5. Agregarlo al archivo `.env`:
   ```
   GITHUB_TOKEN=tu_token_aqui
   ```

---

## Endpoints de la API

### Repositories

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/api/v1/repositories` | Listar todos los repositorios sincronizados |
| `GET` | `/api/v1/repositories/{owner}/{repository}` | Obtener un repositorio específico |
| `POST` | `/api/v1/repositories/{owner}/{repository}/sync` | Sincronizar un repositorio desde GitHub |

### Métricas

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/api/v1/repositories/{owner}/{repository}/activity` | Métricas de actividad (commits por día/semana/mes) |
| `GET` | `/api/v1/repositories/{owner}/{repository}/contributors` | Estadísticas de colaboradores |
| `GET` | `/api/v1/repositories/{owner}/{repository}/issues` | Métricas de issues (abiertas, cerradas, tiempo promedio) |
| `GET` | `/api/v1/repositories/{owner}/{repository}/pull-requests` | Métricas de pull requests |
| `GET` | `/api/v1/repositories/{owner}/{repository}/languages` | Distribución de lenguajes |
| `GET` | `/api/v1/repositories/{owner}/{repository}/releases` | Información de releases |
| `GET` | `/api/v1/repositories/{owner}/{repository}/health` | Puntuación de salud del repositorio |
| `GET` | `/api/v1/repositories/{owner}/{repository}/statistics` | Estadísticas completas |

### Ejemplo de uso

**Sincronizar un repositorio:**
```bash
curl -X POST "http://localhost:8000/api/v1/repositories/facebook/react/sync"
```

**Obtener métricas de actividad:**
```bash
curl "http://localhost:8000/api/v1/repositories/facebook/react/activity"
```

**Obtener Health Score:**
```bash
curl "http://localhost:8000/api/v1/repositories/facebook/react/health"
```

---

## Componentes

### GitHub Client (`app/infrastructure/github/client.py`)

Cliente HTTP asíncrono para comunicarse con la API de GitHub:

- **Autenticación**: Soporte opcional con Personal Access Token
- **Paginación**: Obtención automática de todos los resultados (100 por página)
- **Rate Limits**: Detección y manejo de límites de uso
- **Reintentos**: Hasta 3 reintentos con backoff exponencial (via tenacity)
- **Errores**: Excepción personalizada `GitHubClientError` con status_code y message

**Solo este componente se comunica con GitHub.** Ningún otro módulo depende directamente de la API de GitHub.

### Repository Layer (por dominio)

Capa de acceso a datos con operaciones CRUD:

- `get_by_repository()`: Obtiene todos los registros de un repositorio
- `upsert()` / `upsert_batch()`: Inserta o actualiza (verifica existencia por `github_id`)

### Service Layer (por dominio)

Lógica de negocio y procesamiento:

- **RepositoryService**: Orquesta la sincronización completa desde GitHub
- **CommitService**: Calcula actividad con Pandas (commits por día/semana/mes, tendencia)
- **ContributorService**: Calcula porcentaje de participación
- **IssueService**: Calcula tiempo promedio de resolución
- **PullRequestService**: Calcula tiempo promedio de merge
- **ReleaseService**: Calcula frecuencia entre releases
- **LanguageService**: Calcula distribución de lenguajes

### Health Score System (`app/health_score/`)

Sistema extensible de puntuación de salud (0-100):

| Factor | Peso | Qué mide |
|---|---|---|
| `CommitFrequencyFactor` | 20% | Commits por día |
| `RecentActivityFactor` | 20% | Días desde último commit |
| `ContributorDiversityFactor` | 15% | Número de contribuidores |
| `ReleaseFrequencyFactor` | 15% | Días promedio entre releases |
| `IssueResolutionFactor` | 15% | Horas promedio para cerrar issues |
| `CommunityEngagementFactor` | 15% | Stars y forks |

Para agregar un nuevo factor:
```python
from app.health_score.factors.base import HealthFactor

class MiFactor(HealthFactor):
    def name(self) -> str:
        return "mi_factor"

    def weight(self) -> float:
        return 0.1

    def compute(self, context: dict) -> float:
        # Tu lógica de cálculo
        return 0.8

# Registrar el factor
calculator = HealthScoreCalculator()
calculator.register_factor(MiFactor())
```

---

## Testing

### Ejecutar todas las pruebas

```bash
pytest -v
```

### Ejecutar tests específicos

```bash
# Tests de un dominio específico
pytest tests/test_analytics.py::TestCommitService -v

# Tests de un factor del Health Score
pytest tests/test_analytics.py::TestHealthScoreFactors -v

# Tests del Health Score Calculator
pytest tests/test_analytics.py::TestHealthScoreCalculator -v
```

### Cobertura de código

```bash
pip install pytest-cov
pytest --cov=app --cov-report=html
```

---

## CI/CD

### GitHub Actions

El pipeline ejecuta automáticamente:

1. **Lint**: Análisis estático con Ruff y verificación de tipos con MyPy
2. **Test**: Ejecución de pruebas automatizadas con Pytest

### Configurar el workflow

El archivo `.github/workflows/ci.yml` se ejecuta en:
- Push a la rama `main`
- Pull requests a la rama `main`

---

## Roadmap

### Foco actual
- API REST con métricas básicas
- Sincronización desde GitHub
- Health Score
- Arquitectura por dominios

### Mejoras futuras
- Comparación entre repositorios
- Snapshots históricos
- Sincronización programada
- Dashboard web
- Gráficos interactivos
- Integración con BigQuery
- Procesos ETL
- Machine Learning
- Predicción de tendencias
- Recomendaciones sobre repositorios

---

## Licencia

MIT
