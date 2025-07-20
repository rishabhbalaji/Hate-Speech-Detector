# --- Stage 1: The Builder ---
# Use a slim version of Python for a smaller base image
FROM python:3.11-slim AS builder

# Set the working directory inside the container
WORKDIR /app

# Copy only the requirements file first to leverage Docker's layer caching
# --- UPDATED --- (No longer needs 'backend/' prefix)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all your backend application code into the container
# --- UPDATED --- (The '.' copies everything from the current directory)
COPY . .

# Run the download script to fetch and save the models inside the build stage.
RUN python models/download_hf_generative.py


# --- Stage 2: The Final Image ---
# Start from the same clean, slim base image
FROM python:3.11-slim

# Set the working directory
WORKDIR /app

# Copy the installed Python packages from the builder stage
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# Copy the application code AND the downloaded models from the builder stage
COPY --from=builder /app /app

# Tell Cloud Run which port the application will be listening on
ENV PORT=8080

# Expose the port to the outside world
EXPOSE 8080

# The command to run your application using Uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]