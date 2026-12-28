FROM python:3.11.13-slim-bookworm
WORKDIR /project
RUN apt-get update && apt-get install -y --no-install-recommends curl procps && apt-get clean
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY . .
RUN bash scripts/jars.sh && bash scripts/kafka-jars.sh
ENV SPARK_LOCAL_IP=127.0.0.1
CMD ["uvicorn","backend.app:app","--host","0.0.0.0"]
