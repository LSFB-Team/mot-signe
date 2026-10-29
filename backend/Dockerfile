FROM python:3.13-slim-bookworm

WORKDIR /app

COPY ./requirements.txt /app/requirements.txt

# Install dependencies
# -- FFMPEG is used to convert video files to other formats
# -- GIFSICLE is used to optimize the GIF images from FFMPEG, and thus obtain smaller files.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg gifsicle \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir --upgrade -r /app/requirements.txt

COPY ./app ./app
COPY ./static ./static

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80", "--proxy-headers", "--forwarded-allow-ips", "*"]