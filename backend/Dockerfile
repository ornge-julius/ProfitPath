# Runs the backend locally. Vercel does not use this file.
FROM python:3.12-slim

WORKDIR /app

# uvicorn is only needed outside Vercel, so it is installed here instead of in requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt uvicorn

COPY trades.py .
COPY models ./models

EXPOSE 8000

CMD ["uvicorn", "trades:app", "--host", "0.0.0.0", "--port", "8000"]
