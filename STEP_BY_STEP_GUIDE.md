# COMPLETE STEP-BY-STEP GUIDE: Remote File Copier

## PART 1: INSTALLATION & SETUP

### Step 1: Verify Python Installation
```bash
python --version
```
**Expected**: Python 3.7 or higher

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install paramiko==3.4.0
pip install colorama==0.4.6
```

### Step 3: Verify Installation
```bash
python -c "import paramiko; import colorama; print('Ready to use!')"
```

---

## PART 2: PREPARING BEFORE YOU RUN

### Prerequisites for Remote PC:

1. **SSH Server Running**
   - Linux/Mac: `ssh-server` package installed and running
   - Windows: OpenSSH installed
   - Check: `ssh -V` should work

2. **Network Access**
   - Remote PC must be on network or accessible via IP
   - Port 22 (SSH) must be open
   - Test: `ping <remote_ip>` or `ping <hostname>`

3. **Remote User Account**
   - Valid username with read access to files
   - Either password or SSH key authentication set up

### Optional: Setup SSH Key (Recommended for Security)

**On your LOCAL machine (Windows/Mac/Linux):**

```bash
# Generate SSH key pair
ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa -N ""

# Display public key
cat ~/.ssh/id_rsa.pub
```

**On REMOTE machine:**
```bash
# Add your public key to remote authorized_keys
mkdir -p ~/.ssh
echo "YOUR_PUBLIC_KEY_HERE" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

---

## PART 3: RUNNING THE SCRIPT

### Start the Script
```bash
python remote_file_copier.py
```

---

## PART 4: INTERACTIVE WALKTHROUGH - STEP BY STEP

You'll see this banner:

```
╔═══════════════════════════════════════════════════════════════════╗
║          REMOTE FILE COPIER - SELECTIVE FILE TRANSFER              ║
║                      SFTP/SSH BASED                                ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## STEP 1: CONNECTION SETUP

**Screen Shows:**
```
===============================================================
            STEP 1: REMOTE CONNECTION SETUP
===============================================================

Enter remote PC hostname/IP:
```

### What to Enter:

**Option A: IP Address**
```
Enter remote PC hostname/IP: 192.168.1.100
```

**Option B: Hostname**
```
Enter remote PC hostname/IP: remote.example.com
```

**Option C: Localhost (for testing)**
```
Enter remote PC hostname/IP: localhost
```

**Next Prompt:**
```
Enter username:
```

### What to Enter:
```
Enter username: john_doe
```
(Use the username you have on the remote PC)

**Next Prompt:**
```
Select authentication method:
  1. SSH Key File
  2. Password
Enter choice (1 or 2):
```

### Choose One:

#### Option 1: SSH Key File (More Secure)
```
Enter choice (1 or 2): 1
Enter SSH key file path: ~/.ssh/id_rsa
```

**Expected Output:**
```
ℹ Connecting to 192.168.1.100 with SSH key...
✓ Connected successfully with SSH key
✓ Connection test passed
```

#### Option 2: Password
```
Enter choice (1 or 2): 2
Enter password: [your password will be hidden]
```

**Expected Output:**
```
ℹ Connecting to 192.168.1.100 with password...
✓ Connected successfully with password
✓ Connection test passed
```

---

## STEP 2: PATH CONFIGURATION

**Screen Shows:**
```
===============================================================
                STEP 2: PATH CONFIGURATION
===============================================================

Enter remote base directory path:
```

### What to Enter:

**Linux/Mac Example:**
```
Enter remote base directory path: /home/john/projects
✓ Remote path verified: /home/john/projects
```

**Windows Remote Example:**
```
Enter remote base directory path: C:\Users\john\Documents
✓ Remote path verified: C:\Users\john\Documents
```

**Next Prompt:**
```
Enter local destination directory path:
```

### What to Enter:

**Windows Local Example:**
```
Enter local destination directory path: D:\BackupData
✓ Directory created: D:\BackupData
✓ Local path verified: D:\BackupData
```

**Mac/Linux Local Example:**
```
Enter local destination directory path: ~/RemoteBackup
✓ Directory created: /Users/john/RemoteBackup
✓ Local path verified: /Users/john/RemoteBackup
```

---

## STEP 3: REMOTE DIRECTORY SCANNING

**Screen Shows:**
```
===============================================================
                STEP 3: SCANNING REMOTE DIRECTORY
