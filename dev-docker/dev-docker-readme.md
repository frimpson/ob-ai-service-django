Here’s your updated README, improved for clarity and utility, consistent with the previous one. It includes full support for `run`, `start`, `stop`, `up`, `down`, and orphan cleanup, with clear examples and best practices:

---

```markdown
# Dev Environment Guide

## Env
If you have not done so, create the shared Docker network:

```bash
docker network ls | grep immersio-dev-net
docker network create immersio-dev-net
```

- Environment variables are defined in: `dev-docker/.env`
- To access your host machine's `localhost` from inside containers, use: `host.docker.internal`

---

## Other Services

Other Dockerized services should also join the `immersio-dev-net` network.

External services (e.g., Redis, Adaptive Learning Server, etc.) can be:
- Docker containers on the same network
- Local apps running on your host (`host.docker.internal`)
- Remote services (cloud-hosted)

Just configure their URLs in your `.env` file accordingly.

---

## Build Container

From the project root:

```bash
docker compose -f dev-docker/docker-compose.yml build
```

For a clean rebuild with no cache:

```bash
docker compose -f dev-docker/docker-compose.yml build --no-cache
```

⚠️ **Note:** The Dockerfile defaults to using `requirements_dev.txt`.

---

## Run Container

To start all defined services in the background:

```bash
docker compose -f dev-docker/docker-compose.yml up -d
```

This creates and runs the containers based on the Compose file.

---

## Lifecycle Commands

### Start (resume previously stopped containers):

```bash
docker compose -f dev-docker/docker-compose.yml start
```

### Stop (pause containers without removing them):

```bash
docker compose -f dev-docker/docker-compose.yml stop
```

### Down (stop and remove containers, network, volumes, and orphans):

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

You can omit `--remove-orphans` if you want to keep orphan containers (not recommended for long-term use).

---

## Run One-Off Commands

For short-lived, ad-hoc commands inside a service (without bringing up the full Compose stack):

```bash
docker compose -f dev-docker/docker-compose.yml run <service-name> <command>
```

Example:

```bash
docker compose -f dev-docker/docker-compose.yml run django-ai-dev python manage.py migrate
```

📌 `run` creates a fresh container every time and does **not** remove orphans automatically. Use `down --remove-orphans` occasionally to clean up.

---

## Enter the Container CLI

To attach to the shell of a running container:

```bash
docker exec -it django-ai-dev bash
```

---

## View Logs

To view logs from outside the container:

```bash
docker logs -f django-ai-dev
```

You can also add `--tail=100` to limit output:

```bash
docker logs -f --tail=100 django-ai-dev
```

---

## Orphan Cleanup (manually)

If you often use `run` or frequently change services in the Compose file, clean up orphaned containers with:

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

Alternatively, to remove **all stopped containers**, run:

```bash
docker container prune
```

⚠️ This will affect all stopped containers on your machine — use with care.

```

Let me know if you want a variant specifically tailored for a team or CI/CD environment.Here’s your updated README, improved for clarity and utility, consistent with the previous one. It includes full support for `run`, `start`, `stop`, `up`, `down`, and orphan cleanup, with clear examples and best practices:

---

