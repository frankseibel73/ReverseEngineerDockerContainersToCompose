# Docker Compose Generator

This Python script generates a `docker-compose.yml` file by reverse engineering all Docker containers (running and stopped) on a Docker host. It extracts key configurations such as images, environment variables, ports, volumes, networks, and restart policies, and formats them into a Docker Compose file.

## Purpose

The script is designed to help users document and replicate their Docker container setups by creating a `docker-compose.yml` file based on existing containers. This is particularly useful for:
- Backing up container configurations.
- Migrating setups to another host.
- Converting ad-hoc container deployments into Docker Compose for easier management.

## Prerequisites

- **Python 3.x** installed.
- **Docker Python SDK**: Install with `pip install docker`.
- **PyYAML**: Install with `pip install pyyaml`.
- **Docker Daemon**: Must be running and accessible (e.g., via `/var/run/docker.sock` or `DOCKER_HOST` environment variable).
- **Permissions**: The user running the script must have access to the Docker daemon (e.g., add the user to the `docker` group with `sudo usermod -aG docker $USER`).

## Installation

1. Clone this repository:
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```
2. Install the required Python packages:
   ```bash
   pip install docker pyyaml
   ```

## Usage

1. Ensure the Docker daemon is running on the host.
2. Run the script:
   ```bash
   python generate_docker_compose.py
   ```
3. The script will generate a `docker-compose-YYYYMMDDHHMMSS.yml` file in the current directory, where the timestamp ensures unique filenames.
4. Review the generated `docker-compose.yml` file to verify the configurations.

### Example Output

For a container named `my-app` running Nginx with a port mapping and a volume, the generated file might look like:

```yaml
version: '3.8'
services:
  my-app:
    image: nginx:latest
    container_name: my-app
    ports:
      - "80:80"
    volumes:
      - /var/www:/usr/share/nginx/html
    restart: always
```

## Features

- Extracts configurations for all containers (running and stopped).
- Supports images, container names, environment variables, ports, volumes, restart policies, and networks.
- Generates a Docker Compose file with version `3.8`.
- Includes basic error handling for Docker API connectivity issues.
- Creates unique output filenames using timestamps to avoid overwrites.

## Limitations

- Some advanced Docker configurations (e.g., custom network settings, complex healthchecks) may not be fully captured due to Docker Compose or API limitations.
- For multi-host setups, run the script on each Docker server separately and combine the outputs manually if needed.
- Remote Docker hosts require configuration of the Docker client (e.g., via `DOCKER_HOST` or modifying the script).

## Running on Multiple Docker Servers

To generate Docker Compose files for multiple Docker servers:
1. Run the script on each server to create separate `docker-compose.yml` files.
2. Optionally, combine the files manually, ensuring no naming conflicts (e.g., duplicate container names).
3. For remote hosts, modify the script to use a remote Docker client, e.g., `docker.DockerClient(base_url='tcp://<host>:2375')`.

## Contributing

Contributions are welcome! Please:
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit your changes (`git commit -m 'Add your feature'`).
4. Push to the branch (`git push origin feature/your-feature`).
5. Open a pull request.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Contact

For issues or suggestions, please open an issue on the Git repository or contact the maintainer.