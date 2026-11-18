FROM python:3.14-slim
WORKDIR /app
ENV POETRY_VIRTUALENVS_CREATE=false
# esto es para no crear pycache
ENV PYTHONDONTWRITEBYTECODE=1
RUN pip install --no-cache-dir poetry==2.4.3
COPY pyproject.toml poetry.lock ./
RUN poetry install --no-root --without test && rm -rf /root/.cache/pypoetry
COPY . .
CMD ["flask", "--app", "src.web:create_app()", "run", "--host", "0.0.0.0", "--port", "5000", "--debug"]