===============================================================

ℹ Scanning /home/john/projects for PXD* folders...
✓ Found 3 PXD* folder(s)
✓ PXD_20240301: 45 file(s)
✓ PXD_20240302: 38 file(s)
✓ PXD_20240303: 52 file(s)
```

**What's Happening:**
- Script searches for folders starting with "PXD"
- Counts files in each folder
- Lists them for you to browse

---

## STEP 4: INTERACTIVE FILE SELECTION

**Screen Shows:**
```
===============================================================
            STEP 4: INTERACTIVE FILE SELECTION
===============================================================

PXD Folders:
  1. PXD_20240301 [0/45]
  2. PXD_20240302 [0/38]
  3. PXD_20240303 [0/52]

  4. Proceed with selections
  0. Cancel

Enter folder number:
```

### What to Do:

**Select a Folder to Browse:**
```
Enter folder number: 1
```

**You'll See Files in That Folder:**
```
===============================================================
                SELECT FILES IN PXD_20240301
===============================================================

📁 PXD_20240301
  ├── config.xml (2.34 MB, 2024-03-01 14:23:45)
  ├── database.db (156.78 MB, 2024-03-01 15:10:22)
  ├── report.pdf (8.45 MB, 2024-03-01 09:50:10)
  ├── data_archive.zip (512.45 MB, 2024-02-28 23:15:30)
  └── log_file.txt (1.23 MB, 2024-03-01 16:55:02)

Options: (y)es, (n)o, (a)ll, (r)eset, (d)one
```

### For Each File, Answer:

```
  1. config.xml (2.34 MB) - Copy? (y/n/a/r/d): y
  2. database.db (156.78 MB) - Copy? (y/n/a/r/d): y
  3. report.pdf (8.45 MB) - Copy? (y/n/a/r/d): n
  4. data_archive.zip (512.45 MB) - Copy? (y/n/a/r/d): a
  5. log_file.txt [exists locally]
```

### Response Codes:

| Code | Meaning | Example |
|------|---------|---------|
| `y` | Copy this file | Copy single file |
| `n` | Skip this file | Skip large file you don't need |
| `a` | Copy ALL remaining files | Quick selection of rest |
| `r` | Reset (uncopy all in folder) | Changed your mind, restart |
| `d` | Done with this folder | Move to next folder |

### After Folder Selection:
```
✓ Selected 38 file(s) in PXD_20240301

PXD Folders:
  1. PXD_20240301 [38/45]
  2. PXD_20240302 [0/38]
  3. PXD_20240303 [0/52]

  4. Proceed with selections
  0. Cancel

Enter folder number: 2
```

**Repeat for each folder you want to copy from.**

**When Done Selecting:**
```
Enter folder number: 4
```

---

## STEP 5: SELECTION REVIEW

**Screen Shows:**
```
===============================================================
                STEP 5: SELECTION REVIEW
===============================================================

Summary of files to be copied:

📁 PXD_20240301 → D:\BackupData\PXD_20240301
   38 file(s), 678.90 MB
   • config.xml (2.34 MB)
   • database.db (156.78 MB)
   • data_archive.zip (512.45 MB)
   • log_file.txt (1.23 MB)

📁 PXD_20240302 → D:\BackupData\PXD_20240302
   25 file(s), 445.67 MB
   • image_001.jpg (5.23 MB)
   • image_002.jpg (4.89 MB)
   [... more files ...]

Total:
  Files: 63
  Size: 1.12 GB
  Destination: D:\BackupData

