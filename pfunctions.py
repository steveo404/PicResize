# Common python functions

import os
import sys
import time
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

def fileCount(folder):
    # count the number of files in a directory
    count = 0

    for filename in os.listdir(folder):
        path = os.path.join(folder, filename)

        if os.path.isfile(path):
            count += 1
        elif os.path.isdir(path):
            count += fileCount(path)
    return count

    
def folder_rename(folder):
    # Renames folder to indicate pics are smaller
    orig_folder_path = folder
    new_folder_path = folder + "sm"

    try:
    # Rename the folder
        os.rename(orig_folder_path, new_folder_path)
    except OSError as e:
        print(f"Error renaming folder: {e}")

def rename_subdirectories(rootfolder):
    for root, dirs, files in os.walk(rootfolder, topdown=False):
        for dir in dirs:
            # Check to see if folder has already been renamed through prior run of script
            # Pull last two characters from folder name an if not "sm" change folder name
            dir_suffix = dir[-2:]
            if dir_suffix != "sm":
                rndir = os.path.join(root, dir)
                folder_rename(rndir)

def folder_copy(originalFolder, newFolder):
    # Creates a copy of the folder and contents

    # newFolder = originalFolder + "_sm"

    try:
        shutil.copytree(originalFolder, newFolder)
        print(f"Folder and contents successfully copied.  Proceeding with copied folder.")
        return newFolder
    except FileExistsError:
        print(f"Error: The destination folder '{newFolder}' already exists.")
    except Exception as e:
        print(f"An error occurred: {e}")

def select_folder():
    # Opens a folder selection dialog and prints the selected path.
    folder_path = filedialog.askdirectory(initialdir="/home/steveo/Documents/Code/Python/PicResize/4.0")

    if folder_path:  # Check if a folder was selected (not canceled)
        return folder_path
    else:
        print("Folder selection canceled.")