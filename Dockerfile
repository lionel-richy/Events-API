FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.16 /uv /usr/local/bin/uv


WORKDIR /app
COPY requirements.txt .
RUN uv pip install --system -r requirements.txt

COPY . .
EXPOSE 5000
CMD ["python", "-m", "flask", "--app", "app:create_app","run","--host=0.0.0.0", "--port=5000"]

