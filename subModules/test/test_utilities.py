#!/usr/bin/python3
#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: test_utilities.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#	Tests for utilities.py library
#	
#-------------------------------------------------------------------------------------------------------------------------------

import sys
import yaml

sys.path.insert(0, "../")

from utilities import *

# A correct value
ydata1 = """
message: Installing application
source: ./myApp
target:
  - value: /usr/local/bin
    os-id: posix
  - value: C:\\Program File
    os-id: nt
"""

# Missing "value" field error
ydata2 = """
message: Installing application
source: ./myApp
target:
  - path: /usr/local/bin
    os-id: posix
"""

# Syntax error: value is a dict
ydata3 = """
message: Installing application
source: ./myApp
target:
  path: /usr/local/bin
  os-id: posix
"""

#-------------------------------------------------------------------------------------------------------------------------------
#                                                F U N C T I O N S
#-------------------------------------------------------------------------------------------------------------------------------
def checkForOS_test():
	osid = input("Type your OS-ID: ")
	osid = osid.rstrip("\n")

	if (checkForOS (osid)):
		print(f"The \"{osid}\" OS has been detected")
	else:
		print(f"The current OS does not match with \"{osid}\" ID")

def getRigthValue_test():
	ec = ConfigError(WIN_SUCCESS)
	dictData = yaml.safe_load(ydata1)
	try:
		value = getRigthValue(dictData["target"])

	except ConfigError as ec:
		if (is_anError(ec.code)):
			print(f"ERROR! {ec.message}")
			return
		else:
			print(f"WARNING! {ec.message}")
			return
	
	print(f"Value: {value}")

	dictData = yaml.safe_load(ydata2)
	print("This test MUST fail!!!")
	try:
		value = getRigthValue(dictData["target"])

	except ConfigError as ec:
		if (is_anError(ec.code)):
			print(f"ERROR! {ec.message}")
		else:
			print(f"WARNING! {ec.message}")
	
	dictData = yaml.safe_load(ydata3)
	print("This test MUST fail!!!")
	try:
		value = getRigthValue(dictData["target"])

	except ConfigError as ec:
		if (is_anError(ec.code)):
			print(f"ERROR! {ec.message}")
		else:
			print(f"WARNING! {ec.message}")
#-------------------------------------------------------------------------------------------------------------------------------
#                                                    M A I N
#-------------------------------------------------------------------------------------------------------------------------------
checkForOS_test()
getRigthValue_test()
