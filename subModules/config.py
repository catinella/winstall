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

from utilities  import getRigthValue
from errorCodes import *

def _loadFromFile (yamlfile, allowedKeysInFile):
	#
	# Description:
	#
	# Exceptions:
	#	(look for getRigthValue() exceptions)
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
			if item in allowedKeysInFile:
				try:
					out[item] = getRigthValue(config[item])

				except ConfigError as ec:
					if (is_anError(ec.code)):
						raise 

	return(out)


def parseConfig(confile, allowedKeysInFile):
	#
	# Description:
	#
	# Exceptions:
	#	(look for getRigthValue() exceptions)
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

	return parser.parse_args()

