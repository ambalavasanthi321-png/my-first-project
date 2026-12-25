# Docker from Basics to Advanced

A hands-on Python course with a separate runnable example for each Docker
topic. Every build and run command uses the Docker CLI; this project does not
use Docker Compose.

## Learning path

| # | Topic | Example directory |
|---|---|---|
| 1 | Images, containers, Dockerfile, build context | `topics/01-hello-world` |
| 2 | Environment variables | `topics/02-environment-variables` |
| 3 | Ports and HTTP | `topics/03-ports` |
| 4 | Named volumes and persistent data | `topics/04-volumes` |
| 5 | Bind mounts and development | `topics/05-bind-mounts` |
| 6 | Container networking and DNS | `topics/06-networks` |
| 7 | Health checks | `topics/07-healthcheck` |
| 8 | Image layers and build cache | `topics/08-build-cache` |
| 9 | Run as a non-root user | `topics/09-non-root` |
| 10 | Multi-stage builds | `topics/10-multi-stage` |

## Prerequisites

Install Docker Desktop on Windows and start it. Open PowerShell in this
repository's root folder and check that the Docker engine is available:

```powershell
docker --version
docker info
```

If `docker info` cannot connect, start Docker Desktop before continuing.

## 1. Images, containers, and Hello World

An **image** is a packaged template. A **container** is an instance created
from an image. The Dockerfile in `topics/01-hello-world` starts with a Python
image, chooses `/app` as its working directory, copies in `app.py`, and
specifies the command to run.

```powershell
docker build -t docker-hello .\topics\01-hello-world
docker run --rm docker-hello
```

Expected output:

```text
Hello, World! Running inside Docker.
```

`docker build` creates the image. `-t` gives it a memorable name. The final
folder is the **build context**: the files Docker is allowed to read during
the build. `.dockerignore` excludes local files that the image does not need.
`docker run` creates and starts a container. `--rm` removes the container
after the program exits, but keeps the image.

List the image and the containers:

```powershell
docker image ls
docker ps -a
```

## 2. Environment variables

Environment variables configure an application without editing its source.
In `topics/02-environment-variables`, `ENV` defines an image default and Python
reads it using `os.getenv`.

```powershell
docker build -t docker-env .\topics\02-environment-variables
docker run --rm docker-env
docker run --rm -e APP_MESSAGE="Hello from PowerShell!" docker-env
```

The `-e NAME=value` option sets a value for that container run, overriding
the image default. Do not bake passwords or tokens into Dockerfiles or images;
use an appropriate secret-management mechanism for real deployments.

## 3. Ports and HTTP

The example in `topics/03-ports` starts an HTTP server on port `8000` inside
the container. The server listens on `0.0.0.0` so it can receive traffic
through the container network.

```powershell
docker build -t docker-ports .\topics\03-ports
docker run --rm --name docker-web -p 8000:8000 docker-ports
```

Visit <http://localhost:8000>. The `-p HOST_PORT:CONTAINER_PORT` option
forwards your computer's port `8000` to the container's port `8000`.
`EXPOSE 8000` in the Dockerfile documents the app's container port; by itself
it does **not** publish that port. Press **Ctrl+C** to stop the foreground
container.

## 4. Named volumes and persistent data

The container filesystem is temporary. A **named volume** stores data outside
the container so it can survive container removal. The example in
`topics/04-volumes` increments a counter in `/data/run-count.txt`.

```powershell
docker build -t docker-volume .\topics\04-volumes
docker volume create docker-learning-data
docker run --rm -v docker-learning-data:/data docker-volume
docker run --rm -v docker-learning-data:/data docker-volume
```

The second run reports a larger count. `-v VOLUME:PATH` mounts the named
volume at a path inside the container. List volumes with
`docker volume ls`; remove this example's volume and its saved counter with:

```powershell
docker volume rm docker-learning-data
```

## 5. Bind mounts for development

A **bind mount** connects a folder on your computer to a path in the
container. Unlike a named volume, you choose the host folder. Changes to the
mounted files are immediately visible to the container.

From the repository root in PowerShell:

```powershell
notepad .\topics\05-bind-mounts\message.txt
$project = (Get-Location).Path
docker run --rm --mount "type=bind,source=$project\topics\05-bind-mounts,target=/app" --workdir /app python:3.13-slim python app.py
```

