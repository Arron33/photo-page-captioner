# CPU-only image (Docker on a Mac can't reach the Apple GPU). Works on arm64 and x86.
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src HF_HOME=/models/hf HF_HUB_OFFLINE=1
WORKDIR /app
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY scripts ./scripts
# Photos, outputs and model weights are mounted from the host; models are downloaded once
# on the host (see README) and the container runs with no network.
ENTRYPOINT ["python"]
CMD ["scripts/caption.py", "--help"]
