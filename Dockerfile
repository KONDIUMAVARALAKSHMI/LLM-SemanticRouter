# Dockerfile for the LLM Prompt Router
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies first (for Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the project source
COPY . .

# Create the logs directory
RUN mkdir -p logs

# Default: run the interactive CLI
CMD ["python", "main.py"]
