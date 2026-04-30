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
```

## Ejecución en Desarrollo
```bash
# Configurar variables de entorno
export SECRET_KEY=tu_secret_key_seguro  # Cambiar en producción
export DATABASE_URL=sqlite:///./test.db
export ACCESS_TOKEN_EXPIRE_MINUTES=30

# Iniciar servidor de desarrollo
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Producción
⚠️ **Importante para Producción**:
- Generar `SECRET_KEY` con `openssl rand -hex 32`
- Usar variable de entorno segura
- Habilitar HTTPS
- Configurar base de datos PostgreSQL
- Usar gestores de procesos como Gunicorn

```bash
# Ejemplo de ejecución en producción
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## Flujo de Autenticación (Ejemplo)
```bash
# 1. Registrar usuario
curl -X POST http://localhost:8000/auth/register \
     -H "Content-Type: application/json" \
     -d '{"username": "user", "email": "user@example.com", "password": "secure_pass"}'

# 2. Obtener token JWT
curl -X POST http://localhost:8000/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username": "user", "password": "secure_pass"}'
     # Respuesta: {"access_token": "...", "token_type": "bearer"}

# 3. Consumir endpoint protegido
curl -X GET http://localhost:8000/users/ \
     -H "Authorization: Bearer {token_obtenido}"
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