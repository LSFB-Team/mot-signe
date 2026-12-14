FROM python:3.13-slim-bookworm

WORKDIR /app

# ffmpeg / ffprobe: conversions. gifsicle: GIF optimization (smaller files).
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg gifsicle \
    && rm -rf /var/lib/apt/lists/*

COPY ./requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY ./app ./app

RUN useradd --create-home media
USER media

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
