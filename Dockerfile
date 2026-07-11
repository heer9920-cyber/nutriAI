FROM python:3.10-slim

WORKDIR /app

# Copy requirements first to leverage caching
COPY backend/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Expose the default port
EXPOSE 5000

# Start Flask via Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "backend.app:app"]
