# syntax=docker/dockerfile:1
# Frontend estático del tasador de viviendas (nginx)
# Contexto de build: raíz del repositorio (machinelearning)
FROM nginx:alpine

ENV PORT=80

COPY ml_models/linear_regression/frontend/index.html /usr/share/nginx/html/index.html
COPY ml_models/linear_regression/frontend/config.js /usr/share/nginx/html/config.js
COPY ml_models/linear_regression/frontend/nginx.conf.template /etc/nginx/conf.d/default.conf.template
COPY ml_models/linear_regression/frontend/docker-entrypoint.sh /docker-entrypoint.sh

RUN chmod +x /docker-entrypoint.sh

EXPOSE 80

ENTRYPOINT ["/docker-entrypoint.sh"]