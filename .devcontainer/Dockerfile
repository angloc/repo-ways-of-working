FROM python:3.13
ENV DEDICATED_ENVIRONMENT=1
WORKDIR /workspace
COPY Makefile pyproject.toml uv.lock ./
RUN make install
