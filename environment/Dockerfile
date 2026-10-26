FROM python:3.13-slim-bookworm
WORKDIR /app
COPY data /app/data
COPY engine.py /app/engine.py
COPY run_engine.py /app/run_engine.py
RUN chmod 755 /app/run_engine.py
