FROM python:3.12-slim

WORKDIR /app

# System libs: libsndfile1 (soundfile/librosa), libmagic1 (file typing).
# OpenCV uses the headless wheel and imageio ships its own ffmpeg, so no
# libGL/ffmpeg packages are required here.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libmagic1 \
    libsndfile1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Cache ML model weights on a mounted volume so they are not re-downloaded
# on every container restart.
ENV HF_HOME=/app/.cache/huggingface \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Run as a non-root user.
RUN useradd -m appuser && mkdir -p /app/data /app/.cache && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
    CMD curl -fsS http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
