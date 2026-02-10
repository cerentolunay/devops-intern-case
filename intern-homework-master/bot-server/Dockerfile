FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=120 --retries=10 -r requirements.txt


COPY app.py .

EXPOSE 5003
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5003"]


