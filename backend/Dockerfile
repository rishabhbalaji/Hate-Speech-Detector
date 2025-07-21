# --- Stage 1: The Builder ---
FROM python:3.11-slim AS builder

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python models/download_hf_generative.py


# --- Stage 2: The Final Image ---
FROM python:3.11-slim

WORKDIR /app

# Copy the installed Python packages from the builder stage
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# --- THIS IS THE ESSENTIAL LINE YOU MUST ADD ---
# Copy the executables (like uvicorn) installed by pip
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy the application code AND the downloaded models from the builder stage
COPY --from=builder /app /app

# Tell Cloud Run which port the application will be listening on
ENV PORT=8080

# Expose the port to the outside world
EXPOSE 8080

# --- NOTE: Reverted to the clean, final command ---
# The command to run your application using Uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]