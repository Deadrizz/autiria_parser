FROM python:3.12-slim

RUN apt-get update \
  && apt-get install -y --no-install-recommends \
     cron postgresql-client \
     build-essential libpq-dev \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app


COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt


COPY . /app

RUN chmod +x /app/scheduler/entrypoint.sh

ENTRYPOINT ["/app/scheduler/entrypoint.sh"]