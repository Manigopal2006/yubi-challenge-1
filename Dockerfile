FROM python:3.12.8-slim-bookworm
WORKDIR /app
COPY src /app/src
COPY data /app/data
ENV PYTHONPATH=/app/src
CMD ["python", "-m", "bond_engine.cli"]
