import argparse
import os
import subprocess
import sys

def check_dependencies(dependencies):
    """
    Checks if the required dependencies are installed.

    Args:
        dependencies (list): A list of dependency names.

    Returns:
        bool: True if all dependencies are installed, False otherwise.
    """
    missing_dependencies = []
    for dependency in dependencies:
        try:
            subprocess.run([dependency, "--version"], check=True, capture_output=True)
        except FileNotFoundError:
            missing_dependencies.append(dependency)
        except subprocess.CalledProcessError:
            # Some tools might return a non-zero exit code when checking version
            pass

    if missing_dependencies:
        print(f"Error: Missing dependencies: {', '.join(missing_dependencies)}")
        return False
    return True

def run_command(command, capture_output=False, check=True):
    """
    Runs a shell command.

    Args:
        command (list): A list of strings representing the command and its arguments.
        capture_output (bool, optional): Whether to capture the output of the command. Defaults to False.
        check (bool, optional): Whether to raise an exception if the command fails. Defaults to True.

    Returns:
        subprocess.CompletedProcess: The result of the command execution if capture_output is True.
        None: If capture_output is False.

    Raises:
        subprocess.CalledProcessError: If the command fails and check is True.
    """
    try:
        result = subprocess.run(command, capture_output=capture_output, text=True, check=check)
        if capture_output:
            return result
        else:
            return None
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Return code: {e.returncode}")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        raise

def main():
    """
    Main function to parse arguments and execute actions.
    """
    parser = argparse.ArgumentParser(description="DevOps Scripts")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Example subcommand: deploy
    deploy_parser = subparsers.add_parser("deploy", help="Deploy application")
    deploy_parser.add_argument("environment", help="Environment to deploy to (e.g., staging, production)")
    deploy_parser.add_argument("--version", help="Version to deploy", required=True)

    # Example subcommand: backup
    backup_parser = subparsers.add_parser("backup", help="Backup database")
    backup_parser.add_argument("--database", help="Database to backup", required=True)
    backup_parser.add_argument("--output", help="Output directory for backup", default="backups")

    # Example subcommand: healthcheck
    healthcheck_parser = subparsers.add_parser("healthcheck", help="Run health checks")
    healthcheck_parser.add_argument("--url", help="URL to check", required=True)

    args = parser.parse_args()

    if args.command == "deploy":
        environment = args.environment
        version = args.version

        if not check_dependencies(["kubectl", "helm"]):
            sys.exit(1)

        print(f"Deploying version {version} to {environment}...")
        try:
            # Example deployment steps (replace with actual deployment logic)
            run_command(["kubectl", "apply", "-f", f"deployments/{environment}.yaml"])
            run_command(["helm", "upgrade", "--install", "my-app", "helm-charts/my-app", "--set", f"version={version}"])
            print("Deployment completed successfully.")
        except subprocess.CalledProcessError:
            print("Deployment failed.")
            sys.exit(1)

    elif args.command == "backup":
        database = args.database
        output_dir = args.output

        if not check_dependencies(["mysqldump"]):
            sys.exit(1)

        os.makedirs(output_dir, exist_ok=True)
        backup_file = os.path.join(output_dir, f"{database}_backup.sql")

        print(f"Backing up database {database} to {backup_file}...")
        try:
            # Example backup command (replace with actual backup logic)
            run_command(["mysqldump", "-u", "root", "-psecret", database, ">", backup_file], shell=True) # Avoid shell=True if possible in production
            print("Backup completed successfully.")
        except subprocess.CalledProcessError:
            print("Backup failed.")
            sys.exit(1)

    elif args.command == "healthcheck":
        url = args.url

        if not check_dependencies(["curl"]):
            sys.exit(1)

        print(f"Running health check on {url}...")
        try:
            result = run_command(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", url], capture_output=True)
            http_code = result.stdout.strip()
            if http_code == "200":
                print("Health check passed.")
            else:
                print(f"Health check failed. HTTP status code: {http_code}")
                sys.exit(1)
        except subprocess.CalledProcessError:
            print("Health check failed.")
            sys.exit(1)

    else:
        parser.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()