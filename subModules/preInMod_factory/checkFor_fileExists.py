#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: checkFor_fileExists.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#	
#	
#-------------------------------------------------------------------------------------------------------------------------------
import os
import sys

from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from errorCodes import *
from utilities  import getRightValue

class checkFor_fileExists:
	def __init__ (self, dictValue):
		ec = ConfigError(WIN_SUCCESS)
		if (isinstance(dictValue, list)):
			self.filename = getRightValue(dictValue)
		else:
			ec.message = "Illegal argument for \"checkFor_fileExists\" object creation"
			ec.code    = WIN_ERROR_ILLEGALDATA
			raise ec

	def run (self):
		out = False
		if (Path(self.filename).exists()):
			out = True
		
		return(out)
