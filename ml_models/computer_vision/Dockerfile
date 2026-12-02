# syntax=docker/dockerfile:1
# Frontend estático del detector de rostros (OpenCV.js en navegador)
FROM nginx:alpine

ENV PORT=80

COPY index.html /usr/share/nginx/html/index.html
COPY faces.jpg /usr/share/nginx/html/faces.jpg
COPY haarcascade_frontalface_default.xml /usr/share/nginx/html/haarcascade_frontalface_default.xml
COPY nginx.conf.template /etc/nginx/conf.d/default.conf.template
COPY docker-entrypoint.sh /docker-entrypoint.sh

RUN chmod +x /docker-entrypoint.sh

EXPOSE 80

ENTRYPOINT ["/docker-entrypoint.sh"]
