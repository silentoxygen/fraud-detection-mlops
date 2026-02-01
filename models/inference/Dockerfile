FROM python:3.8-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY models/inference/inference.py .
COPY models/inference/ .

CMD ["python", "inference.py"]