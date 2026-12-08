#!/usr/bin/python3

import sys

sys.path.insert(0, "../")

from utilities import *


def checkForOS_test():
	sys.stdout.write("Type your OS-ID: ")
	sys.stdout.flush()
	for osid in sys.stdin:
		osid = osid.rstrip("\n")
		if (checkForOS (osid)):
			print(f"The {osid} OS has been detected")
		else:
			print(f"The current OS does not match with {osid} ID")
		sys.stdout.write("Type your OS-ID: ")
		sys.stdout.flush()


#-------------------------------------------------------------------------------------------------------------------------------
#                                                    M A I N
#-------------------------------------------------------------------------------------------------------------------------------
checkForOS_test()
