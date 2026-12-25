FROM python:3.13-slim

WORKDIR /app

COPY app.py .

RUN useradd --create-home --uid 10001 appuser
USER 10001:10001

CMD ["python", "app.py"]
