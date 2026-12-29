#!/usr/bin/python3
#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: test_itemToInstall.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#
#-------------------------------------------------------------------------------------------------------------------------------
import os
import sys
import yaml

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from itemToInstall import itemToInstall
from errorCodes    import *

TESTFOLDER = "test_itemToInstall_folder"
YAMLFILE   = "winstall_appFolder.yaml"
TEMPFOLDER = "/tmp/FooApp"
DLFILE     = "/tmp/FooApp.log"

def getFreename(filename):
	name = filename
	cnt  = 0
	while (os.path.exists(name)):
		name = f"{filename}-{cnt}"
		cnt = cnt + 1
	return(name)

#-------------------------------------------------------------------------------------------------------------------------------
#                                                      M A I N
#-------------------------------------------------------------------------------------------------------------------------------
dlFile    = getFreename(DLFILE)
tmpFolder = getFreename(TEMPFOLDER)
print("The test is starting...")
print(f"Installation log file: {dlFile}")
print(f"Installation folder:   {tmpFolder}")


#
# Directory changing
#
try:
	os.chdir(TESTFOLDER)
except:
	print(f"ERROR! I cannot enter in the {TESTFOLDER}")
	exit(129)


#
# Configuration file loading
#
try:
	fh = open(YAMLFILE, 'r')
		
except PermissionError:
	print(f"ERROR! I am not allowed to read the {YAMLFILE} file")
	exit(131)

except OSError as e:
	print(f"I cannot open the {YAMLFILE} file (errno={e.errno}): {e.strerror}")
	exit(133)


#
# YAML data loading
#
try:
	yamlDoc = yaml.safe_load(fh)
		
except yaml.YAMLError as e:
	print(f"ERROR! Wrong or unsupported YAML syntax in the \"{YAMLFILE,}\" file: {e}")
	exit(133)
			
except UnicodeDecodeError:
	print(f"ERROR! Character decoding failed in the \"{YAMLFILE,}\" file")
	exit(135)
			
except OSError as e:
	print(f"ERROR! Text to YAML interpretation failed (errno={e.errno}): {e.strerror}")
	exit(137)


#
# Report file opening
#
try:
	fh = open(getFreename(dlFile), 'w')
		
except PermissionError:
	print(f"ERROR! I am not allowed to write in the {YAMLFILE} file")
	exit(131)

except OSError as e:
	print(f"I cannot open the {YAMLFILE} file (errno={e.errno}): {e.strerror}")
	exit(133)


#
# itemToInstall class settings
#
itemToInstall.prefix_c      = tmpFolder
itemToInstall.verboseFlag_c = True
itemToInstall.repoFileH_c   = fh
itemToInstall.set_envVars_c({"CC1":"gcc", "VERBOSE":1})


# Object creation
obj = itemToInstall(yamlDoc)


#
# Build action
#
try:
	print("\nBinary files building step ==================")
	obj.build()
	input("Press RETURN to continue")

except ConfigError as ec:
	if (is_anError(ec.code)):
		print(f"ERROR({ec.code}): {ec.message}")
		exit(ec.code)


#
# Install action
#
try:
	print("\nBinary files installing step  ==================")
	obj.install()
	fh.close()
	input("Press RETURN to continue")

except ConfigError as ec:
	if (is_anError(ec.code)):
		print(f"ERROR({ec.code}): {ec.message}")
		exit(ec.code)


#
# clean action
#
try:
	print("\nProduced files removing step  ==================")
	obj.clean()
	input("Press RETURN to continue")
	
except ConfigError as ec:
	if (is_anError(ec.code)):
		print(f"ERROR({ec.code}): {ec.message}")
		exit(ec.code)


