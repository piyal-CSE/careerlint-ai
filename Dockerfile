FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 CAREERLINT_MODE=demo CAREERLINT_DB=/data/careerlint-private.sqlite3
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 careerlint && mkdir /data && chown careerlint:careerlint /data
COPY . /app
USER careerlint
EXPOSE 8000
CMD ["python", "run.py", "--host", "0.0.0.0"]