```markdown
# Dev Environment Guide

## Env
If you have not done so, create the shared Docker network:

```bash
docker network ls | grep immersio-dev-net
docker network create immersio-dev-net
```

- Environment variables are defined in: `dev-docker/.env`
- To access your host machine's `localhost` from inside containers, use: `host.docker.internal`

---

## Other Services

Other Dockerized services should also join the `immersio-dev-net` network.

External services (e.g., Redis, Adaptive Learning Server, etc.) can be:
- Docker containers on the same network
- Local apps running on your host (`host.docker.internal`)
- Remote services (cloud-hosted)

Just configure their URLs in your `.env` file accordingly.

---

## Build Container

From the project root:

```bash
docker compose -f dev-docker/docker-compose.yml build
```

For a clean rebuild with no cache:

```bash
docker compose -f dev-docker/docker-compose.yml build --no-cache
```

⚠️ **Note:** The Dockerfile defaults to using `requirements_dev.txt`.

---

## Run Container

To start all defined services in the background:

```bash
docker compose -f dev-docker/docker-compose.yml up -d
```

This creates and runs the containers based on the Compose file.

---

## Lifecycle Commands

### Start (resume previously stopped containers):

```bash
docker compose -f dev-docker/docker-compose.yml start
```

### Stop (pause containers without removing them):

```bash
docker compose -f dev-docker/docker-compose.yml stop
```

### Down (stop and remove containers, network, volumes, and orphans):

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

You can omit `--remove-orphans` if you want to keep orphan containers (not recommended for long-term use).

---

## Run One-Off Commands

For short-lived, ad-hoc commands inside a service (without bringing up the full Compose stack):

```bash
docker compose -f dev-docker/docker-compose.yml run <service-name> <command>
```

Example:

```bash
docker compose -f dev-docker/docker-compose.yml run django-ai-dev python manage.py migrate
```

📌 `run` creates a fresh container every time and does **not** remove orphans automatically. Use `down --remove-orphans` occasionally to clean up.

---

## Enter the Container CLI

To attach to the shell of a running container:

```bash
docker exec -it django-ai-dev bash
```

---

## View Logs

To view logs from outside the container:

```bash
docker logs -f django-ai-dev
```

You can also add `--tail=100` to limit output:

```bash
docker logs -f --tail=100 django-ai-dev
```

---

## Orphan Cleanup (manually)

If you often use `run` or frequently change services in the Compose file, clean up orphaned containers with:

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

Alternatively, to remove **all stopped containers**, run:

```bash
docker container prune
```

⚠️ This will affect all stopped containers on your machine — use with care.

```

Let me know if you want a variant specifically tailored for a team or CI/CD environment.Here’s your updated README, improved for clarity and utility, consistent with the previous one. It includes full support for `run`, `start`, `stop`, `up`, `down`, and orphan cleanup, with clear examples and best practices:

---

```markdown
# Dev Environment Guide

## Env
If you have not done so, create the shared Docker network:

```bash
docker network ls | grep immersio-dev-net
docker network create immersio-dev-net
```

- Environment variables are defined in: `dev-docker/.env`
- To access your host machine's `localhost` from inside containers, use: `host.docker.internal`

---

## Other Services

Other Dockerized services should also join the `immersio-dev-net` network.

External services (e.g., Redis, Adaptive Learning Server, etc.) can be:
- Docker containers on the same network
- Local apps running on your host (`host.docker.internal`)
- Remote services (cloud-hosted)

Just configure their URLs in your `.env` file accordingly.

---

## Build Container

From the project root:

```bash
docker compose -f dev-docker/docker-compose.yml build
```

For a clean rebuild with no cache:

```bash
docker compose -f dev-docker/docker-compose.yml build --no-cache
```

⚠️ **Note:** The Dockerfile defaults to using `requirements_dev.txt`.

---

## Run Container

To start all defined services in the background:

```bash
docker compose -f dev-docker/docker-compose.yml up -d
```

This creates and runs the containers based on the Compose file.

---

## Lifecycle Commands

### Start (resume previously stopped containers):

```bash
docker compose -f dev-docker/docker-compose.yml start
```

### Stop (pause containers without removing them):

```bash
docker compose -f dev-docker/docker-compose.yml stop
```

### Down (stop and remove containers, network, volumes, and orphans):

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

You can omit `--remove-orphans` if you want to keep orphan containers (not recommended for long-term use).

---

## Run One-Off Commands

For short-lived, ad-hoc commands inside a service (without bringing up the full Compose stack):

```bash
docker compose -f dev-docker/docker-compose.yml run <service-name> <command>
```

Example:

```bash
docker compose -f dev-docker/docker-compose.yml run django-ai-dev python manage.py migrate
```

📌 `run` creates a fresh container every time and does **not** remove orphans automatically. Use `down --remove-orphans` occasionally to clean up.

---

## Enter the Container CLI

To attach to the shell of a running container:

```bash
docker exec -it django-ai-dev bash
```

---

## View Logs

To view logs from outside the container:

```bash
docker logs -f django-ai-dev
```

You can also add `--tail=100` to limit output:

```bash
docker logs -f --tail=100 django-ai-dev
```

---

## Orphan Cleanup (manually)

If you often use `run` or frequently change services in the Compose file, clean up orphaned containers with:

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

Alternatively, to remove **all stopped containers**, run:

```bash
docker container prune
```

⚠️ This will affect all stopped containers on your machine — use with care.

```

