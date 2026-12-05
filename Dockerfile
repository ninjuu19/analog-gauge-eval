# Reproducible environment for the analog meter reading evaluation.
#
#   docker build -t analogg .
#   docker run --rm analogg                               # mock pipeline, no key needed
#   docker run --rm analogg python validate.py            # unit tests + mutation check
#   docker run --rm -e ANTHROPIC_API_KEY analogg python run_pipeline.py --adapter anthropic
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# DejaVu Sans is the dial font on Linux (Arial is used on Windows when present).
RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "run_pipeline.py"]
