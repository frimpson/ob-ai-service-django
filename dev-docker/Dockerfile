FROM python:3.11

WORKDIR /app

# Copy requirements first and install
COPY requirements_dev.txt ./
RUN pip install --no-cache-dir -r requirements_dev.txt

# Copy the full project
COPY . .
COPY  dev-docker/.env .env

# Install dos2unix to fix line endings
RUN apt-get update && apt-get install -y dos2unix \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy entrypoint script
COPY dev-docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Expose Django's dev port (use the appropriate port for this project)
EXPOSE 8000

# Use entrypoint script and bash shell
ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash"]