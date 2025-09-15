ARG REGISTRY
ARG IMAGE
#FROM $REGISTRY/$IMAGE
FROM public.ecr.aws/s5z6s7v5/python-base:latest
ARG GIT_TOKEN

LABEL maintainer = "bikash.saud.treeleaf@gmail.com"
LABEL description="PY-PDF-PROCESSOR Service"
LABEL version="1.0"
LABEL vendor="Treeleaf"

ARG GRPC_HEALTH_PROBE_VERSION=v0.3.2
ENV GIT_TOKEN=$GIT_TOKEN
ENV GRPC_HEALTH_PROBE_VERSION=$GRPC_HEALTH_PROBE_VERSION

# Install grpc-health-probe
RUN wget -qO/bin/grpc_health_probe https://github.com/grpc-ecosystem/grpc-health-probe/releases/download/${GRPC_HEALTH_PROBE_VERSION}/grpc_health_probe-linux-amd64 && \
    chmod +x /bin/grpc_health_probe

WORKDIR /app
RUN mkdir -p /data
COPY . /app

# Install dependencies
RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys 8B57C5C2836F4BEB
RUN apt-get update --allow-releaseinfo-change

# Install Python dependencies
RUN cd /app && pip install -r requirements.txt

ENV PYTHONPATH=/app

# Expose the port dynamically based on the SERVICE_PORT
EXPOSE ${SERVICE_PORT:-8002}

CMD ["python", "docmintservice/main.py"]
