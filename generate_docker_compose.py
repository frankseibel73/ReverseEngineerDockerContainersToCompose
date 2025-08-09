import docker
import yaml
import sys
from datetime import datetime

def get_container_info(client):
    """Retrieve information from all containers (running and stopped)."""
    containers = client.containers.list(all=True)
    services = {}

    for container in containers:
        # Inspect container for detailed configuration
        container_info = client.api.inspect_container(container.id)
        
        # Extract relevant details
        service_name = container.name or container.id[:12]
        image = container.image.tags[0] if container.image.tags else container.image.id
        env_vars = container_info['Config']['Env'] or []
        ports = container_info['NetworkSettings']['Ports'] or {}
        volumes = container_info['Mounts'] or []
        restart_policy = container_info['HostConfig']['RestartPolicy']
        networks = container_info['NetworkSettings']['Networks'].keys()
        
        # Build service configuration
        service_config = {
            'image': image,
            'container_name': container.name or None,
        }
        
        # Add environment variables if present
        if env_vars:
            service_config['environment'] = env_vars
        
        # Add ports if present
        port_bindings = []
        for container_port, host_ports in ports.items():
            if host_ports:
                for host_port in host_ports:
                    if host_port:
                        port_binding = f"{host_port['HostPort']}:{container_port.split('/')[0]}"
                        port_bindings.append(port_binding)
        if port_bindings:
            service_config['ports'] = port_bindings
        
        # Add volumes if present
        volume_bindings = []
        for volume in volumes:
            if volume['Type'] == 'bind':
                volume_binding = f"{volume['Source']}:{volume['Destination']}"
                if volume.get('Mode') == 'ro':
                    volume_binding += ':ro'
                volume_bindings.append(volume_binding)
            elif volume['Type'] == 'volume':
                volume_binding = f"{volume['Name']}:{volume['Destination']}"
                volume_bindings.append(volume_binding)
        if volume_bindings:
            service_config['volumes'] = volume_bindings
        
        # Add restart policy if not default
        if restart_policy.get('Name') and restart_policy['Name'] != 'no':
            service_config['restart'] = restart_policy['Name']
            if restart_policy.get('MaximumRetryCount'):
                service_config['restart'] += f":{restart_policy['MaximumRetryCount']}"
        
        # Add networks if not default
        if len(networks) > 1 or 'bridge' not in networks:
            service_config['networks'] = list(networks)
        
        services[service_name] = service_config

    return services

def generate_docker_compose(services):
    """Generate Docker Compose configuration from services."""
    compose_config = {
        'version': '3.8',
        'services': services
    }
    
    # Add networks if any service uses custom networks
    all_networks = set()
    for service_config in services.values():
        if 'networks' in service_config:
            all_networks.update(service_config['networks'])
    
    if all_networks:
        compose_config['networks'] = {net: {} for net in all_networks}
    
    return compose_config

def main():
    try:
        # Initialize Docker client
        client = docker.from_env()
        
        # Get container information
        services = get_container_info(client)
        
        # Generate Docker Compose configuration
        compose_config = generate_docker_compose(services)
        
        # Write to docker-compose.yml
        output_file = f"docker-compose-{datetime.now().strftime('%Y%m%d%H%M%S')}.yml"
        with open(output_file, 'w') as f:
            yaml.safe_dump(compose_config, f, default_flow_style=False, sort_keys=False)
        
        print(f"Docker Compose file generated: {output_file}")
        
    except docker.errors.DockerException as e:
        print(f"Error connecting to Docker daemon: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()