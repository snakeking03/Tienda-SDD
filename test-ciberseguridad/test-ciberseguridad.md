# test-ciberseguridad

Auditan la infraestructura y el código.

## Archivos

1. **`auditar.sh`:** Bandit, `pip-audit`, `npm audit`, `check --deploy` y las pruebas de esta carpeta, en un solo paso.
2. **`test_acceso.py`:** acceso a recursos ajenos o pendientes, asignación de campos protegidos y ruta del administrador.
3. **`test_inyeccion.py`:** inyección en MySQL y operadores en MongoDB.
4. **`test_autenticacion.py`:** límite de intentos, token contra falsificación de peticiones y cookies.
5. **`test_cabeceras.py`:** cabeceras de seguridad y política de seguridad de contenido.
6. **`test_rutas.py`:** nombres, espacios de nombres y convertidores de `urls.py`.

## Uso

1. `bash test-ciberseguridad/auditar.sh`, desde la raíz del proyecto y con el entorno de Python activado.
2. Skill `security-review` de Claude Code sobre los cambios pendientes. Necesita un repositorio Git.

## Límites conocidos

1. `pip-audit` necesita compilar `mysqlclient`; sin las cabeceras de desarrollo de MySQL, usa `--no-deps --disable-pip` para el servidor.
2. `check --deploy` necesita `mysqlclient` instalado para cargar la configuración.
