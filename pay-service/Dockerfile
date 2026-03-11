FROM python:3.11-slim
WORKDIR /app
RUN mkdir -p /app/data
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8009
CMD ["sh", "-c", "python manage.py migrate --no-input && python manage.py loaddata initial_payment_methods.json || true && python manage.py runserver 0.0.0.0:8009"]
