# Script Name:  PicResize_Qt
# Author:       Steveo
# 
# Purpose:
# 
# Latest change 

import os
import sys
import time
import shutil
from PIL import Image, ImageFile, ImageOps

from time import sleep

from PyQt5.QtCore import Qt, QTimer
from PyQt5 import QtWidgets, uic
from PyQt5.QtWidgets import QMessageBox, QFileDialog

from PRMain import Ui_MainWindow

# Import my common python functions
import pfunctions

copyBoxChecked = True
deleteBoxChecked = False

def main_execute_resize(folder_dialog):
    # Get the number of files
    numberfiles = pfunctions.fileCount(folder_dialog)

    # Set start time of script
    start_time = time.perf_counter()

    filecount = 0
    totalspacesaved = 0
    movedfiles = 0
    filesreduced = 0
    removedCount = 0
    skippedfiles = 0

    # Perform the picture resize
    print(folder_dialog)
    FinalResults()
    # Cycle through directory to get image files
    for root, dirs, files in os.walk(folder_dialog):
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

def FinalResults():
    # Notification that Resize is complete
    msg = QMessageBox()
    msg = QMessageBox()
    msg.setWindowTitle("Notification")
    msg.setText("Resize COMPLETE!")
    msg.setIcon(QMessageBox.Icon.NoIcon)

    # Display the dialog
    msg.exec()


class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        self.pbExit.clicked.connect(self.leave_program)
        self.pbContinue.clicked.connect(self.select_folder)
        self.pbResize.clicked.connect(self.begin_resize)
        self.cbCopy.toggled.connect(self.handle_copytoggle)
        self.cbDeleteOriginal.toggled.connect(self.handle_deletetoggle)
        self.setWindowTitle("Picture Resize")
        self.txtPicPath.hide()
        self.pbResize.hide()

    # Capture check box to copy the folder of pictures
    def handle_copytoggle(self, checked):
        # Set variable to global and mark as checked (true) or not (false)
        global copyBoxChecked
        if checked:
            copyBoxChecked = True
        else:
            copyBoxChecked = False

    # Capture check box to copy the folder of pictures
    def handle_deletetoggle(self, checked):
        # Set variable to global and mark as checked (true) or not (false)
        global deleteBoxChecked
        if checked:
            deleteBoxChecked = True
        else:
            deleteBoxChecked = False    

    def select_folder(self):
        global folder_dialog
        folder_dialog = QFileDialog.getExistingDirectory(
            self,
            directory = "/home/steveo/Pictures",
            caption = "Select folder of pictures to resize"
            )

        if folder_dialog:
            self.txtPicPath.setText(folder_dialog)
        self.txtPicPath.show()
        self.pbResize.show()
        
        

    def begin_resize(self):
        # Final confirmation to proceed
        reply = QMessageBox.question(
        self,
        'Confirmation',
        f'Certain you want to proceed with resizing photos in: \n {folder_dialog}?',
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No
        )
        print(deleteBoxChecked)
        print(copyBoxChecked)
        # If confirmed, proceed with main resize execution
        if reply == QMessageBox.StandardButton.Yes:
            main_execute_resize(folder_dialog)
        else:
            print("returning to main program")
        self.txtPicPath.hide()
        self.pbResize.hide()


    def leave_program(self):
        self.close()

app = QtWidgets.QApplication([sys.argv])
app.setStyle('Fusion')
win = MainWindow()
win.show()

app.exec_()