Change and save the text file, then run the Docker command again. The output
reflects your host file. `--mount` names the mount type, host source, and
container target. Bind mounts are useful during development; avoid mounting
the entire host filesystem into production containers.

## 6. Container networks and DNS

Containers attached to the same user-created network can reach each other by
container name or network alias. This example starts a tiny HTTP server and
calls it from a second container, without publishing the server port to the
host.

```powershell
docker network create docker-learning-net
docker build -t docker-network .\topics\06-networks
docker run -d --name docker-net-server --network docker-learning-net --network-alias hello-server docker-network
docker run --rm --network docker-learning-net python:3.13-slim python -c "from urllib.request import urlopen; print(urlopen('http://hello-server:8000').read().decode())"
```

The client prints `Hello from the server container!`. Docker's embedded DNS
resolves `hello-server` on this user-created network. The network provides
container-to-container connectivity; because no `-p` was used, the server is
not published as a host port.

Clean up the example:

```powershell
docker rm -f docker-net-server
docker network rm docker-learning-net
```

## 7. Health checks

A running container is not necessarily a **healthy** application. The
Dockerfile in `topics/07-healthcheck` defines a `HEALTHCHECK` that requests the
local HTTP endpoint. Docker reports the check result as `starting`, `healthy`,
or `unhealthy`.

```powershell
docker build -t docker-health .\topics\07-healthcheck
docker run -d --name docker-health-check -p 8002:8000 docker-health
docker inspect --format='{{.State.Health.Status}}' docker-health-check
docker logs docker-health-check
```

The health check runs periodically; wait a few seconds and repeat `inspect`
if its first status is `starting`. Remove the container when done:

```powershell
docker rm -f docker-health-check
```

Health checks should test something meaningful to the service. They report
health but do not automatically repair a broken application.

## 8. Image layers and build cache

Most Dockerfile instructions create image layers. Docker can reuse a layer
when its instruction and inputs have not changed. In `topics/08-build-cache`,
the dependency file is copied and installed **before** the app source is
copied:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
```

Build and run the Flask example:

```powershell
docker build -t docker-cache .\topics\08-build-cache
docker run --rm -p 8003:8000 docker-cache
```

Open <http://localhost:8003>. If only `app.py` changes, Docker can reuse the
dependency-installation layer. If `requirements.txt` changes, Docker must
rebuild that layer. Keep stable, expensive steps before frequently changed
source files, and use `.dockerignore` to avoid sending irrelevant files.

## 9. Run as a non-root user

Processes running as root can cause greater harm if an application is
compromised. The Dockerfile in `topics/09-non-root` creates an unprivileged
user and switches to it using `USER`.

```powershell
docker build -t docker-non-root .\topics\09-non-root
docker run --rm docker-non-root
```

The program prints user ID `10001`, not root's ID `0`. In production,
application files should be readable by that user, and writable directories
should be explicitly granted only where needed.

## 10. Multi-stage builds

A **multi-stage build** uses multiple `FROM` stages. The example in
`topics/10-multi-stage` installs Python dependencies in a `builder` stage,
then copies only the installed packages and application into a clean runtime
stage:

```dockerfile
FROM python:3.13-slim AS builder
...
FROM python:3.13-slim
COPY --from=builder /install /usr/local
```

Build and run this Flask web app:

```powershell
docker build -t docker-multi-stage .\topics\10-multi-stage
docker run --rm -p 8004:8000 docker-multi-stage
```

Open <http://localhost:8004>. Multi-stage builds are especially useful when
the build needs compilers or other tools that the running app does not need.
This small example demonstrates stage separation; always compare actual image
sizes because multi-stage builds are not automatically smaller for every app.
The runtime stage also runs as the non-root `appuser`.

## Useful commands

```powershell
docker image ls          # List images
docker ps                # List running containers
docker ps -a             # List all containers
docker logs NAME         # Read a container's output
docker exec -it NAME sh  # Open a shell in a running container, if available
docker image rm NAME     # Remove an image
docker system df         # Show Docker disk usage
```

## Next steps

After these topics, explore image tags and registries, container resource
limits, Docker secrets, vulnerability scanning, and orchestrators. Before
publishing an image, avoid embedding credentials, use a small trusted base
image, pin dependencies, and run the application as a non-root user.
