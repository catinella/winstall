#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: itemToInstall.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#	In this major-version (2) of winstall project, the target is to provide a multi-platform tool to install a software on
#	a system that can use vary different operating systems. For this reason, respecting the BASH version (major=1), all
#	the installation management process complexity has grown. Then, to make the winwstall's code more readable and manageble,
#	I have splitted the procedure management logic, to the action performer actors.
#
#	itemToInstall class provide objects that allow the manager to execute the features defined in the sessions in the YAML
#	files that the manager finds inside the software to be installed.
#
#	The main features are:
#		- clean
#		- build
#		- install
#
#-------------------------------------------------------------------------------------------------------------------------------
import os
import re
import shutil
import subprocess

from pathlib    import Path
from errorCodes import *
from utilities  import getRightValue, checkAndCreateDir


def _doit (envVarsDB, cmdDef, debug=False):
	#
	# Description:
	#	This function sets the argument defined environment-variables, then calls the defined command
	#	
	# Arguments:
	#	envVarsDB=<dictionary>
	#	cmdDef=<string>|<dictionary>
	#
	# Exceptions:
	#	WIN_ERROR_SYSTEMRESFULL
	#	WIN_ERROR_FILENOTFOUND
	#	WIN_ERROR_PERMDENIED
	#	WIN_ERROR_IOOPERFAILED
	#
	ec   = ConfigError(WIN_SUCCESS)
	
	#
	# Getting the right value
	#
	try:
		cmd = getRightValue(cmdDef)

	except ConfigError as ec:
		raise(ec)
		

	#
	# External command execution
	#
	try:
		subprocess.run(cmd.split(), env=envVarsDB, check=True)
	
	except subprocess.CalledProcessError as e:
		ec.message = f"Command failed (exit status={e.returncode})"
		ec.code    = WIN_ERROR_SYSTEMRESFULL
		raise(ec) from e
		
	except FileNotFoundError:
		ec.message = f"\"{cmd.split()[0]}\" command not found"
		ec.code    = WIN_ERROR_FILENOTFOUND
		raise(ec)

	except PermissionError:
		ec.message = "Permission denied"
		ec.code    = WIN_ERROR_PERMDENIED
		raise(ec)

	except OSError as e:
		ec.message = f"Execution failed (errno={e.errno}): {e.strerror}"
		ec.code    = WIN_ERROR_IOOPERFAILED
		raise(ec)
	
	return ec
	

