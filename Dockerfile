FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mei ./mei
COPY experiments ./experiments
COPY dashboard ./dashboard

EXPOSE 8050
CMD ["python", "dashboard/app.py"]