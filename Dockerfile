# Ambiente da prova: Python 3.10 + JDK 17 + bibliotecas fixadas em requirements.txt
FROM python:3.10-slim-bookworm

# JDK 17 (exigido pelo Spark) e procps (o Spark chama `ps`). Sem recomendados, para a imagem ficar enxuta.
RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless procps \
    && ln -s /usr/lib/jvm/java-17-openjdk-* /usr/lib/jvm/java-17 \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17 \
    PATH="/usr/lib/jvm/java-17/bin:${PATH}" \
    SPARK_LOCAL_IP=127.0.0.1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x run.sh
