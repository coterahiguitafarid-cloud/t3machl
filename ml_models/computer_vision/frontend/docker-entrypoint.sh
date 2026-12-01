#!/bin/sh
set -e

export PORT="${PORT:-80}"

API_URL="${API_URL:-}"
cat > /usr/share/nginx/html/config.js <<EOF
window.API_BASE = "${API_URL}";
EOF

envsubst '$PORT' < /etc/nginx/conf.d/default.conf.template > /etc/nginx/conf.d/default.conf

exec nginx -g 'daemon off;'