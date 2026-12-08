# Sanal cihaz imajı. Apple Silicon (arm64) üzerinde derlenir; Raspberry Pi 5 de arm64
# olduğu için aynı imaj emülasyonsuz çalışır.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/srv

WORKDIR /srv

# Bağımlılıklar önce: kod değişince bu katman önbellekten gelir
COPY app/requirements.txt app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt

COPY app app
COPY drivers drivers
COPY content content

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
