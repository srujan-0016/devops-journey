# Project 1: Containerised Flask app with Postgres

A small Flask app packaged with Docker and run together with a Postgres database using Docker Compose.
The app itself is simple (it was generated with AI); the focus is the DevOps side: containerising it, keeping the image small and secure, and keeping data and secrets safe.

## What it shows

- Multi-stage Dockerfile on python:3.12-alpine
- App runs as a non-root user
- HEALTHCHECK on /health, plus a database healthcheck in Compose
- Docker Compose with Postgres, a named volume (data survives restarts) and a .env file (secrets stay out of Git)

## Image size

| Version | Base | Disk usage |
|---|---|---|
| v1 | python:3.12-slim | 198MB |
| v2 | slim, multi-stage | 202MB |
| v3 | alpine, multi-stage | 98.8MB |

The size comes mostly from the base image, so switching to Alpine cut it roughly in half.

## Run it

    cd project1-docker
    cp .env.example .env
    docker compose up -d --build
    docker compose ps

## Endpoints

- http://localhost:5000/ returns a hello message
- http://localhost:5000/health returns {"status":"ok"}
- http://localhost:5000/visits adds a row in Postgres and returns the total

## Prove the data survives

Open /visits a few times, then run docker compose down and docker compose up -d.
The count continues, because the data lives in the pgdata volume.
Do not use docker compose down -v, because it deletes the volume.