Let me know if you want a variant specifically tailored for a team or CI/CD environment.Here’s your updated README, improved for clarity and utility, consistent with the previous one. It includes full support for `run`, `start`, `stop`, `up`, `down`, and orphan cleanup, with clear examples and best practices:

---

```markdown
# Dev Environment Guide

## Env
If you have not done so, create the shared Docker network:

```bash
docker network ls | grep immersio-dev-net
docker network create immersio-dev-net
```

- Environment variables are defined in: `dev-docker/.env`
- To access your host machine's `localhost` from inside containers, use: `host.docker.internal`

---

## Other Services

Other Dockerized services should also join the `immersio-dev-net` network.

External services (e.g., Redis, Adaptive Learning Server, etc.) can be:
- Docker containers on the same network
- Local apps running on your host (`host.docker.internal`)
- Remote services (cloud-hosted)

Just configure their URLs in your `.env` file accordingly.

---

## Build Container

From the project root:

```bash
docker compose -f dev-docker/docker-compose.yml build
```

For a clean rebuild with no cache:

```bash
docker compose -f dev-docker/docker-compose.yml build --no-cache
```

⚠️ **Note:** The Dockerfile defaults to using `requirements_dev.txt`.

---

## Run Container

To start all defined services in the background:

```bash
docker compose -f dev-docker/docker-compose.yml up -d
```

This creates and runs the containers based on the Compose file.

---

## Lifecycle Commands

### Start (resume previously stopped containers):

```bash
docker compose -f dev-docker/docker-compose.yml start
```

### Stop (pause containers without removing them):

```bash
docker compose -f dev-docker/docker-compose.yml stop
```

### Down (stop and remove containers, network, volumes, and orphans):

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

You can omit `--remove-orphans` if you want to keep orphan containers (not recommended for long-term use).

---

## Run One-Off Commands

For short-lived, ad-hoc commands inside a service (without bringing up the full Compose stack):

```bash
docker compose -f dev-docker/docker-compose.yml run <service-name> <command>
```

Example:

```bash
docker compose -f dev-docker/docker-compose.yml run django-ai-dev python manage.py migrate
```

📌 `run` creates a fresh container every time and does **not** remove orphans automatically. Use `down --remove-orphans` occasionally to clean up.

---

## Enter the Container CLI

To attach to the shell of a running container:

```bash
docker exec -it django-ai-dev bash
```

---

## View Logs

To view logs from outside the container:

```bash
docker logs -f django-ai-dev
```

You can also add `--tail=100` to limit output:

```bash
docker logs -f --tail=100 django-ai-dev
```

---

## Orphan Cleanup (manually)

If you often use `run` or frequently change services in the Compose file, clean up orphaned containers with:

```bash
docker compose -f dev-docker/docker-compose.yml down --remove-orphans
```

Alternatively, to remove **all stopped containers**, run:

```bash
docker container prune
```

⚠️ This will affect all stopped containers on your machine — use with care.

```

Let me know if you want a variant specifically tailored for a team or CI/CD environment.