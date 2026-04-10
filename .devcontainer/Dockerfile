ARG VARIANT=3.13
FROM mcr.microsoft.com/devcontainers/python:${VARIANT}

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN curl -Ls https://astral.sh/uv/install.sh | bash

ENV PATH="/root/.local/bin:${PATH}"

RUN cp /root/.local/bin/uv /usr/local/bin/uv

WORKDIR /workspaces
