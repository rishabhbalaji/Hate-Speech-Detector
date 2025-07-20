# File: backend/Dockerfile

# Use an official slim Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file first to leverage Docker's caching
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your backend application code into the container
COPY . .

# Run your script to download the models. This bakes them into the image.
RUN python models/download_hf_generative.py

# Tell Docker what command to run when the container starts.
# Cloud Run expects the container to listen on port 8080 by default.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]