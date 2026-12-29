#!/usr/bin/python3
#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: errorCodes.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#	All the error-codes, used by all other modules, are defined in this module
#	
#	
#-------------------------------------------------------------------------------------------------------------------------------

WIN_LAST_SUCCESS = 31
WIN_LAST_WARNING = 127
WIN_LAST_ERROR   = 255

#
# ERROR CODES
#

WIN_SUCCESS              = 1

WIN_WARNING_GENERIC      = 32
WIN_WARNING_MISSINGDATA  = 34
WIN_WARNING_FILENOTFOUND = 36
WIN_WARNING_NOTHINGTODO  = 38

WIN_ERROR_GENERIC        = 0
WIN_ERROR_MISSINGDATA    = 129
WIN_ERROR_FILENOTFOUND   = 131
WIN_ERROR_FORBIDDENDATA  = 133
WIN_ERROR_MISMATCHDATA   = 135
WIN_ERROR_ILLEGALSYNTAX  = 137
WIN_ERROR_ILLEGALDATA    = 139
WIN_ERROR_ILLEGALREQUEST = 141
WIN_ERROR_IOOPERFAILED   = 143
WIN_ERROR_SYSTEMRESFULL  = 145
WIN_ERROR_PERMDENIED     = 147
WIN_ERROR_INTERNAL       = 149
WIN_ERROR_EXTTOOLFAILED  = 151


#-------------------------------------------------------------------------------------------------------------------------------
#                                                  F U N C T I O N S
#-------------------------------------------------------------------------------------------------------------------------------
def is_anError (errcode):
	out = False
	if ((errcode > WIN_LAST_WARNING and errcode <= WIN_LAST_ERROR) or errcode == 0):
		out = True
	return(out)
	
def is_aWarning (errcode):
	out = False
	if (errcode <= WIN_LAST_WARNING and errcode > WIN_LAST_SUCCESS):
		out = True
	return(out)
		
def is_aSuccess (errcode):
	out = False
	if (errcode > 0 and errcode <= WIN_LAST_SUCCESS):
		out = True
	return(out)

#-------------------------------------------------------------------------------------------------------------------------------
#                                                   C L A S S E S
#-------------------------------------------------------------------------------------------------------------------------------

class ConfigError(Exception):
	def __init__(self, code, message="!!"):
		super().__init__(message)
		self.code = code
		self.message = message
	def __str__(self):
		return(self.message)
        
