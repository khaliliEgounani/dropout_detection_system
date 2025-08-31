FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required for scientific packages
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libgomp1 \
    libblas-dev \
    liblapack-dev \
    libopenblas-dev \
    libhdf5-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip first
RUN pip install --upgrade pip

# Install numpy and other scientific packages first
RUN pip install --no-cache-dir numpy pandas scipy

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]