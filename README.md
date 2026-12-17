# Docker Learning Project

A hands-on Python project with one small example per Docker topic. Each
example has its own folder and Dockerfile. The project uses Docker CLI commands
and does not require Docker Compose.

## Project layout

```text
topics/
├── 01-hello-world/             # Build an image and run a container
├── 02-environment-variables/   # Configure a container at runtime
├── 03-ports/                   # Publish a container port to the host
└── 04-volumes/                 # Persist data outside a container
```

## Prerequisites

Install Docker Desktop on Windows and start it. Open PowerShell in this
project's root folder and verify that the Docker engine is running:

```powershell
docker --version
docker info
```

## Topic 1: Hello World, images, and containers

An **image** is a template used to create containers. A **container** is an
instance of an image. This example's `Dockerfile` uses a Python base image,
copies in `app.py`, and tells Docker which command to run.

Build the image from the project root:

```powershell
docker build -t docker-hello .\topics\01-hello-world
```

Run it:

```powershell
docker run --rm docker-hello
```

Expected output:

```text
Hello, World! Running inside Docker.
```

`-t` gives the image a name. The final path is the **build context**: the
directory Docker can read while building. Its `.dockerignore` file excludes
unneeded local files. `--rm` removes the container after it exits; the image
remains.

## Topic 2: Environment variables

Environment variables let you configure a container when it starts without
changing its Python code. This example has a default `APP_MESSAGE` in its
Dockerfile, which can be overridden with `docker run -e`.

Build and run with the default:

```powershell
docker build -t docker-env .\topics\02-environment-variables
docker run --rm docker-env
```

Override the value at runtime:

```powershell
docker run --rm -e APP_MESSAGE="Hello from the command line!" docker-env
```

`ENV` sets a default in the image. `-e NAME=value` supplies a value to one
container run and takes precedence over that default. Avoid putting passwords
or other secrets in image build arguments or image environment defaults.

## Topic 3: Ports

This example runs a tiny HTTP server inside the container on port `8000`.
`EXPOSE 8000` documents the port used by the app; it does not publish the port
to your computer by itself.

Build and start the server:

```powershell
docker build -t docker-ports .\topics\03-ports
docker run --rm --name docker-web -p 8000:8000 docker-ports
```

Open <http://localhost:8000> in a browser. The `-p HOST_PORT:CONTAINER_PORT`
option forwards traffic from your computer's port `8000` to port `8000` in the
container. Press **Ctrl+C** in the terminal to stop the server.

## Topic 4: Volumes

Containers are replaceable; files written only inside a container can be lost
when it is removed. A **volume** stores data separately, so a new container
can reuse it. This example saves and increments a counter in `/data`.

Build the image, then create a named volume:

```powershell
docker build -t docker-volume .\topics\04-volumes
docker volume create docker-learning-data
```

Run the example twice:

```powershell
docker run --rm -v docker-learning-data:/data docker-volume
docker run --rm -v docker-learning-data:/data docker-volume
```

The output count increases on the second run, even though the first container
was removed. `-v VOLUME_NAME:CONTAINER_PATH` mounts the named volume at that
path inside the container.

List volumes and remove this example's volume when you no longer need its data:

```powershell
docker volume ls
docker volume rm docker-learning-data
```

## Useful Docker commands

```powershell
docker image ls       # List images
docker ps             # List running containers
docker ps -a          # List all containers, including stopped ones
docker logs NAME      # View a container's output
docker image rm NAME  # Remove an image
```

## Git and GitHub basics

Git tracks file changes locally; GitHub hosts Git repositories online.

```powershell
git status
git add .
git commit -m "Add Docker learning topics"
git push
```

Use `git status` to see changes, `git add` to stage them, `git commit` to save
a local checkpoint, and `git push` to upload commits to GitHub. To get newer
changes from GitHub, run `git pull`. Never commit passwords, tokens, private
keys, or other secrets.
