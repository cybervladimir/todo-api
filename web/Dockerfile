FROM nginxinc/nginx-unprivileged:1.31-alpine3.24

USER root
RUN apk upgrade --no-cache

COPY --chown=nginx:nginx nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=nginx:nginx index.html /usr/share/nginx/html/index.html

USER nginx

EXPOSE 8080
