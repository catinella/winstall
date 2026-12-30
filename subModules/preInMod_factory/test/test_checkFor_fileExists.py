#!/usr/bin/perl
#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: test_checkFor_fileExists.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#	
#	
#-------------------------------------------------------------------------------------------------------------------------------
import os

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)

from checkFor_fileExists import checkFor_fileExists

fileExists = {
	"nt":    r"C:\ProgramData\xxxx",
	"posix": r"/etc/passwd"
}
	
fileNotFound = {
	"nt":    r"C:\ProgramData_______xxxx",
	"posix": r"/etc___________"
}
	
try:
	obj1 = checkFor_fileExists(fileExists)
	obj2 = checkFor_fileExists(fileNotFound)

	if (obj1.run()):
		print("Positive test: OK!")
	else:
		print("Positive test: FAILED!")

	if (obj2.run()):
		print("Positive test: FAILED!")
	else:
		print("Positive test: OK!")

	os.exit(0)

except:
	os.exit(129)
