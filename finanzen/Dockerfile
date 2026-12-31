FROM python:3.13-alpine
LABEL io.hass.type="app" io.hass.arch="amd64|aarch64"
COPY server.py /app/server.py
COPY web /app/web
ENV PYTHONUNBUFFERED=1
CMD ["python3", "/app/server.py"]
