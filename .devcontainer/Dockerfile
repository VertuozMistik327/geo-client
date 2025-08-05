FROM python:3.11-slim

ENV PYTHONPATH=/workspace

# Install system dependencies
RUN apt-get update && apt-get install -y \
    xclip \
    protobuf-compiler \
    python3-tk \
    tk-dev \
    libtk8.6 \
    libx11-6 \
    libx11-dev \
    && rm -rf /var/lib/apt/lists/*

# Create workspace directory
RUN mkdir -p /workspace && chmod 777 /workspace

# Create non-root user (UID 1000 matches default WSL user)
RUN useradd -u 1000 -m vscode && \
    chown -R vscode:vscode /home/vscode

# Copy files
COPY requirements.txt .
COPY src/ ./src/
COPY proto/ ./proto/

# Install Python dependencies
RUN pip install -r requirements.txt

USER vscode
WORKDIR /workspace
