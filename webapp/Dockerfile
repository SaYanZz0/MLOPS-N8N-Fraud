FROM python:3.10-slim

WORKDIR /app

COPY webapp/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY webapp /app/webapp

# Expose Streamlit port
EXPOSE 8501

CMD ["streamlit", "run", "webapp/api.py", "--server.address", "0.0.0.0"]
