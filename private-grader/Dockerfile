FROM python:3.12-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends g++ openjdk-17-jdk-headless \
    && rm -rf /var/lib/apt/lists/*

COPY runners/ /opt/grader/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/work:/opt/grader \
    LANG=C.UTF-8
WORKDIR /work
USER 65534:65534
ENTRYPOINT ["python3", "/opt/grader/supervise.py"]
