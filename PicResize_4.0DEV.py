# Script Name:  PicResize
# Author:       Steveo
# Created:      9/21/2025
# Version:      3.0
# 
# Purpose:
# Resize photos - specifically jpgs to a smaller size using PIL
# Version - For Windows and using tkinter for dialogs
# 2.1 - Keep image orientation - adding ImageOps
# 3.0 - Create copy of original folder and use that for resizing
#       Avoids user corrupting/resizing orginal photos
# 3.1 - Moved some folder functions to external file pfunctions

import os
import sys
import time
import shutil
from PIL import Image, ImageFile, ImageOps
ImageFile.LOAD_TRUNCATED_IMAGES = True
import tkinter as tk
from tkinter import filedialog, messagebox

from CTkMessagebox import CTkMessagebox
import customtkinter

# Import my common python functions
import pfunctions


def select_folder():
    # Opens a folder selection dialog and prints the selected path.
    folder_path = filedialog.askdirectory(initialdir="/home/steveo/Pictures")

    if folder_path:  # Check if a folder was selected (not canceled)
        return folder_path
    else:
        print("Folder selection canceled.")
    

def folder_copy(originalFolder):
    # Creates a copy of the folder and contents for sizing
    # This avoids corrupting the original photos
    # Message box asks if users wants to create copy

    long_message = '''
    Would you like to copy the following folder and contents?

    This prevents modifying original files.\n
    '''
    long_message2 = '''
    \n    Confirm you wish to proceed with copy (YES)
    
    Otherwise (NO) the selected folder will be MODIFIED!'''

    response = messagebox.askyesno("Picture Resize!", long_message + originalFolder + long_message2)
    newFolder = originalFolder + "_sm"

    if response: # User clicked Yes
        pfunctions.folder_copy(originalFolder, newFolder)
    else: # User clicked No
        print("Proceeding with selected folder.")
        result = "no"
        #return result

def ask_to_continue(picfolder):
    # Message box warning - letting user know they will be resizing photos in folder
    response = messagebox.askyesno("Picture Resize!", "You are about to change the size of pictures in " + picfolder + ". \n\nConfirm you wish to continue with the operation")
    if response:  # User clicked 'Yes'
        print("Continuing with the resize...")

    else:  # User clicked 'No'
        print("Stopping the operation.")
        result = "no"
        #return result

root = tk.Tk()
root.withdraw()  # Hide the main Tkinter window

print("Opening file selection...")

# Call select_folder to allow user to choose directory vs. static assignment as above
imagedirectory = select_folder()

# Check that a directory was selected else end the script
if imagedirectory is None:
    print("No folder selected, ending script")
    sys.exit(0)

#********DEBUGGING*******
folder_copy(imagedirectory)
sys.exit(0)

# Get the number of files
numberfiles = pfunctions.fileCount(imagedirectory)

# Set start time of script
start_time = time.perf_counter()

filecount = 0
totalspacesaved = 0
movedfiles = 0
filesreduced = 0
removedCount = 0
skippedfiles = 0


# Last chance to see if user wants to continue - if NO script stops
stoporgo = ask_to_continue(imagedirectory)
if stoporgo == "no":
    sys.exit(0)

# Cycle through directory to get image files
for root, dirs, files in os.walk(imagedirectory):
    for picFile in files:
        if picFile.endswith(".jpg") or picFile.endswith(".JPG"):
            picFile_withoutext, _ = os.path.splitext(picFile)
            suffixtext = picFile_withoutext[-2:]
            # This is to check if the script has run previously and already reduced files
            # Check if suffix of "sm" does not exist and then proceed with resize
            if suffixtext != "sm":
                picFileDirectory = os.path.join(root, picFile)
                #print(picFileDirectory) - #included for troubleshooting images

                # Calculate original file size
                orgfilesize = os.path.getsize(picFileDirectory)

                if orgfilesize > 1000000:
                    # Open image to be processed
                    with Image.open(picFileDirectory) as image:  # Using with statement to close out open file for deletion
                    #oldcode: image = Image.open(picFileDirectory)
                        #***KEEP ORIENTATION***
                        image = ImageOps.exif_transpose(image)

                        # Scale image to 50% of size based on x and y div 2
                        image50 = image.resize((int(image.size[0] / 1.0), int(image.size[1] / 1.0)))
                    
                        # Create new file name
                        imagename = os.path.join(root, picFile[:-4] + "_sm" + ".JPG")
                        image50.save(imagename)

                        # Calculate reduced file size
                        redfilesize = os.path.getsize(imagename)

                        # Calculate amout of space saved in MBs
                        spacesaved = orgfilesize - redfilesize
                        spacesaved = spacesaved / (1024 * 1024)
                        totalspacesaved = totalspacesaved + spacesaved

                        filesreduced += 1

                    # Remove original file as no longer needed
                    try:
                        os.remove(picFileDirectory)
                        removedCount += 1
                    except Exception as e:
                        #print(e)  - only print for debugging
                        pass
            else:
                skippedfiles += 1
        filecount += 1
        # Calculate remaining files and then print results
        remainder = numberfiles - filecount
        print(f"Remaining files: {remainder}     ", end='\r')
            
end_time = time.perf_counter()
execution_time = end_time - start_time
print(f"Execution time: {execution_time:.4f} seconds")
print(f"Total space saved (MBs): {totalspacesaved}")
print(f"Number of skipped files: {skippedfiles}")
print(f"Number of files reduced: {filesreduced}")
print(f"Number of files: {filecount}")

# Rename all the subdirectories to the root folder
pfunctions.rename_subdirectories(imagedirectory)

print("Resize complete - sub folder(s) renamed")

# Prompt to keep cmd open for closure
k=input("press Enter to exit")