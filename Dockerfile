FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home appuser
COPY relay.py .
USER appuser
EXPOSE 10000
CMD ["sh","-c","exec uvicorn relay:app --host 0.0.0.0 --port ${PORT:-10000} --no-access-log --log-level warning"]
