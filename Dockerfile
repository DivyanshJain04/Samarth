# Use the official Python 3.11 image as the base
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV HF_HOME=/app/cache

# Ensure the cache directory is writable
RUN mkdir -p /app/cache && chmod -R 777 /app/cache
WORKDIR /app

# Copy the application files to the container
COPY . /app


# Install system dependencies for Python packages (if needed)
RUN apt-get update && apt-get install -y gcc && apt-get clean

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Expose the port FastAPI will run on
EXPOSE 8000

# Command to run the FastAPI app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860", "--reload"]
