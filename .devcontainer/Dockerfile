FROM python:3.15@sha256:df4a11766eb1fc814c2c6ee97f40f2b1344721187b8ba625cd4339577823c1c3
ENV DEDICATED_ENVIRONMENT=1
WORKDIR /workspace
COPY Makefile pyproject.toml uv.lock go.mod go.sum ./
RUN make install
