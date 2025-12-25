FROM python:3.10-slim

WORKDIR /app

COPY reporting/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY reporting /app/reporting
COPY data /app/data

# Initial run handled in CMD to allow debugging
# RUN python reporting/project.py

# Expose Evidently UI port
EXPOSE 8001

# Start UI
CMD ["sh", "-c", "python reporting/project.py && evidently ui --workspace /app/reporting/workspace --port 8001 --host 0.0.0.0"]
