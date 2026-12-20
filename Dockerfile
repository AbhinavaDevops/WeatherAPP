# 1. Start from an official, lightweight Python base image

FROM python:3.12.16-bookworm

# 2. Prevent Python from buffering stdout/stderr (so logs show immediately)

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 3. Set the working directory inside the container

WORKDIR /app

# 4. Copy only requirements first to leverage Docker layer caching

COPY requirements.txt .

# 5. Install Python dependencies

RUN  pip install --no-cache-dir -r requirements.txt

# 6. Copy the rest of your application code

COPY app.py .

# 7. Expose the port Flask listens on

EXPOSE 5000

# 8. Start the application

CMD ["python", "app.py"]


