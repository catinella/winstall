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
#	This module provides all functions used to manage the configuration data
#	
#	
#-------------------------------------------------------------------------------------------------------------------------------

import yaml
import argparse

from utilities  import checkForOS
from errorCodes import *

def _loadFromFile (yamlfile, allowedKeys):
	#
	# Description:
	#
	# Exceptions:
	#	WIN_ERROR_FILENOTFOUND
	#	WIN_ERROR_MISSINGDATA
	#
	ec = ConfigError(WIN_SUCCESS)
	out = {}

	try:
		fh = open(yamlfile, 'r')
		config = yaml.safe_load(fh)
		fh.close()

	except FileNotFoundError:
		# ERROR!
		ec.message = f"{yamlfile} configuration file not found"
		ec.code    = WIN_ERROR_FILENOTFOUND
		raise ec

	if (is_anError(ec.code) == False and config != None):
		for item in config:
			if (item in allowedKeys):
				if (isinstance(config[item], list)):
					flag = False
					for osDepVal in config[item]:
						if ("os-id" in osDepVal):
							if (not "value" in osDepVal):
								# ERROR!
								ec.code = WIN_ERROR_MISSINGDATA
								ec.message = "\"value\" keyword missing"
								raise ec
							else:
								if (checkForOS(osDepVal["os-id"])):
									out[item] = osDepVal["value"]
									flag = True
									break
					if (flag == False):
						# ERROR!
						ec.code = WIN_ERROR_MISMATCHDATA
						ec.message = "There is not a valid value for the current OS"
						raise ec
				else:			
					out[item] = config[item]
			else:
				ec.code = WIN_ERROR_FORBIDDENDATA
				ec.message = f"You cannot define \"{item}\" keyword in the configuration file"
				raise ec
	
	return(out)


def parseConfig(confile, allowedCF):
	#
	# Description:
	#
	#
	ec = ConfigError(WIN_SUCCESS)
	
	allowedKeys = ("prefix", "prjName", "preInstScript", "postInstScript", "depsList", "version")

	parser = argparse.ArgumentParser()

	parser.add_argument(
		"--cmd", 
		required           = True, 
		choices            = ["install", "uninstall", "build", "clean", "pkg"]
	)
	parser.add_argument(
		"--verbose", 
		action             = "store_true",
		default            = False,
		help               = "Enable verbose output"
	)
	parser.add_argument(
		"--prefix",
		default            = "/usr/local",
		help               = "Installation prefix"
	)
	parser.add_argument(
		"--tmpFolder",
		default            = "/tmp/winstall",
		help               = "Temporary folder"
	)
	parser.add_argument(
		"--dataLogFolder",
		default            = "/var/local/winstall",
		help               = "System folder for installed logs"
	)
	parser.add_argument(
		"--prjName",
		default            = "",
		help               = "Project name"
	)
	parser.add_argument(
		"--version",
		default            = "unknown",
		help               = 'Project version (n.n.n) or "auto"'
	)
	parser.add_argument(
		"--preInstScript",
		default            = "",
		help               = 'Pre files installation script'
	)
	parser.add_argument(
		"--postInstScript",
		default            = "",
		help               = 'Post files installation script'
	)

	parser.add_argument(
		"--depsList",
		default            = "",
		help               = "List of dependences"
	)

	# YAML configuration file loading...
	fileConfig = _loadFromFile(confile, allowedKeys)

	# Default values overwritting...
	parser.set_defaults(**fileConfig)

	confDB = parser.parse_args()

	if (is_aSuccess(ec.code) == False):
		ec.code = WIN_ERROR_ILLEGALSYNTAX
		ec.message = "Illegal argument"
		raise(ec)
	else:	
		return(confDB)
