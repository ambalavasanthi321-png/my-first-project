# Python Hello World with Docker

A minimal Python program packaged in a Docker image. It has no third-party
dependencies.

## Build the image

Run this from the project folder:

```bash
docker build -t python-hello .
```

## Run the container

```bash
docker run --rm python-hello
```

Expected output:

```text
Hello, World! Running inside Docker.
```

## Useful Docker commands

```bash
docker images                 # List downloaded and built images
docker ps -a                  # List containers, including stopped ones
docker rmi python-hello       # Remove the built image
```