#-------------------------------------------------------------------------------------------------------------------------------
#                                       C L A S S   D E F I N I T I O N
#-------------------------------------------------------------------------------------------------------------------------------
class itemToInstall:
	#
	# Description:
	#	The objects belong to this class perform the main winstall features on one or a group of files.
	#	The constructor accepts the YAML session data about the files
	#
	debugFlag_c   = False
	verboseFlag_c = False
	envVars_c     = {}
	prefix_c      = ""
	repoFileH_c   = ""
	
	def __init__(self, yamlSession):
		self._mydef = yamlSession


	@classmethod
	def set_envVars_c (_class, envVarsDB):
		#
		# Description:
		#	Environment variables adjusting and loading into the class' DB
		#
		# Returned value:
		#	The number of acknoledged environment variables
		#
		# Exceptions:
		#	WIN_ERROR_ILLEGALSYNTAX
		#
		akn = 0
		ec  = ConfigError(WIN_SUCCESS)
		
		if (isinstance(envVarsDB, dict) == False):
			# ERROR!
			ec.code    = WIN_ERROR_ILLEGALSYNTAX
			ec.message = "BUG! environment variables definition MUST be a dictionary"
			raise ec
			
		else:
			_class.envVars_c = os.environ.copy()
			
			if (_class.debugFlag_c):
				print("\nEnvironment variables:")
	
			for key in envVarsDB:
				if (isinstance(envVarsDB[key], bool)):
					if (envVarsDB[key]):
						_class.envVars_c[key.upper()] = "1"
					else:
						_class.envVars_c[key.upper()] = "0"
				else:
					_class.envVars_c[key.upper()] = str(envVarsDB[key])
	
				if (_class.debugFlag_c):
					print(f"+ {key.upper()} = {_class.envVars_c[key.upper()]}")
	
				akn = akn + 1
				
			if (_class.debugFlag_c):
				print("")
			
		return(akn)

		
	def build(self):
		#
		# Description:
		#	This method is used to compile and build the code, usually
		#
		ec = ConfigError(WIN_SUCCESS)
		myClass = type(self)
		
		if ("build" in self._mydef):
			try:
				_doit(myClass.envVars_c, self._mydef["build"], myClass.debugFlag_c)
			except ConfigError as ec:
				raise(ec)
		else:
			# WARNING!
			ec.message = "Nothing to do"
			ec.code    = WIN_WARNING_NOTHINGTODO
			raise(ec)
			
			
	def clean(self):
		#
		# Description:
		#	This method is used to compile and build the code, usually
		#
		ec      = ConfigError(WIN_SUCCESS)
		myClass = type(self)
			
		if ("clean" in self._mydef):
			try:
				_doit(myClass.envVars_c, self._mydef["clean"], myClass.debugFlag_c)
			except ConfigError as ec:
				raise(ec)
		else:
			# WARNING!
			ec.message = "Nothing to do"
			ec.code    = WIN_WARNING_NOTHINGTODO
			raise(ec)
			
			

	def install(self):
		#
		# Description:
		#	This method copy the files in the target system
		#	Before to use this method the following class' variables must be set properly
		#		prefix_c      # Target folder's prefix
		#		repoFileH_c   # File-handle of the package log file
		#
		# Returned value:
		#	The number of the installed files
		#
		# Exceptions:
		#	WIN_ERROR_MISSINGDATA
		#	WIN_ERROR_ILLEGALREQUEST
		#	WIN_ERROR_PERMDENIED
		#	WIN_ERROR_ILLEGALDATA
		#	WIN_ERROR_INTERNAL
		#	WIN_ERROR_IOOPERFAILED
		#
		ec      = ConfigError(WIN_SUCCESS)
		myClass = type(self)
		counter = 0
		
		if (not "install" in self._mydef):
			# ERROR!
			ec.message = "Undefined \"install\" keyword"
			ec.code    = WIN_ERROR_MISSINGDATA
			raise(ec)
			
		elif (not "source" in self._mydef["install"] or not "target" in self._mydef["install"]):
			# ERROR!
			ec.message = "Undefined \"source\" or \"target\" keyword"
			ec.code    = WIN_ERROR_MISSINGDATA
			raise(ec)
			
		else:
			source  = getRightValue(self._mydef["install"]["source"])
			target  = Path(getRightValue(self._mydef["install"]["target"]))
			srcList = ""
			
			# Checking for wild chars
			if (re.search(r"\*|\[.+\]|\?", source)):
				srcList = Path(".").glob(source)

			# Checking for list of files
			elif (re.search(r"[^,]+,[^,]", source)):
				srcList = source.split(",");

			# Check for empy field
			elif (source == "" or target == ""):
				# ERROR!
				ec.message = "No available definitions for the current OS"
				ec.code    = WIN_ERROR_MISSINGDATA
				raise(ec)
				
			# Just one file has been defined
			else:
				srcList = {source}

			# Checking for the retrived list of sorce files
			if (srcList == ""):
				# ERROR!
				ec.message = "I cannot find the source files"
				ec.code    = WIN_ERROR_ILLEGALDATA
				raise(ec)

			# target = <prefix>/<folder>
			pTarget = Path(myClass.prefix_c, target.relative_to(target.anchor))
			
			# Checking for the target folder		
			try:
				checkAndCreateDir({pTarget}, myClass.verboseFlag_c)

			except ConfigError as ec:
				raise(ec)
				
			for file in srcList:
				fTarget = Path(pTarget, file)
				if (myClass.verboseFlag_c):
					print(f"\t+ {file} ---> {fTarget}")
			
				try:
					fTarget = shutil.copy2(file, fTarget)
							
					# Installed files DB updating...
					myClass.repoFileH_c.write(f"{fTarget}\n")
					myClass.repoFileH_c.flush()
					
					counter = counter + 1

				except FileNotFoundError:
					# ERROR!
					ec.message = f"The \"{file}\" The target folder is not a valid one"
					ec.code    = WIN_ERROR_ILLEGALREQUEST
					raise(ec)

				except PermissionError:
					# ERROR!
					ec.message = f"Operation not permitted"
					ec.code    = WIN_ERROR_PERMDENIED
					raise(ec)

				except IsADirectoryError:
					# ERROR!
					ec.message = f"The \"{file}\" is not a valid file"
					ec.code    = WIN_ERROR_ILLEGALREQUEST
					raise(ec)

				except NotADirectoryError:
					# ERROR!
					ec.message = f"The \"{pTarget}\" is not a valid folfer"
					ec.code    = WIN_ERROR_ILLEGALDATA
					raise(ec)

				except shutil.SameFileError:
					# ERROR!
					ec.message = "BUG!! You should never see this message"
					ec.code    = WIN_ERROR_INTERNAL
					raise(ec)

				except shutil.SpecialFileError:
					# ERROR!
					ec.message = f"The \"{file}\" is not a valid file"
					ec.code    = WIN_ERROR_ILLEGALREQUEST
					raise(ec)
				
				except FileExistsError:
					# ERROR!
					ec.message = f"The \"{file}\" already exist"
					ec.code    = WIN_ERROR_ILLEGALREQUEST
					raise(ec)

				except OSError:
					# ERROR!
					ec.message = f"I/O failed"
					ec.code    = WIN_ERROR_IOOPERFAILED
					raise(ec)
		return(counter)
