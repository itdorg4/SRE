FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

EXPOSE 8000

# Single worker + threads keeps the in-process metric registry consistent
# (multiple workers would each expose their own /metrics), while threads keep
# concurrent /slow requests from blocking the whole app.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "8", "app:app"]
