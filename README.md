# repo-api-fastapi

Backend REST API con FastAPI para autenticación y gestión de usuarios.

## Stack
- FastAPI 0.110
- SQLAlchemy 2.0 (ORM)
- SQLite (dev) / PostgreSQL (prod)
- Pydantic v2 (validación)
- JWT con python-jose
- Bcrypt para passwords
- Pytest + httpx (testing)

## Épicas Jira relacionadas
| Epic | Stories |
|------|---------|
| EPIC-4: API Backend | Config base, CRUD usuarios, Modelos |
| EPIC-1: Autenticación | Login API, Registro API, JWT |
| EPIC-6: Testing | Tests unitarios auth y users |

## Instalación
```bash
cp .env.example .env
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Endpoints
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | /auth/register | Registro de usuario |
| POST | /auth/login | Login → JWT |
| GET | /users/ | Listar usuarios |
| GET | /users/{id} | Obtener usuario |
| PUT | /users/{id} | Actualizar usuario |
| DELETE | /users/{id} | Eliminar usuario |
| GET | /health | Estado del servicio |
| GET | /docs | Swagger UI |

## Tests
```bash
pytest app/tests/ -v
```

## Estructura
```
app/
├── core/        # config.py, database.py, security.py
├── models/      # user.py (SQLAlchemy)
├── schemas/     # user.py, auth.py (Pydantic)
├── services/    # user_service.py
├── routers/     # auth.py, users.py
├── tests/       # test_auth.py, test_users.py
└── main.py
```
