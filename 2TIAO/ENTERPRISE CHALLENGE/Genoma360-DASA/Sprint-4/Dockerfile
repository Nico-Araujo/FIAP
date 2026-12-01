FROM node:22-bookworm-slim AS frontend
WORKDIR /frontend
COPY src/frontend/package.json src/frontend/pnpm-lock.yaml ./
RUN npm install -g pnpm@10.34.3 && pnpm install --frozen-lockfile
COPY src/frontend/ ./
RUN pnpm run build

FROM python:3.12-slim
WORKDIR /app
COPY config/requirements.txt ./config/requirements.txt
RUN pip install --no-cache-dir -r config/requirements.txt
COPY src/ ./src/
COPY --from=frontend /frontend/dist ./src/frontend/dist/
RUN useradd --create-home genoma && mkdir -p /app/.runtime && chown -R genoma:genoma /app
USER genoma
ENV HOST=0.0.0.0 PORT=8000 LLM_PROVIDER=mock ANONYMIZED_TELEMETRY=False
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.getenv('PORT','8000')+'/health/ready', timeout=4)"
CMD ["python", "-m", "src.scripts.servir"]