Proceed with copying? (y/n) [y]:
```

### What to Do:
```
Proceed with copying? (y/n) [y]: y
```

Or cancel if you want to change selections:
```
Proceed with copying? (y/n) [y]: n
```

---

## STEP 6: COPYING FILES

**Screen Shows:**
```
===============================================================
                STEP 6: COPYING FILES
===============================================================

[1/63] config.xml... ✓
[2/63] database.db... ✓
[3/63] report.pdf... ✓
[4/63] data_archive.zip... ✓
[5/63] log_file.txt [already exists]
[6/63] image_001.jpg... ✓
[7/63] image_002.jpg... ✗
  ✗ image_002.jpg: Permission denied
[8/63] image_003.jpg... ✓
```

### What's Happening:

| Symbol | Meaning |
|--------|---------|
| ✓ | File copied successfully |
| ✗ | File copy failed (error shown) |
| [already exists] | File already there, skipped |

**The script continues even if errors occur!**

---

## STEP 7: VERIFICATION

**Screen Shows:**
```
===============================================================
                STEP 7: VERIFYING COPIED FILES
===============================================================

✓ PXD_20240301/config.xml: OK (2.34 MB)
✓ PXD_20240301/database.db: OK (156.78 MB)
✓ PXD_20240301/data_archive.zip: OK (512.45 MB)
✓ PXD_20240302/image_001.jpg: OK (5.23 MB)
✗ PXD_20240302/image_002.jpg: Size mismatch (local: 4856000, remote: 4857000)
✓ PXD_20240302/image_003.jpg: OK (4.91 MB)
```

**What's Being Checked:**
- Does file exist locally?
- Does file size match remote original?
- Are there any missing files?

---

## STEP 8: FINAL REPORT

**Screen Shows:**
```
===============================================================
                    FINAL REPORT
===============================================================

Copy Results:
  ✓ Copied: 61 file(s)
  ⊘ Skipped: 2 file(s) (already existed)
  ✗ Failed: 1 file(s)
  Total size copied: 1.10 GB

Verification Results:
  ✓ Verified: 61 file(s)
  ⚠ Mismatched: 1 file(s)
  ✗ Missing: 0 file(s)

Errors during copy:
  • image_002.jpg: Permission denied

Verification errors:
  • PXD_20240302/image_004.jpg: Size mismatch

File Locations:
  D:\BackupData\PXD_20240301
  D:\BackupData\PXD_20240302
  D:\BackupData\PXD_20240303

✓ Remote files remain untouched on server

✓ Connection closed successfully
```

---

## COMPLETE EXAMPLE WALKTHROUGH

### Starting Fresh:

```bash
$ python remote_file_copier.py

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
Enter password: [hidden]
ℹ Connecting to 192.168.1.50 with password...
✓ Connected successfully with password
✓ Connection test passed

===============================================================
                STEP 2: PATH CONFIGURATION
===============================================================

Enter remote base directory path: /mnt/backup
✓ Remote path verified: /mnt/backup

Enter local destination directory path: D:\LocalBackup
Create directory: D:\LocalBackup? (y/n) [y]: y
✓ Directory created: D:\LocalBackup
✓ Local path verified: D:\LocalBackup

===============================================================
                STEP 3: SCANNING REMOTE DIRECTORY
===============================================================

ℹ Scanning /mnt/backup for PXD* folders...
✓ Found 2 PXD* folder(s)
✓ PXD_Project_A: 24 file(s)
✓ PXD_Project_B: 17 file(s)

===============================================================
            STEP 4: INTERACTIVE FILE SELECTION
===============================================================

PXD Folders:
  1. PXD_Project_A [0/24]
  2. PXD_Project_B [0/17]

  3. Proceed with selections
  0. Cancel

Enter folder number: 1

===============================================================
                SELECT FILES IN PXD_Project_A
===============================================================

