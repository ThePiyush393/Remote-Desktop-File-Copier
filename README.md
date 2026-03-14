# Remote File Copier - Selective File Transfer via SFTP

A comprehensive Python script for selective file copying from remote PCs to local machines using SCP/SFTP with interactive file selection, progress tracking, and verification.

## Features

✓ **SSH/SFTP Connection**
- SSH Key authentication or password authentication
- Connection testing and error handling
- Automatic host key policy

✓ **Interactive File Selection**
- Browse remote directories with file metadata (size, modification date)
- Interactive y/n/a prompts for each file
- Skip files that already exist locally
- Modify selections before proceeding

✓ **Smart Copying**
- Maintains remote folder structure locally
- Real-time progress indicators
- Automatic directory creation
- Skip already-copied files (by size verification)

✓ **Verification & Reporting**
- Verify file integrity (size matching)
- Detailed error logging
- Final summary report with statistics
- Organized file tree display

✓ **Cross-Platform Support**
- Windows, Linux, and macOS compatible
- Proper path handling with pathlib
- Colored terminal output

## Requirements

- Python 3.7+
- SSH server running on remote PC
- SFTP access to remote PC

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install paramiko colorama
```

### 2. Optional: Generate SSH Key (Linux/Mac/Windows Git Bash)

If you prefer key-based authentication:

```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa
```

Then add your public key to the remote PC:

```bash
ssh-copy-id -i ~/.ssh/id_rsa.pub username@remote_host
```

## Usage

### Basic Usage

```bash
python remote_file_copier.py
```

### Step-by-Step Workflow

1. **Connection Setup**
   - Enter remote PC hostname/IP
   - Enter username
   - Choose authentication method (SSH key or password)
   - Script tests the connection

2. **Path Configuration**
   - Enter remote base directory path (e.g., `/home/user/data`)
   - Enter local destination directory path (e.g., `~/RemoteBackup`)
   - Script creates local directory if needed

3. **Remote Scanning**
   - Script scans for all `PXD*` folders
   - Lists all files with size and modification date
   - Displays organized tree view

4. **Interactive Selection**
   - Browse each PXD folder
   - Choose files to copy:
     - `y` = Copy this file
     - `n` = Skip this file
     - `a` = Copy all remaining files in folder
     - `r` = Reset selections
     - `d` = Done with this folder
   - Already-copied files are automatically detected and skipped

5. **Selection Review**
   - Review summary of files to copy
   - Total count and size
   - Confirm before proceeding

6. **Copying**
   - Real-time progress: `[X/Y] filename... ✓`
   - Automatic error handling
   - Continues on errors, logs failures

7. **Verification**
   - Verifies each copied file exists
   - Checks file sizes match remote originals
   - Reports any mismatches or failures

8. **Final Report**
   - Total files copied
   - Total files skipped (already existed)
   - Total data transferred
   - Errors or failures (if any)
   - Local file locations

## Example Scenarios

### Scenario 1: SSH Key Authentication

```
Enter remote PC hostname/IP: 192.168.1.100
Enter username: john
Select authentication method:
  1. SSH Key File
  2. Password
Enter choice (1 or 2): 1
Enter SSH key file path: ~/.ssh/id_rsa
✓ Connected successfully with SSH key

Enter remote base directory path: /home/john/projects
✓ Remote path verified: /home/john/projects

Enter local destination directory path: ~/RemoteBackup
✓ Directory created: /Users/john/RemoteBackup
✓ Local path verified: /Users/john/RemoteBackup

[Scanning begins...]
Found 3 PXD* folder(s)
✓ PXD_20240301: 45 file(s)
✓ PXD_20240302: 38 file(s)
✓ PXD_20240303: 52 file(s)
```

### Scenario 2: Password Authentication

```
Enter remote PC hostname/IP: remote.example.com
Enter username: alice
Select authentication method:
  1. SSH Key File
  2. Password
Enter choice (1 or 2): 2
Enter password: [hidden input]
✓ Connected successfully with password
```

### Scenario 3: Existing Files

```
[4/10] document.pdf [exists locally]
[5/10] report.docx - Copy? (y/n/a/r/d): n
[6/10] image.png - Copy? (y/n/a/r/d): a
✓ Selected 45 file(s) in PXD_20240301
```

## Output Example

```
╔═══════════════════════════════════════════════════════════════════╗
║          REMOTE FILE COPIER - SELECTIVE FILE TRANSFER              ║
║                      SFTP/SSH BASED                                ║
╚═══════════════════════════════════════════════════════════════════╝

===============================================================
            STEP 1: REMOTE CONNECTION SETUP
