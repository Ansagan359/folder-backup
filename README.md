# Folder Backup

A single-file **backup script**: zips a folder into timestamped archives and
keeps only the newest N (rotation), so backups never eat the disk. Standard
library only - perfect for cron or Windows Task Scheduler.

```
python backup.py ~/Documents/projects --keep 14
created projects-20260702-070001.zip  (312 files, 48.2 MB)
rotated out projects-20260618-070001.zip
```

- Timestamped archives: `name-YYYYMMDD-HHMMSS.zip`
- Rotation with `--keep N` (default 7)
- Skips junk automatically: .git, node_modules, __pycache__, venv…
- Refuses to back a folder up into itself

Schedule: `0 3 * * * python3 /path/backup.py /data --dest /backups`. MIT license.
