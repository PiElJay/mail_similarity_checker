# Use a lightweight Python 3.9 image as the base
FROM python:3.9-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the dependency file (requirements.txt) to the working directory
COPY requirements.txt .

# Install dependencies without using the cache to reduce image size
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the SentenceTransformer model and store it in cache
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('paraphrase-MiniLM-L6-v2')"

# Copy the entire application source code into the container
COPY . .

# Expose port 5000 to allow access to the application from the host
EXPOSE 5000

# Default command to run the application using uvicorn (a fast ASGI server)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000"]
