FROM python:3.10-slim

WORKDIR /app

COPY serving/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY scripts /app/scripts
COPY artifacts /app/artifacts
COPY data /app/data
COPY serving /app/serving

# Expose port
EXPOSE 8000

CMD ["uvicorn", "serving.api:app", "--host", "0.0.0.0", "--port", "8000"]