===============================================================

Enter remote PC hostname/IP: 192.168.1.50
Enter username: backup_user
Select authentication method:
  1. SSH Key File
  2. Password
Enter choice (1 or 2): 2
Enter password:
ℹ Connecting to 192.168.1.50 with password...
✓ Connected successfully with password

===============================================================
                STEP 6: COPYING FILES
===============================================================

[1/47] config.xml... ✓
[2/47] datafile.dat... ✓
[3/47] database.db... ✗
  ✗ database.db: Permission denied
[4/47] index.json... ✓
...

===============================================================
                    FINAL REPORT
===============================================================

Copy Results:
  ✓ Copied: 45 file(s)
  ⊘ Skipped: 2 file(s) (already existed)
  ✗ Failed: 1 file(s)
  Total size copied: 2.34 GB

Verification Results:
  ✓ Verified: 45 file(s)
  ⚠ Mismatched: 0 file(s)
  ✗ Missing: 0 file(s)

File Locations:
  /Users/john/RemoteBackup/PXD_20240301
  /Users/john/RemoteBackup/PXD_20240302
  /Users/john/RemoteBackup/PXD_20240303

✓ Remote files remain untouched on server

✓ Connection closed successfully
```

## Error Handling

The script handles various error scenarios:

| Error | Handling |
|-------|----------|
| Connection timeout | Displays error, prompts retry |
| SSH key not found | Validates path before connecting |
| Authentication failed | Clear error message, prompts retry |
| Permission denied | Logs error, continues with other files |
| Remote path not found | Validates before proceeding |
| Disk space issues | Paramiko handles, error logged |
| File size mismatch | Detected in verification step |
| Network interruption | Logs failed transfer, continues |

## Troubleshooting

### Connection Refused
- Verify remote PC IP/hostname is correct
- Ensure SSH server is running on remote PC
- Check firewall rules allow SSH (port 22 by default)

### Authentication Failed
- Verify username is correct
- Ensure SSH key file path is correct (use full path or ~)
- For password auth: verify credentials are correct
- Check remote user permissions

### Permission Denied
- Ensure user has read permissions on remote files
- Check if remote path is accessible by the user
- Verify SSH key has proper permissions (600)

### Files Not Copying
- Check local disk has sufficient space
- Verify write permissions on local destination
- Check network connectivity
- Review error logs for specific issues

### Slow Transfer Speed
- Network bandwidth may be limited
- Check if remote system is under heavy load
- Consider copying in batches
- Verify no rate limiting is active

## Advanced Usage

### Copying Only Specific File Types

You can modify the script or use file selection to copy only:
- Copy text files only: Skip binary files in selection
- Copy recent files only: Check modification dates before selecting
- Copy files above certain size: Manually select based on size display

### Resume Incomplete Transfers

Files already copied (verified by size) will be skipped:
1. Run the script again
2. Select the same folders
3. Previously copied files will show "[exists locally]"
4. Continue with remaining files

### Manual SSH Configuration

If SFTP auto-detection fails, ensure SSH server config:

```bash
# On remote PC (Linux)
sudo apt install openssh-server
sudo systemctl start ssh
sudo systemctl enable ssh
```

Or for Windows, use OpenSSH or similar SSH server.

## Performance Notes

- **Small files (< 1MB)**: Very fast, limited by SSH overhead
- **Large files (> 100MB)**: Speed limited by network bandwidth
- **Many files**: Consider selecting folders in batches
- **Slow networks**: Script has 10-second timeout (configurable)

## Security Considerations

✓ Passwords are input securely (not echoed to terminal)
✓ SSH keys are never transmitted
✓ Connection uses SSH standard encryption
✓ Remote files remain untouched
✓ No credentials are saved or logged

⚠ **Important**: Keep SSH private keys safe
⚠ **Important**: Ensure remote SSH server is properly secured

## License

This script is provided as-is for educational and personal use.

## Support

For issues or questions:
1. Check error messages in output
2. Review the Troubleshooting section
3. Verify SSH connectivity manually: `ssh username@hostname`
4. Check SSH server logs on remote PC

## Code Structure

```
remote_file_copier.py
├── Utility Functions (formatting, user input)
├── RemoteConnection Class (SSH/SFTP management)
├── Path Configuration (setup local/remote paths)
├── Remote Directory Scanning (find PXD* folders)
├── Interactive File Selection (user chooses files)
├── Selection Review (confirmation before copy)
├── File Copying (transfer with progress)
├── Verification (integrity checking)
├── Final Report (summary statistics)
└── Main Execution (workflow orchestration)
```

All functions are well-commented for easy modification.
