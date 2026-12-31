FROM python:3.12-alpine AS builder

WORKDIR /build
COPY LICENSE ./
COPY spec/ ./spec/
COPY web/ ./web/
COPY packages/python/ ./packages/python/

RUN pip install --no-cache-dir --upgrade pip build \
    && python packages/python/scripts/sync_spec.py \
    && python -m build packages/python --wheel --outdir /dist

FROM python:3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LISTEN_HOST=0.0.0.0 \
    LISTEN_PORT=8787 \
    MODELS_CACHE_TTL=300

COPY --from=builder /dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl \
    && rm -rf /tmp/*.whl \
    && adduser -D -H -u 10001 proxy

USER 10001:10001
EXPOSE 8787

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8787/health', timeout=3)" || exit 1

ENTRYPOINT ["codexcat"]
CMD ["serve"]
