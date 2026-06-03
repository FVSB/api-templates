# FastAPI Microservice Template

**Production-ready FastAPI microservice template with hexagonal architecture**

Use this template to quickly bootstrap new Python microservices with best practices built-in.

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com/)
[![Hexagonal Architecture](https://img.shields.io/badge/architecture-hexagonal-orange.svg)](https://alistair.cockburn.us/hexagonal-architecture/)

## Agent Workflow

AI coding agents must start from [AGENTS.md](AGENTS.md). The template requires Codegraph-first exploration, Spec-Driven Development for non-trivial work, and standards registration through [docs/standards/index.yml](docs/standards/index.yml).

---

## 🚀 Quick Start (GitHub Template)

### Option 1: Use as GitHub Template

1. **Click "Use this template"** button on GitHub
2. **Clone** your new repository
3. **Install dependencies**:
   ```bash
   uv sync
   ```
4. **Run the service**:
   ```bash
   poe run
   ```
5. **Test the API**: Open http://localhost:8080/docs

### Option 2: Clone Directly

```bash
git clone https://github.com/YOUR_ORG/service-template.git my-new-service
cd my-new-service
rm -rf .git
git init
uv sync
poe run
```

---

## 🧰 Development Container

This repository includes a ready-to-use Dev Container in `.devcontainer/`.

1. Install the VS Code extension **Dev Containers**.
2. Open the project in VS Code.
3. Run **Dev Containers: Reopen in Container** from Command Palette.
4. Wait for the post-create step to finish (`uv sync` with dev dependencies).

After the container is ready:

```bash
poe run
```

The API will be available at http://localhost:8080/docs

## ✨ Features

- ✅ **Hexagonal Architecture** (Ports & Adapters)
- ✅ **Dependency Injection** with `dependency-injector`
- ✅ **Type-safe DTOs** with Pydantic v2
- ✅ **Full CRUD example** (Items endpoint)
- ✅ **Docker & docker-compose** ready
- ✅ **GitHub Actions CI/CD** (tests, linting, security)
- ✅ **Health checks** (`/health`, `/ready`)
- ✅ **API documentation** (OpenAPI/Swagger)
- ✅ **Testing setup** (pytest, coverage >80%)
- ✅ **Code quality** (Ruff linter, Bandit security scan)
- ✅ **Zero proprietary dependencies**

---

## 📁 Project Structure

```
src/
├── domain/                    # Business logic (pure Python)
│   ├── models/                # DTOs and exceptions
│   │   ├── item.py           # Item*, ItemCreate, ItemUpdate, ItemListResponse
│   │   └── exceptions.py     # Domain exceptions
│   └── services/              # Business logic services
│       └── item_service.py   # ItemService (CRUD operations)
│
├── adapters/                  # External interfaces
│   └── controllers/           # HTTP REST endpoints
│       ├── item_controller.py    # CRUD endpoints
│       └── health_controller.py  # Health checks
│
├── containers.py              # Dependency Injection
└── main.py                    # FastAPI app factory

tests/unit/                    # Mirror structure of src/
docs/                          # Architecture documentation
.github/workflows/             # CI/CD pipelines
```

---

## 🎯 Example Usage

### Create an Item

```bash
curl -X POST http://localhost:8080/items/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Item",
    "description": "Example item",
    "price": 99.99,
    "is_active": true
  }'
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "My Item",
  "description": "Example item",
  "price": 99.99,
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### List Items

```bash
curl http://localhost:8080/items/?offset=0&limit=10
```

### Get Item by ID

```bash
curl http://localhost:8080/items/{item_id}
```

### Update Item

```bash
curl -X PUT http://localhost:8080/items/{item_id} \
  -H "Content-Type: application/json" \
  -d '{"price": 149.99}'
```

### Delete Item

```bash
curl -X DELETE http://localhost:8080/items/{item_id}
```

---

## 🛠️ Development Commands

| Command       | Description                           |
|---------------|---------------------------------------|
| `poe run`     | Start server locally (port 8080)      |
| `poe test`    | Run tests with coverage               |
| `poe pylint`  | Run Ruff linter                       |
| `poe bandit`  | Run Bandit security scan              |
| `poe dev`     | Install dev dependencies              |

---

## 🏗️ Customizing the Template

### 1. Rename "Item" to Your Entity

Replace `Item` with your domain entity (e.g., `Product`, `User`, `Order`):

```bash
# Example: Rename Item to Product
find src -type f -exec sed -i 's/Item/Product/g' {} +
find src -type f -exec sed -i 's/item/product/g' {} +
mv src/domain/models/item.py src/domain/models/product.py
mv src/domain/services/item_service.py src/domain/services/product_service.py
mv src/adapters/controllers/item_controller.py src/adapters/controllers/product_controller.py
```

### 2. Add New Fields to Your Model

Edit `src/domain/models/item.py`:

```python
class ItemBase(BaseModel):
    name: str = Field(...)
    description: str | None = None
    price: float = Field(...)
    is_active: bool = True
    # Add your fields here
    category: str = Field(...)
    stock: int = Field(default=0, ge=0)
```

### 3. Add Database Persistence

See [docs/EXTENDING.md](docs/EXTENDING.md) for guide on adding PostgreSQL/ORM.

### 4. Add Authentication

Example with FastAPI Security:

```python
from fastapi.security import HTTPBearer

security = HTTPBearer()

@router.get("/items/", dependencies=[Depends(security)])
async def list_items(...):
    # ...
```

---

## 🐳 Docker Deployment

### Build & Run

```bash
docker build -t my-service .
docker run -p 8080:8080 my-service
```

### Or use docker-compose

```bash
docker-compose up
```

---

## 📊 Cookiecutter Analysis

### ❓ Should I convert this to Cookiecutter?

**Complejidad**: ⭐⭐⭐ (Media)

#### Pros de Cookiecutter
✅ Variables configurables (`{{cookiecutter.service_name}}`)
✅ Generación automática con diferentes configuraciones
✅ Hooks pre/post-gen para setup automático
✅ Reutilizable para múltiples proyectos

#### Contras de Cookiecutter
❌ Requiere estructura adicional (`cookiecutter.json`, hooks)
❌ Curva de aprendizaje para maintainers
❌ Más difícil de testear cambios
❌ Variables en todos los archivos (pyproject.toml, README, etc.)

#### Recomendación

**Para AHORA**: ✅ **Usar como GitHub Template**
- Más simple
- Click en "Use this template" y listo
- Find/replace manual para renombrar
- Fácil de mantener

**Para FUTURO**: ⏭️ **Migrar a Cookiecutter** cuando:
- Tengas >5 servicios usando este template
- Necesites muchas variaciones (con/sin DB, con/sin auth, etc.)
- Quieras automatizar completamente el setup

#### Esfuerzo estimado para Cookiecutter

| Tarea | Tiempo Estimado |
|-------|----------------|
| Crear `cookiecutter.json` | 30 min |
| Convertir archivos a templates | 1-2 horas |
| Crear hooks (pre/post gen) | 1 hora |
| Testing y ajustes | 2-3 horas |
| **TOTAL** | **~5-7 horas** |

### Ejemplo de `cookiecutter.json` (si decides migrar)

```json
{
  "project_name": "My Service",
  "project_slug": "{{ cookiecutter.project_name.lower().replace(' ', '_') }}",
  "description": "Service description",
  "author": "Your Name",
  "python_version": "3.12",
  "use_database": ["no", "postgresql", "sqlite"],
  "use_auth": ["no", "jwt", "oauth2"],
  "entity_name": "Item",
  "entity_name_plural": "Items"
}
```

---

## 🧪 Testing

```bash
# Run all tests
poe test

# Run specific test
uv run pytest tests/unit/domain/services/test_item_service.py -v

# Coverage report in htmlcov/index.html
```

---

## 📚 Documentation

- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)**: Hexagonal architecture explained
- **[EXTENDING.md](docs/EXTENDING.md)**: How to add databases, auth, external APIs
- **[Standards](docs/standards/)**: Coding standards and patterns

---

## 🤝 Contributing

Contributions welcome! Ensure:
- ✅ Tests pass (`poe test`)
- ✅ Linting passes (`poe pylint`)
- ✅ Security scan passes (`poe bandit`)
- ✅ Coverage >80%

---

## 📄 License

MIT License - use this template freely for your projects.

---

## 🔗 Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)
- [Pydantic v2](https://docs.pydantic.dev/)
- [UV Package Manager](https://github.com/astral-sh/uv)
- [Cookiecutter](https://cookiecutter.readthedocs.io/) (for future migration)
