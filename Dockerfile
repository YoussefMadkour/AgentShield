FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/ backend/
COPY sample_skills/ sample_skills/
COPY skills/ skills/
COPY commands/ commands/

# Create data directory
RUN mkdir -p /app/data

ENV DATABASE_URL=sqlite:///app/data/agentshield.db
ENV PYTHONUNBUFFERED=1

EXPOSE 8001

CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8001"]