📁 PXD_Project_A
  ├── part1.zip (250.50 MB, 2024-03-10 10:20:15)
  ├── part2.zip (245.30 MB, 2024-03-10 10:22:45)
  ├── part3.zip (238.90 MB, 2024-03-10 10:25:10)
  ├── metadata.json (0.50 MB, 2024-03-10 10:15:30)
  └── readme.txt (0.05 MB, 2024-03-10 10:14:00)

Options: (y)es, (n)o, (a)ll, (r)eset, (d)one
  1. part1.zip (250.50 MB) - Copy? (y/n/a/r/d): y
  2. part2.zip (245.30 MB) - Copy? (y/n/a/r/d): y
  3. part3.zip (238.90 MB) - Copy? (y/n/a/r/d): y
  4. metadata.json (0.50 MB) - Copy? (y/n/a/r/d): y
  5. readme.txt (0.05 MB) - Copy? (y/n/a/r/d): y
✓ Selected 5 file(s) in PXD_Project_A

PXD Folders:
  1. PXD_Project_A [5/24]
  2. PXD_Project_B [0/17]

  3. Proceed with selections
  0. Cancel

Enter folder number: 2

===============================================================
                SELECT FILES IN PXD_Project_B
===============================================================

📁 PXD_Project_B
  ├── final_report.pdf (5.20 MB, 2024-03-09 14:30:20)
  ├── analysis.xlsx (3.10 MB, 2024-03-09 14:35:45)
  └── [... 15 more files ...]

Options: (y)es, (n)o, (a)ll, (r)eset, (d)one
  1. final_report.pdf (5.20 MB) - Copy? (y/n/a/r/d): a
✓ Selected 17 file(s) in PXD_Project_B

PXD Folders:
  1. PXD_Project_A [5/24]
  2. PXD_Project_B [17/17]

  3. Proceed with selections
  0. Cancel

Enter folder number: 3

===============================================================
                STEP 5: SELECTION REVIEW
===============================================================

Summary of files to be copied:

📁 PXD_Project_A → D:\LocalBackup\PXD_Project_A
   5 file(s), 734.75 MB
   • part1.zip (250.50 MB)
   • part2.zip (245.30 MB)
   • part3.zip (238.90 MB)
   • metadata.json (0.50 MB)
   • readme.txt (0.05 MB)

📁 PXD_Project_B → D:\LocalBackup\PXD_Project_B
   17 file(s), 127.45 MB
   • final_report.pdf (5.20 MB)
   • analysis.xlsx (3.10 MB)
   [... 15 more files ...]

Total:
  Files: 22
  Size: 862.20 MB
  Destination: D:\LocalBackup

Proceed with copying? (y/n) [y]: y

===============================================================
                STEP 6: COPYING FILES
===============================================================

[1/22] part1.zip... ✓
[2/22] part2.zip... ✓
[3/22] part3.zip... ✓
[4/22] metadata.json... ✓
[5/22] readme.txt... ✓
[6/22] final_report.pdf... ✓
[7/22] analysis.xlsx... ✓
[8/22] data_2024_03.csv... ✓
[9/22] data_2024_02.csv... ✓
[10/22] data_2024_01.csv... ✓
[11/22] charts.pptx... ✓
[12/22] notes.docx... ✓
[13/22] budget.xlsx... ✓
[14/22] calendar.ics... ✓
[15/22] backup_01.tar.gz... ✓
[16/22] backup_02.tar.gz... ✓
[17/22] backup_03.tar.gz... ✓
[18/22] images.zip... ✓
[19/22] videos.zip... ✓
[20/22] archive.7z... ✓
[21/22] config.ini... ✓
[22/22] settings.json... ✓

===============================================================
                STEP 7: VERIFYING COPIED FILES
===============================================================

