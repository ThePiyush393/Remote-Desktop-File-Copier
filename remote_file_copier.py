#!/usr/bin/env python3
"""
Remote File Copier - Selective file transfer from remote PC to local PC via SFTP
Supports SSH key authentication or password authentication
"""

import os
import sys
import stat
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Tuple, Optional

import paramiko
from paramiko.ssh_exception import AuthenticationException, SSHException
from colorama import Fore, Back, Style, init

# Initialize colorama for cross-platform colored output
init(autoreset=True)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def print_header(title: str):
    """Print a formatted header"""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 70}")
    print(f"{title.center(70)}")
    print(f"{'=' * 70}{Style.RESET_ALL}\n")


def print_success(msg: str):
    """Print success message in green"""
    print(f"{Fore.GREEN}✓ {msg}{Style.RESET_ALL}")


def print_error(msg: str):
    """Print error message in red"""
    print(f"{Fore.RED}✗ {msg}{Style.RESET_ALL}")


def print_warning(msg: str):
    """Print warning message in yellow"""
    print(f"{Fore.YELLOW}⚠ {msg}{Style.RESET_ALL}")


def print_info(msg: str):
    """Print info message in blue"""
    print(f"{Fore.BLUE}ℹ {msg}{Style.RESET_ALL}")


def format_size(size_bytes: int) -> str:
    """Convert bytes to human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def format_datetime(timestamp: float) -> str:
    """Format timestamp to readable datetime"""
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")


def get_user_input(prompt: str, required: bool = True) -> str:
    """Get user input with validation"""
    while True:
        user_input = input(f"{Fore.CYAN}{prompt}{Style.RESET_ALL}").strip()
        if user_input or not required:
            return user_input
        print_error("This field is required. Please try again.")


def get_yes_no(prompt: str, default: str = None) -> bool:
    """Get yes/no response from user"""
    options = "(y/n)"
    if default:
        options = f"(y/n) [{default}]"

    while True:
        response = input(f"{Fore.CYAN}{prompt} {options}: {Style.RESET_ALL}").strip().lower()
        if not response and default:
            return default.lower() == 'y'
        if response in ['y', 'yes']:
            return True
        if response in ['n', 'no']:
            return False
        print_error("Please enter 'y' or 'n'")


# ============================================================================
# SSH/SFTP CONNECTION
# ============================================================================

class RemoteConnection:
    """Manages SSH/SFTP connection to remote PC"""

    def __init__(self):
        self.ssh = None
        self.sftp = None
        self.hostname = None
        self.username = None

    def get_connection_details(self):
        """Prompt user for connection details"""
        print_header("STEP 1: REMOTE CONNECTION SETUP")

        self.hostname = get_user_input("Enter remote PC hostname/IP: ")
        self.username = get_user_input("Enter username: ")

        print("\nSelect authentication method:")
        print("  1. SSH Key File")
        print("  2. Password")

        choice = input(f"{Fore.CYAN}Enter choice (1 or 2): {Style.RESET_ALL}").strip()

        if choice == '1':
            return self._setup_key_auth()
        elif choice == '2':
            return self._setup_password_auth()
        else:
            print_error("Invalid choice")
            return False

    def _setup_key_auth(self) -> bool:
        """Setup SSH key authentication"""
        key_path = get_user_input("Enter SSH key file path: ")
        key_path = Path(key_path).expanduser()

        if not key_path.exists():
            print_error(f"Key file not found: {key_path}")
            return False

        try:
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            print_info(f"Connecting to {self.hostname} with SSH key...")
            self.ssh.connect(
                self.hostname,
                username=self.username,
                key_filename=str(key_path),
                timeout=10
            )
            self.sftp = self.ssh.open_sftp()
            print_success("Connected successfully with SSH key")
            return True

        except AuthenticationException:
            print_error("SSH key authentication failed")
            return False
        except SSHException as e:
            print_error(f"SSH connection error: {e}")
            return False
        except Exception as e:
            print_error(f"Connection error: {e}")
            return False

    def _setup_password_auth(self) -> bool:
        """Setup password authentication"""
        import getpass
        password = getpass.getpass(f"{Fore.CYAN}Enter password: {Style.RESET_ALL}")

        try:
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            print_info(f"Connecting to {self.hostname} with password...")
            self.ssh.connect(
                self.hostname,
                username=self.username,
                password=password,
                timeout=10
            )
            self.sftp = self.ssh.open_sftp()
            print_success("Connected successfully with password")
            return True

        except AuthenticationException:
            print_error("Password authentication failed")
            return False
        except SSHException as e:
            print_error(f"SSH connection error: {e}")
            return False
        except Exception as e:
            print_error(f"Connection error: {e}")
            return False

    def test_connection(self) -> bool:
        """Test the connection"""
        try:
            self.sftp.stat('.')
            print_success("Connection test passed")
            return True
        except Exception as e:
            print_error(f"Connection test failed: {e}")
            return False

    def close(self):
        """Close SSH/SFTP connection"""
        if self.sftp:
            self.sftp.close()
        if self.ssh:
            self.ssh.close()


# ============================================================================
# PATH CONFIGURATION
# ============================================================================

def get_path_configuration(connection: RemoteConnection) -> Tuple[str, Path]:
    """Get remote base path and local destination path"""
    print_header("STEP 2: PATH CONFIGURATION")

    # Get remote base directory
    while True:
        remote_path = get_user_input("Enter remote base directory path: ")
        try:
            connection.sftp.stat(remote_path)
            print_success(f"Remote path verified: {remote_path}")
            break
        except FileNotFoundError:
            print_error(f"Remote path does not exist: {remote_path}")
        except PermissionError:
            print_error(f"Permission denied accessing: {remote_path}")

    # Get local destination directory
    while True:
        local_path_str = get_user_input("Enter local destination directory path: ")
        local_path = Path(local_path_str).expanduser().resolve()

        if local_path.exists() and not local_path.is_dir():
            print_error(f"Path exists but is not a directory: {local_path}")
            continue

        if not local_path.exists():
            if get_yes_no(f"Create directory: {local_path}?", "y"):
                try:
                    local_path.mkdir(parents=True, exist_ok=True)
                    print_success(f"Directory created: {local_path}")
                    break
                except Exception as e:
                    print_error(f"Failed to create directory: {e}")
            continue

        print_success(f"Local path verified: {local_path}")
        break

    return remote_path, local_path


# ============================================================================
# REMOTE DIRECTORY SCANNING
# ============================================================================

def scan_remote_directory(connection: RemoteConnection, base_path: str) -> Dict[str, List[Dict]]:
    """Scan remote directory for PXD* folders and their files"""
    print_header("STEP 3: SCANNING REMOTE DIRECTORY")

    pxd_folders = {}

    try:
        print_info(f"Scanning {base_path} for PXD* folders...")
        items = connection.sftp.listdir_attr(base_path)

        pxd_items = [item for item in items if item.filename.startswith('PXD')]

        if not pxd_items:
            print_warning("No PXD* folders found in remote directory")
            return {}

        print_success(f"Found {len(pxd_items)} PXD* folder(s)")

        for item in pxd_items:
            if stat.S_ISDIR(item.st_mode):
                folder_name = item.filename
                folder_path = f"{base_path.rstrip('/')}/{folder_name}"

                try:
                    files = connection.sftp.listdir_attr(folder_path)
                    file_list = []

                    for file_item in files:
                        if stat.S_ISREG(file_item.st_mode):
                            file_list.append({
                                'name': file_item.filename,
                                'size': file_item.st_size,
                                'mtime': file_item.st_mtime,
                                'path': f"{folder_path}/{file_item.filename}"
                            })

                    if file_list:
                        pxd_folders[folder_name] = sorted(file_list, key=lambda x: x['name'])
                        print_success(f"  {folder_name}: {len(file_list)} file(s)")

                except PermissionError:
                    print_error(f"  {folder_name}: Permission denied")
                except Exception as e:
                    print_error(f"  {folder_name}: {e}")

    except PermissionError:
        print_error(f"Permission denied accessing base directory: {base_path}")
    except Exception as e:
        print_error(f"Error scanning directory: {e}")

    return pxd_folders


def display_folder_contents(folder_name: str, files: List[Dict]):
    """Display folder contents in a formatted tree"""
    print(f"\n{Fore.YELLOW}📁 {folder_name}{Style.RESET_ALL}")

    for i, file_info in enumerate(files):
        is_last = i == len(files) - 1
        prefix = "└── " if is_last else "├── "

        size_str = format_size(file_info['size'])
        mtime_str = format_datetime(file_info['mtime'])

        print(f"  {prefix}{file_info['name']} ({size_str}, {mtime_str})")


# ============================================================================
# INTERACTIVE FILE SELECTION
# ============================================================================

def interactive_file_selection(
    connection: RemoteConnection,
    pxd_folders: Dict[str, List[Dict]],
    local_path: Path
) -> Dict[str, List[Dict]]:
    """Interactively select files for copying"""
    print_header("STEP 4: INTERACTIVE FILE SELECTION")

    selections = {folder: [] for folder in pxd_folders}

    while True:
        print(f"\n{Fore.CYAN}{Style.BRIGHT}PXD Folders:{Style.RESET_ALL}")
        for i, folder_name in enumerate(pxd_folders.keys(), 1):
            selected_count = len(selections[folder_name])
            total_count = len(pxd_folders[folder_name])
            status = f"[{selected_count}/{total_count}]"
            print(f"  {i}. {folder_name} {Fore.YELLOW}{status}{Style.RESET_ALL}")

        print(f"\n  {len(pxd_folders) + 1}. Proceed with selections")
        print(f"  0. Cancel")

        choice = input(f"{Fore.CYAN}Enter folder number: {Style.RESET_ALL}").strip()

        if choice == '0':
            print_warning("Selection cancelled")
            return {}

        if choice == str(len(pxd_folders) + 1):
            break

        try:
            folder_idx = int(choice) - 1
            if 0 <= folder_idx < len(pxd_folders):
                folder_name = list(pxd_folders.keys())[folder_idx]
                _select_files_in_folder(
                    folder_name,
                    pxd_folders[folder_name],
                    selections[folder_name],
                    local_path
                )
            else:
                print_error("Invalid choice")
        except ValueError:
            print_error("Please enter a valid number")

    return selections


def _select_files_in_folder(
    folder_name: str,
    files: List[Dict],
    current_selections: List[Dict],
    local_path: Path
):
    """Select files within a specific folder"""
    print_header(f"SELECT FILES IN {folder_name}")

    display_folder_contents(folder_name, files)

    print(f"\n{Fore.CYAN}Options: (y)es, (n)o, (a)ll, (r)eset, (d)one{Style.RESET_ALL}")

    selected_indices = set()

    for i, file_info in enumerate(files):
        # Check if file already exists locally
        local_file = local_path / folder_name / file_info['name']
        already_exists = local_file.exists() and local_file.stat().st_size == file_info['size']

        if already_exists:
            print(f"  {i+1}. {file_info['name']} {Fore.YELLOW}[exists locally]{Style.RESET_ALL}")
            continue

        while True:
            size_str = format_size(file_info['size'])
            response = input(f"  {i+1}. {file_info['name']} ({size_str}) - Copy? (y/n/a/r/d): ").strip().lower()

            if response == 'y':
                selected_indices.add(i)
                break
            elif response == 'n':
                break
            elif response == 'a':
                # Select all remaining files
                for j in range(i, len(files)):
                    selected_indices.add(j)
                break
            elif response == 'r':
                # Reset selections
                selected_indices.clear()
                break
            elif response == 'd':
                # Done with this folder
                break
            else:
                print_error("Please enter y, n, a, r, or d")

            if response in ['a', 'r', 'd']:
                break

        if response == 'd':
            break

    # Update selections
    current_selections.clear()
    for idx in selected_indices:
        current_selections.append(files[idx])

    print_success(f"Selected {len(current_selections)} file(s) in {folder_name}")


# ============================================================================
# SELECTION REVIEW
# ============================================================================

def review_selections(
    selections: Dict[str, List[Dict]],
    local_path: Path
) -> bool:
    """Review and confirm file selections before copying"""
    print_header("STEP 5: SELECTION REVIEW")

    total_files = sum(len(files) for files in selections.values())
    total_size = sum(
        sum(file['size'] for file in files)
        for files in selections.values()
    )

    if total_files == 0:
        print_warning("No files selected for copying")
        return False

    print(f"{Fore.CYAN}{Style.BRIGHT}Summary of files to be copied:{Style.RESET_ALL}\n")

    for folder_name, files in selections.items():
        if files:
            folder_size = sum(f['size'] for f in files)
            print(f"{Fore.YELLOW}📁 {folder_name}{Style.RESET_ALL} → {local_path / folder_name}")
            print(f"   {len(files)} file(s), {format_size(folder_size)}")

            for file_info in files:
                print(f"   • {file_info['name']} ({format_size(file_info['size'])})")

    print(f"\n{Fore.CYAN}{Style.BRIGHT}Total:{Style.RESET_ALL}")
    print(f"  Files: {total_files}")
    print(f"  Size: {format_size(total_size)}")
    print(f"  Destination: {local_path}")

    print()
    return get_yes_no("Proceed with copying?", "y")


# ============================================================================
# FILE COPYING
# ============================================================================

def copy_files(
    connection: RemoteConnection,
    selections: Dict[str, List[Dict]],
    local_path: Path
) -> Dict[str, any]:
    """Copy selected files from remote to local"""
    print_header("STEP 6: COPYING FILES")

    stats = {
        'copied': 0,
        'skipped': 0,
        'failed': 0,
        'total_size': 0,
        'errors': []
    }

    total_files = sum(len(files) for files in selections.values())
    current_file = 0

    for folder_name, files in selections.items():
        if not files:
            continue

        local_folder = local_path / folder_name
        local_folder.mkdir(parents=True, exist_ok=True)

        for file_info in files:
            current_file += 1
            remote_file = file_info['path']
            local_file = local_folder / file_info['name']

            # Check if file already exists with correct size
            if local_file.exists() and local_file.stat().st_size == file_info['size']:
                print(f"[{current_file}/{total_files}] {file_info['name']} {Fore.YELLOW}[already exists]{Style.RESET_ALL}")
                stats['skipped'] += 1
                continue

            try:
                print(f"[{current_file}/{total_files}] {file_info['name']}... ", end='', flush=True)
                connection.sftp.get(remote_file, str(local_file))
                print(f"{Fore.GREEN}✓{Style.RESET_ALL}")
                stats['copied'] += 1
                stats['total_size'] += file_info['size']

            except PermissionError:
                print(f"{Fore.RED}✗{Style.RESET_ALL}")
                error_msg = f"{file_info['name']}: Permission denied"
                print_error(f"  {error_msg}")
                stats['failed'] += 1
                stats['errors'].append(error_msg)

            except FileNotFoundError:
                print(f"{Fore.RED}✗{Style.RESET_ALL}")
                error_msg = f"{file_info['name']}: Remote file not found"
                print_error(f"  {error_msg}")
                stats['failed'] += 1
                stats['errors'].append(error_msg)

            except Exception as e:
                print(f"{Fore.RED}✗{Style.RESET_ALL}")
                error_msg = f"{file_info['name']}: {str(e)}"
                print_error(f"  {error_msg}")
                stats['failed'] += 1
                stats['errors'].append(error_msg)

    return stats


# ============================================================================
# VERIFICATION
# ============================================================================

def verify_copied_files(
    connection: RemoteConnection,
    selections: Dict[str, List[Dict]],
    local_path: Path
) -> Dict[str, any]:
    """Verify copied files"""
    print_header("STEP 7: VERIFYING COPIED FILES")

    verification = {
        'verified': 0,
        'mismatched': 0,
        'missing': 0,
        'errors': []
    }

    for folder_name, files in selections.items():
        local_folder = local_path / folder_name

        for file_info in files:
            local_file = local_folder / file_info['name']

            if not local_file.exists():
                print_error(f"{folder_name}/{file_info['name']}: Local file missing")
                verification['missing'] += 1
                verification['errors'].append(f"{folder_name}/{file_info['name']}: Missing")
                continue

            local_size = local_file.stat().st_size
            remote_size = file_info['size']

            if local_size != remote_size:
                print_error(
                    f"{folder_name}/{file_info['name']}: "
                    f"Size mismatch (local: {local_size}, remote: {remote_size})"
                )
                verification['mismatched'] += 1
                verification['errors'].append(
                    f"{folder_name}/{file_info['name']}: Size mismatch"
                )
                continue

            print_success(f"{folder_name}/{file_info['name']}: OK ({format_size(local_size)})")
            verification['verified'] += 1

    return verification


# ============================================================================
# FINAL REPORT
# ============================================================================

def generate_final_report(
    copy_stats: Dict[str, any],
    verification: Dict[str, any],
    selections: Dict[str, List[Dict]],
    local_path: Path
):
    """Generate final report"""
    print_header("FINAL REPORT")

    print(f"{Fore.CYAN}{Style.BRIGHT}Copy Results:{Style.RESET_ALL}")
    print(f"  {Fore.GREEN}✓ Copied: {copy_stats['copied']} file(s){Style.RESET_ALL}")
    print(f"  {Fore.YELLOW}⊘ Skipped: {copy_stats['skipped']} file(s) (already existed){Style.RESET_ALL}")
    print(f"  {Fore.RED}✗ Failed: {copy_stats['failed']} file(s){Style.RESET_ALL}")
    print(f"  Total size copied: {format_size(copy_stats['total_size'])}")

    print(f"\n{Fore.CYAN}{Style.BRIGHT}Verification Results:{Style.RESET_ALL}")
    print(f"  {Fore.GREEN}✓ Verified: {verification['verified']} file(s){Style.RESET_ALL}")
    print(f"  {Fore.YELLOW}⚠ Mismatched: {verification['mismatched']} file(s){Style.RESET_ALL}")
    print(f"  {Fore.RED}✗ Missing: {verification['missing']} file(s){Style.RESET_ALL}")

    if copy_stats['errors']:
        print(f"\n{Fore.RED}{Style.BRIGHT}Errors during copy:{Style.RESET_ALL}")
        for error in copy_stats['errors']:
            print(f"  • {error}")

    if verification['errors']:
        print(f"\n{Fore.RED}{Style.BRIGHT}Verification errors:{Style.RESET_ALL}")
        for error in verification['errors']:
            print(f"  • {error}")

    print(f"\n{Fore.CYAN}{Style.BRIGHT}File Locations:{Style.RESET_ALL}")
    for folder_name in selections.keys():
        folder_path = local_path / folder_name
        if folder_path.exists():
            print(f"  {folder_path}")

    print(f"\n{Fore.GREEN}{Style.BRIGHT}✓ Remote files remain untouched on server{Style.RESET_ALL}")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution flow"""
    try:
        print(f"\n{Fore.CYAN}{Style.BRIGHT}")
        print("╔═══════════════════════════════════════════════════════════════════╗")
        print("║          REMOTE FILE COPIER - SELECTIVE FILE TRANSFER              ║")
        print("║                      SFTP/SSH BASED                                ║")
        print("╚═══════════════════════════════════════════════════════════════════╝")
        print(f"{Style.RESET_ALL}")

        # Step 1: Connection setup
        connection = RemoteConnection()
        if not connection.get_connection_details():
            return

        if not connection.test_connection():
            print_warning("Connection test failed, but continuing...")

        # Step 2: Path configuration
        remote_path, local_path = get_path_configuration(connection)

        # Step 3: Scan remote directory
        pxd_folders = scan_remote_directory(connection, remote_path)

        if not pxd_folders:
            print_warning("No folders to process")
            connection.close()
            return

        # Step 4: Interactive file selection
        selections = interactive_file_selection(connection, pxd_folders, local_path)

        if not selections or not any(selections.values()):
            print_warning("No files selected")
            connection.close()
            return

        # Step 5: Review selections
        if not review_selections(selections, local_path):
            print_warning("Operation cancelled by user")
            connection.close()
            return

        # Step 6: Copy files
        copy_stats = copy_files(connection, selections, local_path)

        # Step 7: Verify files
        verification = verify_copied_files(connection, selections, local_path)

        # Step 8: Final report
        generate_final_report(copy_stats, verification, selections, local_path)

        # Cleanup
        connection.close()
        print_success("\nConnection closed successfully\n")

    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Operation cancelled by user{Style.RESET_ALL}")
        try:
            connection.close()
        except:
            pass
        sys.exit(0)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        try:
            connection.close()
        except:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
