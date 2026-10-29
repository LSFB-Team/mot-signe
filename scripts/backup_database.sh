#!/bin/bash

# A function to create a zipped backup of a folder with a timestamp.
# It takes two parameters:
# Parameter 1: The source directory to back up.
# Parameter 2: The destination directory to save the backup in.
backup_folder() {
  local source_dir=$1
  local dest_dir=$2

  # Check if the source directory exists
  if [ ! -d "$source_dir" ]; then
    echo "Error: Source directory '$source_dir' does not exist."
    return 1 # return with an error code
  fi

  # Create the destination directory if it doesn't exist
  mkdir -p "$dest_dir"

  # Create the filename
  local source_name=$(basename "$source_dir")
  local timestamp=$(date +%Y-%m-%d-%H-%M-%S)
  local backup_file="${dest_dir}/${source_name}.${timestamp}.zip"

  # Create the backup
  echo "Backing up '$source_dir' to '$backup_file'..."
  zip -r "$backup_file" "$source_dir"
  echo "Backup complete."
}


backup_database() {
  echo "--- Starting database backup ---"
  local data_folder="./database/data"
  local backups_folder="./backups"
  echo "Backing up documents..."
  backup_folder "$data_folder" "$backups_folder"

  echo "--- All backup operations are finished ---"
}


backup_database