✓ PXD_Project_A/part1.zip: OK (250.50 MB)
✓ PXD_Project_A/part2.zip: OK (245.30 MB)
✓ PXD_Project_A/part3.zip: OK (238.90 MB)
✓ PXD_Project_A/metadata.json: OK (0.50 MB)
✓ PXD_Project_A/readme.txt: OK (0.05 MB)
✓ PXD_Project_B/final_report.pdf: OK (5.20 MB)
✓ PXD_Project_B/analysis.xlsx: OK (3.10 MB)
✓ PXD_Project_B/data_2024_03.csv: OK (1.20 MB)
✓ PXD_Project_B/data_2024_02.csv: OK (1.15 MB)
✓ PXD_Project_B/data_2024_01.csv: OK (1.10 MB)
✓ PXD_Project_B/charts.pptx: OK (2.50 MB)
✓ PXD_Project_B/notes.docx: OK (0.80 MB)
✓ PXD_Project_B/budget.xlsx: OK (1.30 MB)
✓ PXD_Project_B/calendar.ics: OK (0.25 MB)
✓ PXD_Project_B/backup_01.tar.gz: OK (10.50 MB)
✓ PXD_Project_B/backup_02.tar.gz: OK (12.30 MB)
✓ PXD_Project_B/backup_03.tar.gz: OK (11.80 MB)
✓ PXD_Project_B/images.zip: OK (45.60 MB)
✓ PXD_Project_B/videos.zip: OK (25.40 MB)
✓ PXD_Project_B/archive.7z: OK (18.10 MB)
✓ PXD_Project_B/config.ini: OK (0.15 MB)
✓ PXD_Project_B/settings.json: OK (0.20 MB)

===============================================================
                    FINAL REPORT
===============================================================

Copy Results:
  ✓ Copied: 22 file(s)
  ⊘ Skipped: 0 file(s) (already existed)
  ✗ Failed: 0 file(s)
  Total size copied: 862.20 MB

Verification Results:
  ✓ Verified: 22 file(s)
  ⚠ Mismatched: 0 file(s)
  ✗ Missing: 0 file(s)

File Locations:
  D:\LocalBackup\PXD_Project_A
  D:\LocalBackup\PXD_Project_B

✓ Remote files remain untouched on server

✓ Connection closed successfully
```

---

## COMMON SCENARIOS & WHAT TO DO

### Scenario 1: File Already Exists
```
[5/63] document.pdf [exists locally]
```
**Action**: Script automatically skips it. If you want to re-copy, manually delete the local file first.

### Scenario 2: Connection Failed
```
✗ SSH connection error: Connection refused
```
**Action**:
1. Verify remote PC IP is correct: `ping 192.168.1.100`
2. Verify SSH is running on remote
3. Try again with different IP/hostname

### Scenario 3: Permission Denied
```
[7/63] sensitive_file.db... ✗
  ✗ sensitive_file.db: Permission denied
```
**Action**: Script continues with other files. Files that failed are logged in final report.

### Scenario 4: Wrong Password/Key
```
✗ Authentication failed
```
**Action**: Retry with correct credentials

### Scenario 5: Local Disk Full
```
[15/63] large_file.zip... ✗
  ✗ large_file.zip: No space left on device
```
**Action**: Free up disk space and run again. Already copied files will be skipped.

---

## TIPS FOR BEST RESULTS

✓ **Start Small**: Copy 1 folder first to test workflow
✓ **Check Permissions**: Ensure you have read access to remote files
✓ **Verify Network**: Test connectivity before running script
✓ **Use SSH Keys**: More secure and faster than passwords
✓ **Monitor Progress**: Watch the [X/Y] counter
✓ **Check Final Report**: Always review errors/failures at end

---

## TROUBLESHOOTING QUICK REFERENCE

| Problem | Solution |
|---------|----------|
| "Connection refused" | Check IP/hostname and SSH running |
| "Authentication failed" | Verify username, password, or SSH key |
| "Permission denied" | Check file permissions on remote |
| "No such file or directory" | Verify remote path exists |
| "Connection timeout" | Network too slow or unreachable |
| "No PXD* folders found" | Check remote path for PXD folders |
| Files copy but show mismatched | Network interruption, try again |

---

## YOU'RE READY TO USE IT!

Just run: `python remote_file_copier.py`

Follow the prompts step-by-step as shown in this guide.
