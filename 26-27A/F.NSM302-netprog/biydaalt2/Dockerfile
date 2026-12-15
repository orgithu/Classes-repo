FROM python:3.13-slim

WORKDIR /app

COPY requirements-client.txt .
RUN pip install --no-cache-dir -r requirements-client.txt

COPY client.py .

CMD ["python", "client.py"]
