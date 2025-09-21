# 🧑‍💻 For App Hub Backend Maintainers

## 📝 Maintainer Guidelines

Before you start contributing to the App Hub Backend, please make sure you have the following development tools installed on your local machine, which are used to maintain a clean and maintainable codebase:

- [Make](https://www.gnu.org/software/make/manual/make.html) (a build automation tool)
  - Brief explanation of the circumstances requiring the installation of Make and the procedure for installing the `make` tool

    | Operating System | `GNU` `make` Availability | Installation Instructions if Not Available |
    | :-- | :-- | :-- |
    | **Linux** (Ubuntu, Mint, Arch, etc.) | ✅ Pre-installed | No further action needed |
    | **macOS** | ✅ Comes with an older version (`v3.81`) | To upgrade, use `brew install make`.<br>(available as `gmake` to avoid conflicts) |
    | **Windows** | ❌ Absent by default | Options for installation: Chocolatey (`choco install make`), [GnuWin32](https://gnuwin32.sourceforge.net/packages/make.htm), or [MSYS2](https://www.msys2.org) |

  - To list all available `make` commands, run `make help`
- [Pre-commit](https://pre-commit.com) (manages and maintains multi-language `pre-commit` hooks)
  - Install `pre-commit` according to the [installation instructions](https://paolozaino.wordpress.com/2023/12/15/software-development-installing-pre-commit-to-check-our-code-repositories-and-improve-consistency-across-teams/)
  - Next, execute `make pre-commit-install` to set up the `pre-commit` hooks in your local `.git` repository
- [Docker](https://www.docker.com) (a containerization platform)
- [Docker Compose](https://docs.docker.com/compose/) (a tool for defining and running multi-container Docker applications)

## 🔥 Launching

The **App Hub Backend** uses [Docker Compose](https://docs.docker.com/reference/cli/docker/compose/) to manage all its dependencies (e.g., database, cache) configured in the `build/docker-compose.yaml` file and run them in separate Docker containers:

1. To build and run those containers, run the following command:

    > **TIP:** useful flags for `docker compose up` are (all flags described in [documentation](https://docs.docker.com/reference/cli/docker/compose/up/#options)):
    > - `--build` - rebuild images before starting containers
    > - `--force-recreate` - recreate containers even if their configuration and image haven't changed
    > - `--detach` - run containers in the background

    ```bash
    # Output:
    # [+] Running 3/3
    # ✔ Network    postgres-network  Created 0.0s
    # ✔ Container  postgres          Started 0.2s
    docker compose --file=<PATH_TO_COMPOSE_CONFIG> up --detach
    ```

2. To stop and remove containers, networks, volumes, and images created by `up`, use the following command.

    ```bash
    # Output:
    # [+] Running 2/2
    # ✔ Container  postgres          Removed 0.2s
    # ✔ Network    postgres-network  Removed 0.2s
    docker compose --file=<PATH_TO_COMPOSE_CONFIG> down
    ```

3. To list containers for a Docker Compose project, with current status and exposed ports, run the following command:

    > **TIP:** useful flags for `docker compose ps` are (all flags described in [documentation](https://docs.docker.com/reference/cli/docker/compose/ps/#options)):
    > - `--all` - show all containers (only running containers by default)
    > - `--format` - format output using a custom template (`table` by default)
    > - `--quiet` - only display container IDs
    > - `--no-trunc` - don't truncate output

    ```bash
    # Output:
    # NAME IMAGE COMMAND SERVICE CREATED STATUS PORTS
    # postgres postgres:17.5-alpine3.22 "docker-entrypoint.s…" database About a minute ago Up About a minute (healthy) 127.0.0.1:5432->5432/tcp
    docker compose ps --all
    ```

## 🔨 Maintaining

### 📦 Docker image tags

The **App Hub Backend** uses docker images with specific tags (e.g., `postgres:17.5-alpine3.22`) to ensure reproducibility and consistency across different environments.

A brief explanation of the image tags:

| Tag pattern | What it is | When to pick it |
| :-- | :-- | :-- |
| `3.14.0rc1-bookworm`, `3.14-rc-bookworm` | Full Debian 12 image that includes the **release-candidate** of Python 3.14 plus all build tools. | You want to **test your code against the next Python version** while it’s still in RC, and you need compilers, headers, etc. |
| `3.14.0rc1-slim-bookworm`, `3.14-rc-slim-bookworm`, `3.14.0rc1-slim`, `3.14-rc-slim` | Slimmed-down Debian 12 image with the same RC Python but **no build tool-chain**; ~60 % smaller. | Same RC testing purpose, but you only need a runtime and can install any extra packages yourself. |
| `3.13.5-bookworm`, `3.13-bookworm`, `3-bookworm`, `bookworm` | Current **stable Python 3.13.5** on full Debian 12. These tags move to newer 3.13.x patches automatically. | Production services that need a **stable, full-featured OS** with compilers/debuggers available in the image. |
| `3.13.5-slim-bookworm`, `3.13-slim-bookworm`, `3-slim-bookworm`, `slim-bookworm`, `3.13.5-slim`, `3.13-slim`, `3-slim`, `slim` | Identical Python 3.13.5 runtime but on the **slim Debian 12** variant; much smaller footprint. | **Default choice for most production containers**—smaller size, faster pulls, fewer CVE surfaces. |
| `3.13.5-bullseye`, `3.13-bullseye`, `3-bullseye`, `bullseye` | Same as above, but based on **Debian 11 (Bullseye)**. | Legacy environments that still require older glibc or specific Debian 11 packages. |
| `3.13.5-alpine3.22`, `3.13-alpine3.22`, `3-alpine3.22`, `alpine3.22`, `3.13.5-alpine`, `3.13-alpine`, `3-alpine`, `alpine`     | Python 3.13.5 built on **Alpine Linux 3.22** (musl libc). Image is **~5× smaller** than Debian slim. | Micro-services or serverless functions where image size and start-up time are critical; **note** Alpine may need extra packages for compiled wheels. |
| `3.13.5-windowsservercore-ltsc2025`, `3-windowsservercore-ltsc2025`, etc. | Windows Server Core images with the corresponding Python version for **Windows containers** on Docker Desktop or AKS/ECS Windows nodes. | Only when you must run Windows-native Python (e.g., .NET interop, legacy COM). |

### 📦 Docker Life-Cycle from Image to Running Container

1. **📄 Image Creation**
    - An **image** is a read-only template with instructions for creating a Docker container.
    - You can create your own images using a `Dockerfile`, which contains a series of commands to build the image.
    - Each instruction in a `Dockerfile` creates a layer in the image.
    - When you change the `Dockerfile` and rebuild the image, only the changed layers are rebuilt.
    - To build the image, you use the `docker buildx build` command:

      ```bash
      docker buildx build --file=<PATH_TO_DOCKERFILE> --tag=<IMAGE_NAME>:latest .
      # Or
      docker build --file=<PATH_TO_DOCKERFILE> --tag=<IMAGE_NAME>:latest .
      ```

    1.1 **📦 Image Inspection**
    - To display a list of all top-level images that have been built, along with their repository, tags, and sizes, use the following command:

      ```bash
      docker image list
      # Or
      docker images
      ```

    1.2 **🗑️ Image Removeing**
    - To remove (and un-tag) one or more images from the host node, use the `docker image remove` command.

      ```bash
      docker image remove <IMAGE_NAME>:latest
      # Or
      docker rmi <IMAGE_NAME>:latest
      ```

    - You cannot remove an image of a running container unless you use the `-f`/`--force` option.

2. **📦 Container Creation**
    - A **container** is a runnable instance of an image.
    - You can create a container using the `docker container create` command.
    - This command prepares the container but does not start it:

      ```bash
      docker container create --name=<CONTAINER_NAME> --rm --publish=8081:8081 <IMAGE_NAME>:latest
      # Or
      docker create --name=<CONTAINER_NAME> --rm --publish=8081:8081 <IMAGE_NAME>:latest
      ```

    - Alternatively, you can use `docker container run`, which combines the creation and starting of the container in one step:

      ```bash
      docker container run --name=<CONTAINER_NAME> --rm --publish=8081:8081 --detach <IMAGE_NAME>:latest
      # Or
      docker run --name=<CONTAINER_NAME> --rm --publish=8081:8081 --detach <IMAGE_NAME>:latest
      ```

3. **🔥 Container Execution**
    - When a container is running, it executes the commands specified in the image.
    - While running, the container’s main process (PID 1) is active and can handle network requests, write data to volumes, and communicate with other containers
    - You can start a created container using the `docker container start` command

      ```bash
      docker container start <CONTAINER_NAME>
      # Or
      docker start <CONTAINER_NAME>
      ```

4. **⏸️ Container Pause and Unpause**
    - You can pause a running container using the docker pause command.
    - This sends a `SIGSTOP` signal to all processes inside the container, freezing them without terminating them

      ```bash
      docker container pause <CONTAINER_NAME>
      # Or
      docker pause <CONTAINER_NAME>
      ```

    - To resume the container, use the `docker unpause` command

      ```bash
      docker container unpause <CONTAINER_NAME>
      # Or
      docker unpause <CONTAINER_NAME>
      ```

5. **🛑 Container Stop**
    - A container enters the stopped state when its main process finishes or when you manually stop it using the docker stop command.
    - This sends a `SIGTERM` signal to the main process, allowing it to shut down gracefully.
    - If the process does not stop within a grace period, Docker sends a `SIGKILL` signal.
    - Stopped containers can be restarted using the `docker start` command.

      ```bash
      docker container stop <CONTAINER_NAME>
      # Or
      docker stop <CONTAINER_NAME>
      ```

6. **🗑️ Container Removal**
    - To remove a container, use the `docker rm` command (works only on stopped containers).
    - This deletes the container’s metadata and filesystem, freeing up resources.
    - You can force-remove a running container using the `-f` flag (uses `SIGKILL`)

      ```bash
      docker container remove <CONTAINER_NAME>
      # Or
      docker rm <CONTAINER_NAME>
      ```

### 💾 Database migrations

The following sub-apps use [PostgresSQL](https://www.postgresql.org/) as its database management system.:

- [Tic Tac Toe](../src/apps/tic_tac_toe/)

To manage the database migrations, sub-apps listed above use the [Alembic](https://alembic.sqlalchemy.org/) tool for usage with the [SQLAlchemy](https://www.sqlalchemy.org/) Database Toolkit:

> **NOTE**:
>
> - Each sub-app has its own database and migrations, which require separate alembic configurations (`alembic.ini`) and migrations.
> - Before running the following commands, navigate to the `src/apps/<SUB_APP_NAME>` directory using the `cd` command:
>
>   ```bash
>   cd src/apps/<SUB_APP_NAME>
>   ```

1. To create a new migration (with `.py` extension), run the following command:

    ```bash
    uv run alembic revision --message "<MIGRATION_NAME>"
    # OR
    uv run alembic revision -m "<MIGRATION_NAME>"
    ```

    Since alembic can:
    - View the status of the database (by `sqlalchemy.url` in `alembic.ini` file using the current schema)
    - Compare current schema against the table metadata in the application (ORM mapped classes),
    - Generating the “obvious” migrations based on a comparison.

    We can use the `--autogenerate` flag to generate the migration automatically:

    ```bash
    uv run alembic revision --autogenerate -m "<MIGRATION_NAME>"
    ```

2. To list all migrations (changeset `.py` scripts) in the chronological order, run the following command:

    ```bash
    uv run alembic history --verbose
    ```

    To check all migrations (i.e. revisions) applied to the database, run the following command:

    > **NOTE:** This command assumes that you've set the database connection variables in your environment file (like `.env.dev` or `.env.prod`, depending on the `APP_MODE` environment variable).

    ```bash
    uv run alembic current --verbose
    ```

3. To apply pending migrations, run the following command:

    ```bash
    # Applies all pending migrations
    uv run alembic upgrade head
    # Applies the next `N` pending migrations (ex: 1, 2, 3, etc.)
    uv run alembic upgrade +N
    ```

4. If we need to revert a migration (or multiple migrations), run the following command:

    ```bash
    # Where `N` is the number of migrations to revert (ex: 1, 2, 3, etc.)
    uv run alembic downgrade -N
    # Reverts all migrations back to the beginning (in alembic terms, `base`)
    uv run alembic downgrade base
    ```

## References

...
