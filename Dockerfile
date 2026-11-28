FROM --platform=$BUILDPLATFORM python:3.13.14-slim-trixie AS build

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app

WORKDIR /app/helv_test
COPY requirements.txt /tmp/requirements.txt
COPY docker/requirements.txt /tmp/requirements-docker.txt
# Dependencies are pure Python. A native build stage also serves cross-platform builds.
RUN python -m pip install --no-cache-dir --only-binary=:all: --platform any \
    --target /app/packages -r /tmp/requirements.txt -r /tmp/requirements-docker.txt

COPY helv_test/ /app/helv_test/
COPY helvetic/ /app/helvetic/
RUN PYTHONPATH=/app:/app/packages python manage.py collectstatic --noinput \
    && mkdir /data \
    && chown 10001:10001 /data \
    && chmod 700 /data

FROM python:3.13.14-slim-trixie
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app:/app/packages \
    DJANGO_SETTINGS_MODULE=helv_test.production
WORKDIR /app/helv_test
COPY --from=build /app/ /app/
COPY --from=build --chown=10001:10001 --chmod=700 /data/ /data/
COPY --chmod=755 docker/entrypoint.sh /usr/local/bin/helvetic-entrypoint

USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=5m --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "from urllib.request import Request, urlopen; print(urlopen(Request('http://127.0.0.1:8000/scale/validate', headers={'Host':'aria.fitbit.com'}), timeout=3).read().decode())"]
ENTRYPOINT ["helvetic-entrypoint"]
CMD ["python", "-m", "gunicorn", "--bind=0.0.0.0:8000", "--workers=1", "--threads=2", "--no-control-socket", "helv_test.wsgi:application"]
