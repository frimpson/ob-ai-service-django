#!/bin/bash
echo "Fixing line endings in all Python and config files..."

# Exclude patterns for virtual environments and cache directories
EXCLUDE_PATTERN="venv|__pycache__|migrations|\.git|node_modules|staticfiles|media"

# Fix shell scripts
find /app -type f -name "*.sh" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true
find /app -type f -name "*.sh" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} chmod +x {} 2>/dev/null || true

# Fix Python files
find /app -type f -name "*.py" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true

# Fix Django template files
find /app -type f -name "*.html" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true
find /app -type f -name "*.css" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true
find /app -type f -name "*.js" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true

# Fix config files
find /app -type f -name "*.json" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true
find /app -type f -name "*.yml" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true
find /app -type f -name "*.yaml" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true
find /app -type f -name "*.txt" | grep -v -E "$EXCLUDE_PATTERN" | xargs -I{} dos2unix {} 2>/dev/null || true

echo "Line ending conversion complete"

# Handle .env file copying
echo "Setting up environment file..."
if [ -f /app/.env ]; then
    echo "Backing up existing root .env file to .env-nodocker"
    cp /app/.env /app/.env-nodocker
fi

if [ -f /app/dev-docker/.env ]; then
    echo "Copying dev-docker/.env to root directory"
    cp /app/dev-docker/.env /app/.env
    echo "Environment file setup complete"
else
    echo "Warning: dev-docker/.env not found, environment file not copied"
fi

# Execute the command passed to the entrypoint
exec "$@"