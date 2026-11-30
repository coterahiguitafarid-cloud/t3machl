#!/bin/sh
set -e

export PORT="${PORT:-80}"

# Generar config.js con la URL del backend (variable de entorno API_URL)
API_URL="${API_URL:-}"
cat > /usr/share/nginx/html/config.js <<EOF
window.API_BASE = "${API_URL}";
EOF

# Renderizar la plantilla de nginx con el puerto
envsubst '$PORT' < /etc/nginx/conf.d/default.conf.template > /etc/nginx/conf.d/default.conf

exec nginx -g 'daemon off;'