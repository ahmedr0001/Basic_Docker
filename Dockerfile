from ubuntu:24.04
RUN apt update && apt install nginx -y && rm -rf /var/lib/apt/lists/*
