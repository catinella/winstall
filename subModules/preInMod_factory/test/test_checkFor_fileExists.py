#!/usr/bin/python3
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
import sys
import os

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from checkFor_fileExists import checkFor_fileExists

fileExists = [
	{
		"value": r"C:\ProgramData\xxxx",
		"os-id": r"nt"
	}, {
		"value": r"/etc/passwd",
		"os-id": r"posix"
	}
]
	
fileNotFound = [
	{
		"value": r"C:\ProgramData_______xxxx",
		"os-id": "nt"
	}, {
		"value": r"/etc___________",
		"os-id": "posix",
	}
]

out = 0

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

except:
	print("ERROR! I cannot create the objects to be tested");
	out = 129

sys.exit(out)
