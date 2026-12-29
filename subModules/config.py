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

from utilities  import getRightValue
from errorCodes import *

def _loadFromFile (yamlfile, allowedKeysInFile):
	#
	# Description:
	#
	# Exceptions:
	#	(look for getRightValue() exceptions)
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

	except yaml.YAMLError as e:
		ec.message = f"Invalid YAML syntax in {yamlfile}: {e}"
		ec.code    = WIN_ERROR_ILLEGALSYNTAX
		raise ec
    
	if (is_anError(ec.code) == False and config != None):
		for item in config:
			if item in allowedKeysInFile:
				try:
					out[item] = getRightValue(config[item])

				except ConfigError as ec:
					if (is_anError(ec.code)):
						raise 

	return(out)

#-------------------------------------------------------------------------------------------------------------------------------
#                                            P U B L I C   F U N C T I O N S
#-------------------------------------------------------------------------------------------------------------------------------

def getDefConfValue (defDiz):
	#
	# Description:
	#	Some default values depend by the current operatin system (or its family). In those cases you can use this function
	#	top retrive the correct value. The default value MUST be a dictionary ans it must respect the following syntax:
	#
	#	DEF_<label> = {
	#		"<os-id-1>":    "<value-1>,
	#		"<os-id-2>":    "<value-2>,
	#		"<os-id-3>":    "<value-3>,
	#		......
	#	}
	# Exceptions:
	#	WIN_ERROR_MISSINGDATA
	#
	found = False
	ec = ConfigError(WIN_SUCCESS)
	confVal = ""
	
	for key in defDiz:
		if (checkForOS(key)):
			confVal = defDiz[key]
			found = True
			break
	
	if (not found):
		ec.message = "I cannot find a valid default value"
		ec.code    = WIN_ERROR_MISSINGDATA
		raise ec
	
	return(confVal)


def parseConfig(confile, allowedKeysInFile):
	#
	# Description:
	#
	# Exceptions:
	#	(look for getRightValue() exceptions)
	#
	ec = ConfigError(WIN_SUCCESS)
	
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

	parser.add_argument(
		"--excludedFolder",
		default            = "winst",
		help               = "Directory to exclude from the process"
	)

	#
	# YAML configuration file loading...
	#
	try:
		fileConfig = _loadFromFile(confile, allowedKeysInFile)
	
	except ConfigError as ec:
		if (is_anError(ec.code)):
			raise 

	#
	# Default values overwritting...
	#
	try:
		parser.set_defaults(**fileConfig)
	
	except TypeError as e:
		raise

	return vars(parser.parse_args()).copy()

