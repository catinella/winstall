#!/usr/bin/python3
#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: messages.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#	This module contains generic useful functions
#	
#	
#	
#-------------------------------------------------------------------------------------------------------------------------------

import os
import platform
import sys
import pygit2
import re

from pathlib    import Path
from errorCodes import *

#
# Module's variables
#
_GITVERSION_DEF = "unknown"

def checkForOS (targetOS):
	#
	# Description:
	#	This function returns true only if the detected OS matches with the argument defined one. The function will consider
	#	the following data sources:
	#		1) platform.system()
	#		2) sys.platform
	#		3) os.name
	#
	#	The following table show you the tipical allowed values:
	#
	#	+-----------+---------+---------------+-------------------+
	#	|    OS     | os.name | sys.platform  | platform.system() |
	#	+-----------+---------+---------------+-------------------+
	#	|   Linux   |  posix  |     linux     | Linux             |
	#	|  Windows  |   nt    |     win32     | Windows           |
	#	|   macOS   |  posix  |    darwin     | Darwin            |
	#	|  FreeBSD  |  posix  | freebsd14(*)  | FreeBSD           |
	#	|  OpenBSD  |  posix  |  openbsd7(*)  | OpenBSD           |
	#	|  NetBSD   |  posix  |  netbsd10(*)  | NetBSD            |
	#	| DragonFly |  posix  | dragonfly6(*) | DragonFly         |
	#	|  Solaris  |  posix  |    sunos5     | SunOS             |
	#	|  illumos  |  posix  |    sunos5     | SunOS             |
	#	|  IBM AIX  |  posix  |      aix      | AIX               |
	#	|   HP-UX   |  posix  |  hp-ux11(*)   | HP-UX             |
	#	|   Cygwin  |  posix  |    cygwin     | CYGWIN_NT-...     |
	#	+-----------+---------+---------------+-------------------+
	#
	out = False
	
	if (
		platform.system() == targetOS or
		sys.platform      == targetOS or
		os.name           == targetOS 
	):
		out = True

	return out


def getRightValue (yData):
	#
	# Description:
	#	This function accepts a OS-ID string and a YAML definition on a OS-dependent value. The definition must respect the following syntax
	#	First case (scalar value):
	#		getRigthValue() --> yData
	#	Second case (list value):
	#		- os-id: <id1>
	#		  value: <value1>
	#		- os-id: <id2>
	#		  value: <value2>
	#		...
	#
	# Exceptions:
	#	WIN_ERROR_MISSINGDATA     One required field has not been defined
	#	WIN_WARNING_MISSINGDATA   No valid value for the argument defined OS
	#	WIN_ERROR_ILLEGALSYNTAX   The value cannot be a dictionary
	#	
	out = ""
	flag = True
	ec = ConfigError(WIN_SUCCESS)
	
	if (isinstance(yData, list)):
		#
		# List
		#
		flag = False
		for osDepVal in yData:
			if (isinstance(osDepVal, dict) and "os-id" in osDepVal):
				if (not "value" in osDepVal):
					# ERROR!
					ec.code = WIN_ERROR_MISSINGDATA
					ec.message = "\"value\" keyword missing"
					raise ec
				else:
					if (checkForOS(osDepVal["os-id"])):
						out = osDepVal["value"]
						flag = True
						break

		if (flag == False):
			# WARNING!
			ec.code = WIN_WARNING_MISSINGDATA
			ec.message = "No valid value for the current OS"
			raise ec
	
	elif (isinstance(yData, dict)):
		#
		# Dictionary
		#
		ec.code = WIN_ERROR_ILLEGALSYNTAX
		ec.message = "Value cannot be a dictionary"
		raise ec

	else:
		#
		# Scalar
		#
		out = yData
	
	return out


def checkAndCreateDir (folders, verbose, createFlag = True):
	#
	# Description:
	#	It accepts a folders list as argument and checks for them: if some folder does not exist then it try to create it
	#	
	# Arguments:
	#	folders=<list>         List of the folders you want to check
	#	verbose={True|False}   Verbose messages enabling
	#	[createFlag= False]    When is true, the function try to create the not found directories
	#	
	# Exceptions:
	#	WIN_ERROR_FORBIDDENDATA
	#	WIN_ERROR_IOOPERFAILED
	#	WIN_ERROR_FILENOTFOUND
	#	
	ec = ConfigError(WIN_SUCCESS)
	
	for item in folders:
		path = Path(item)
		if (not path.is_dir()):
			if (createFlag):
				folder = Path(item)
				try:
					folder.mkdir(parents=True, exist_ok=True)
					if (verbose == True):
						print(f"\t\"{item}\" folder has been created")
	
				except PermissionError:
					ec.message = f"I am nor allowed to create the {item} folder"
					ec.code = WIN_ERROR_FORBIDDENDATA
					raise ec
					
				except OSError as e:
					ec.message = f"{item} folder creation failed (errno={e.errno}): {e.strerror}"
					ec.code = WIN_ERROR_IOOPERFAILED
					raise ec
			else:
				ec.message = f"{item} folder does not exist"
				ec.code = WIN_ERROR_FILENOTFOUND
				raise ec
				
		elif (verbose):
			print(f"\t\"{item}\" folder found")

	return(ec)


def getVersion():
	#
	# Description:
	#	This function calculates the project's source code version considering the current branch's log and tag data.
	#	It the last commit is ahead then the last version tag, then the version will have "dev" suffix with the
	#	number of commits from the tag
	#	
	repo = pygit2.Repository(".")
	decorations = {}
	cnt = 0
	ver = _GITVERSION_DEF
	
	for refName in repo.references:
		ref = repo.references[refName]
		commit = ref.peel(pygit2.Commit)
	
		decorations.setdefault(commit.id, []).append(ref.shorthand)
	
	for commit in repo.walk(repo.head.target):
		for singleStr in decorations.get(commit.id, []):
			dField = re.sub(r"[ \t]", "", singleStr)
			if (re.search(r"^[0-9]+\.[0-9]+\.[0-9]$", dField)):
				if (cnt == 0):
					ver = f"{dField}"
				else:
					ver = f"{dField}.dev{cnt}"
				break

		if (ver != _GITVERSION_DEF):
			break

		cnt = cnt + 1
	
	return(ver)

