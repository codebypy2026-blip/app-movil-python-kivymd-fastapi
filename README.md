# App móvil con Python, KivyMD y FastAPI

Proyecto educativo completo con interfaz móvil, API REST, autenticación mediante
tokens y almacenamiento SQLite. Este repositorio acompaña el curso publicado por
CODEBYPY en YouTube.

## Características

- Registro e inicio de sesión.
- Contraseñas protegidas mediante PBKDF2-HMAC-SHA256.
- Tokens firmados y rutas protegidas.
- Perfil con ubicación, zona horaria y hora local.
- Interfaz oscura con navegación inferior.
- Documentación interactiva de FastAPI.

## Estructura

- `main.py`: entrada del cliente móvil.
- `frontend/`: interfaz KivyMD y cliente HTTP.
- `backend/`: API FastAPI, autenticación y SQLite.

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows, activa el entorno con:

```powershell
.venv\Scripts\activate
```

## Ejecución

Terminal 1 (API):

```bash
source .venv/bin/activate
export APP_SECRET_KEY="una-clave-larga-y-privada"
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8765
```

Terminal 2 (app):

```bash
source .venv/bin/activate
export API_BASE_URL="http://127.0.0.1:8765"
python main.py
```

Usuario inicial: `demo@example.com` / `demo1234`.

La base de datos `backend/app.db` no se distribuye. Se crea automáticamente la
primera vez que se inicia la API, junto con el usuario de demostración.

La pantalla **Crear cuenta** solicita correo, contraseña y confirmación. Los
datos iniciales del perfil se generan automáticamente. Al completar el registro,
la API devuelve un token y la aplicación inicia la sesión.

Endpoints de autenticación:

- `POST /auth/register`: crea una cuenta nueva.
- `POST /auth/login`: inicia sesión y devuelve un token.
- `GET /users/me`: devuelve el perfil del usuario autenticado.

En un móvil real, `API_BASE_URL` debe usar la IP LAN del computador, por ejemplo
`http://192.168.1.50:8765`. La documentación interactiva queda en
`http://127.0.0.1:8765/docs`.

## Estado de la API

El endpoint `GET /health` comprueba que la API responde y que puede ejecutar una
consulta en SQLite:

```bash
curl http://127.0.0.1:8765/health
```

Cuando ambos servicios funcionan devuelve:

```json
{"status":"ok","database":"connected"}
```

Si SQLite no está disponible, devuelve el código HTTP `503`.

## Configuración

Copia `.env.example` o utiliza sus variables como referencia. No publiques una
clave real en GitHub. Para producción debes reemplazar `APP_SECRET_KEY`, usar
HTTPS y almacenar la sesión de forma segura en el dispositivo.

## Licencia y uso

Código publicado con fines educativos. Puedes estudiarlo y adaptarlo para tus
propios proyectos.
