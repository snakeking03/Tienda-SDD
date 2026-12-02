#!/usr/bin/env bash
# Auditoría completa. Ejecutar desde la raíz del proyecto con el entorno de
# Python activado:  bash test-ciberseguridad/auditar.sh
# No ejecuta ningún modelo de inteligencia artificial.
set -uo pipefail
cd "$(dirname "$0")/.."
fallos=0

paso() { echo; echo "== $1"; }
comprobar() { "$@" || fallos=$((fallos + 1)); }

paso "1. Análisis estático de Python con Bandit"
comprobar bandit -q -r backend modelo marketing -x "*/migrations/*"

paso "2. Dependencias de Python con pip-audit"
for archivo in backend/requirements.txt modelo/requirements.txt marketing/requirements.txt; do
  comprobar pip-audit -r "$archivo" --progress-spinner off
done

paso "3. Dependencias de JavaScript con npm audit"
(cd frontend && comprobar npm audit --audit-level=low)

paso "4. Configuración de producción con check --deploy"
(
  cd backend
  DJANGO_ENTORNO=produccion DJANGO_DEBUG=false \
  DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(64))')" \
  DJANGO_ADMIN_URL="panel-$(python -c 'import secrets; print(secrets.token_hex(6))')/" \
  DJANGO_ALLOWED_HOSTS=ejemplo.es MYSQL_CONTRASENA=sin-uso \
  python manage.py check --deploy --fail-level WARNING
) || fallos=$((fallos + 1))

paso "5. Pruebas de acceso, inyección, límite de intentos y cabeceras"
(cd test-ciberseguridad && comprobar python -m pytest -q -p no:cacheprovider)

echo
if [ "$fallos" -eq 0 ]; then echo "Auditoría superada."; else echo "Auditoría con $fallos pasos fallidos."; fi
exit "$fallos"
