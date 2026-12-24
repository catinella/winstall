#!/usr/bin/python3
#-------------------------------------------------------------------------------------------------------------------------------
#                                             __        __   ___           _        _ _ 
#                                             \ \      / /  |_ _|_ __  ___| |_ __ _| | |
#                                              \ \ /\ / /____| || '_ \/ __| __/ _` | | |
#                                               \ V  V /_____| || | | \__ \ || (_| | | |
#                                                \_/\_/     |___|_| |_|___/\__\__,_|_|_|
#                                                                                       
#	
# Filename: winstall.py
#
# Author: Silvano Catinella <catinella@yahoo.com>
#	
# Description:
#	It is a generic installer developed in Python and it has been written to replace the typical INSTALL.sh script.
#	winstall's features:
#		- Software installation
#		- Software removing
#		- Self-installing package creation (NOT YET IMPLEMENTED)
#
#	To use the winstall.py software, you must run it inside the root folder of your project, and respect the following syntax:
#
#		<path>/winstall.py --cmd={install|uninstall|build|clean|pkg} \
#			[--verbose]                   \
#			[--tmpFolder=<dir>]           \
#			[--dataLogFolder=<dir>]       \
#			[--prefix=<dir>]              \
#			[--prjName=<string>]          \
#			[--version={auto|<n.n.n>}]    \
#			[--preInstScript=<exec-file>  \
#			[--postInstScript=<exec-file> 
#
#	
#-------------------------------------------------------------------------------------------------------------------------------
import os
import sys
import yaml
import re
import subprocess

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "subModules"))

from subModules.messages      import *
from subModules.utilities     import checkForOS, getRightValue
from subModules.config        import parseConfig, getDefConfValue

FOLDER_CONF_YAML = "winstall_appFolder.yaml"
MAIN_CONF_YAML   = "winstall_conf.yaml"
DEPS_LIST_FILE   = "depsListFile"
_DEBUG           = False
DEF_TMPFOLDER = {
	"nt":    r"C:\Temp\winstall_tmp",
	"posix": r"/tmp/winstall_tmp"
}
DEF_DATALOGFOLDER = {
	"nt":    r"C:\ProgramData\winstall",
	"posix": r"/var/local/winstall"
}
DEF_PREFIX = {
	"nt":    r"C:\Program Files",
	"posix": r"/usr/local"
}

#-------------------------------------------------------------------------------------------------------------------------------
#                                                       F U N C T I O N S
#-------------------------------------------------------------------------------------------------------------------------------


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


def doit (envVarsDB, makeRule):
	#
	# Description:
	#	This function sets the argument defined environment-variables, then calls make tool with the defined rule
	#	
	# Arguments:
	#	envVarsDB=<dictionary>
	#	makeRule=<string>
	#
	# Exceptions:
	#	WIN_ERROR_SYSTEMRESFULL
	#	WIN_ERROR_FILENOTFOUND
	#	WIN_ERROR_PERMDENIED
	#	WIN_ERROR_IOOPERFAILED
	#
	myEV = os.environ.copy()
	ec   = ConfigError(WIN_SUCCESS)
	
	if (_DEBUG):
		print("\nEnvironment variables:")
	for key in envVarsDB:
		if (isinstance(envVarsDB[key], bool)):
			if (envVarsDB[key]):
				myEV[key.upper()] = "1"
			else:
				myEV[key.upper()] = "0"
		else:
			myEV[key.upper()] = envVarsDB[key]

		if (_DEBUG):
			print(f"+ {key.upper()} = {myEV[key.upper()]}")

	if (_DEBUG):
		print("")

	try:
		subprocess.run(makeRule.split(), env=myEV, check=True)
	
	except subprocess.CalledProcessError as e:
		ec.message = f"Command failed (exit status={e.returncode})"
		ec.code    = WIN_ERROR_SYSTEMRESFULL
		raise(ec) from e
		
	except FileNotFoundError:
		ec.message = f"\"{makeRule.split()[0]}\" command not found"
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
#                                                      M A I N 
#-------------------------------------------------------------------------------------------------------------------------------
myPwd          = os.path.dirname(os.path.abspath(sys.argv[0]))
callerPWD      = os.getcwd()
CONFFILE       = callerPWD + "/" + MAIN_CONF_YAML
err            = 0
keysInFile     = ("prefix", "prjName", "preInstScript", "postInstScript", "depsList", "version")


#
# Configuration data loading
#
try:
	confDB = parseConfig(CONFFILE, keysInFile)

except ConfigError as ec:
	raise

	
# Main title
printTitle("WINSTALL", 0)


#
# Checking for empty config data
#
if (not "prjName" in confDB or confDB["prjName"] == ""):
	sysMessage("Undefined \"prjName\" keyword", WIN_ERROR_MISSINGDATA, True)
	
if (not "prefix" in confDB or confDB["prefix"] == ""):
	try:
		confDB["prefix"] = getDefConfValue(DEF_PREFIX)
	
	except ConfigError as ec:
		sysMessage(ec.message, ec.code, True)
	
if (not "tmpFolder" in confDB or confDB["tmpFolder"] == ""):
	try:
		confDB["tmpFolder"] = getDefConfValue(DEF_TMPFOLDER)
	
	except ConfigError as ec:
		sysMessage(ec.message, ec.code, True)
		
if (not "dataLogFolder" in confDB or confDB["dataLogFolder"] == ""):
	try:
		confDB["dataLogFolder"] = getDefConfValue(DEF_DATALOGFOLDER)
	
	except ConfigError as ec:
		sysMessage(ec.message, ec.code, True)

if (_DEBUG == True):
	if (confDB["verbose"]):
		print("VERBOSE: yes");
	else:
		print("VERBOSE: no");
	print("CMD:            " + confDB["cmd"])
	print("PRJNAME:        " + confDB["prjName"])
	print("PREFIX:         " + confDB["prefix"])
	print("TMPFOLDER:      " + confDB["tmpFolder"])
	print("DATALOGFOLDER:  " + confDB["dataLogFolder"])
	print("VERSION:        " + confDB["version"])
	print("PREINSTSCRIPT:  " + confDB["preInstScript"])
	print("POSTINSTSCRIPT: " + confDB["postInstScript"])

PREFIX = confDB["prefix"]

	
#
# Initialization
#
if (confDB["verbose"] == True):
	printTitle("Checking for the required directories", 2)
	
if (confDB["cmd"] == "install"):
	ec = ConfigError(WIN_SUCCESS)
	
	try:	
		checkAndCreateDir({confDB["prefix"], confDB["tmpFolder"], confDB["dataLogFolder"]}, confDB["verbose"]) 
		
	except ConfigError as ec:
		sysMessage(ec.message, ec.code, True)

elif (confDB["cmd"] == "pkg"):
	ec = ConfigError(WIN_SUCCESS)
	tprefix = Path(confDB["prefix"])
	PREFIX = Path(confDB["tmpFolder"], tprefix.relative_to(tprefix.anchor))

	try:
		checkAndCreateDir({confDB["tmpFolder"], PREFIX}, confDB["verbose"])
	
	except ConfigError as ec:
		sysMessage(ec.message, ec.code, True)
	
elif (confDB["cmd"] == "uninstall"):
	ec = ConfigError(WIN_SUCCESS)
	try:
		checkAndCreateDir({confDB["dataLogFolder"]}, confDB["verbose"], False)
		
	except ConfigError as ec:
		sysMessage(ec.message, ec.code, True)

if (confDB["verbose"] == True):
	print("")


#
# Action: uninstall
#		
if (confDB["cmd"] == "uninstall"):
	logFile = Path(confDB["dataLogFolder"], confDB["prjName"])
	if (not logFile.is_file()):	
		print("WARNING! the \"" + confDB["prjName"] + "\" software looks like a not installed one")
		
	else:
		try:
			fh = open(logFile , 'r')
		
		except PermissionError:
			sysMessage(f"I am not allowed to read the {logFile} file", WIN_ERROR_FORBIDDENDATA, True)

		except OSError as e:
			sysMessage(f"I cannot open the {logFile} file (errno={e.errno}): {e.strerror}", WIN_ERROR_IOOPERFAILED, True)
			
		filesList = fh.readlines();
		error = False
			
		for item in filesList:
			file = Path(item.strip())
			
			if (not file.is_dir()):
				try:
					os.remove(file)
					if (confDB["verbose"]):
						print(f"\"{file}\" removed")
					
				except PermissionError:
					sysMessage(f"I am not allowed to remove the {file} file", WIN_ERROR_FORBIDDENDATA, False)
					error = True
					
				except FileNotFoundError:
					sysMessage(f"The \"{file}\" file does not exist", WIN_WARNING_FILENOTFOUND)
					
				except OSError as e:
					error = True
					sysMessage(
						f"I cannot remove the {file} (errno={e.errno}): {e.strerror}", 
						WIN_ERROR_IOOPERFAILED,
						 False
					)
		fh.close()
					
		if (not error):		
			try:
				os.remove(logFile)
				if (confDB["verbose"]):
					print("The \"" + confDB["prjName"] + "\" software has been removed")
					
			except PermissionError:
				sysMessage(f"I am not allowed to remove the {logFile} file", WIN_ERROR_FORBIDDENDATA, True)

			except OSError as e:
				sysMessage(
					f"I cannot remove the {logFile} (errno={e.errno}): {e.strerror}", WIN_ERROR_IOOPERFAILED, True
				)
			
			#---
		#---
		
#
# Action: install, pkg, build, clean
#		
else:
	IF_RepoFile = ""
		
	# TODO: Self calculated version number

	if (confDB["cmd"] == "install"):
		# TODO: check for already installed package
	
		# TODO: pre-installation script execution
	
		myFile = Path(confDB["dataLogFolder"], confDB["prjName"])
		if (_DEBUG):
			db = confDB["dataLogFolder"]
			print(f"Packages-DB \"{db}\" is open")
			
		try:
			IF_RepoFile = open(myFile, 'w')

		except PermissionError:
			sysMessage(f"I am not allowed to write the {myFile} file", WIN_ERROR_FORBIDDENDATA)
	
		except OSError as e:
			sysMessage(f"I cannot open the {myFile} file (errno={e.errno}): {e.strerror}", WIN_ERROR_IOOPERFAILED)
				
	if (confDB["verbose"]):
		printTitle("Collecting data step...", 2)

	for file in Path(callerPWD).rglob(FOLDER_CONF_YAML):
		#
		# Sub-folder entering
		#
		try:
			os.chdir(file.parent)
			if (confDB["verbose"]):
				sysMessage(f"Entering in the \"{file.parent}\" folder", WIN_SUCCESS)

		except OSError as e:
			sysMessage(f"I cannot change directory (errno={e.errno}): {e.strerror}", WIN_ERROR_IOOPERFAILED)

		#
		# Data file loading
		#
		try:
			fh = open(FOLDER_CONF_YAML, 'r')
			
		except PermissionError:
			sysMessage(f"I am nor allowed to read the {FOLDER_CONF_YAML} file", WIN_ERROR_FORBIDDENDATA)

		except OSError as e:
			sysMessage(
				f"I cannot open the {FOLDER_CONF_YAML} file (errno={e.errno}): {e.strerror}", WIN_ERROR_FORBIDDENDATA
			)

				
		#
		# YAML data retriving
		#
		#	[!] This YAML section can contains many sub-sections. Every one of them is responible for a
		#	    single file or a files-group installation
		#
		try:
			appConf = yaml.safe_load(fh)
		
		except yaml.YAMLError as e:
			sysMessage(f"Wrong or unsupported YAML syntax in the \"{file}\" file: {e}", WIN_ERROR_ILLEGALSYNTAX)
			
		except UnicodeDecodeError:
			sysMessage(f"Character decoding failed in the \"{file}\" file", WIN_ERROR_ILLEGALDATA) 
			
		except OSError as e:
			sysMessage(f"Text to YAML interpretation failed (errno={e.errno}): {e.strerror}", WIN_ERROR_IOOPERFAILED)
				
		for fileSection in appConf:
			# Message is an otional field
			if ("message" in fileSection):
				printTitle(fileSection["message"], 2)
			
			#
			# Application's source code building/cleaning
			#		
			if (confDB["cmd"] == "build" or confDB["cmd"] == "clean" or confDB["cmd"] == "install" or confDB["cmd"] == "pkg"):
				if (confDB["cmd"] == "clean"):
					cmd = "clean"
				else:
					cmd = "build"

				if (cmd in fileSection):
					try:
						doit(confDB, fileSection[cmd])
					except ConfigError as ec:
						if (is_anError(ec.code)):
							sysMessage(ec.message, ec.code)

				elif (confDB["verbose"]):
					sysMessage("Nothing to do", WIN_WARNING_NOTHINGTODO)
						
			if (confDB["cmd"] == "install" or confDB["cmd"] == "pkg"):
				if (not "install" in fileSection):
					IF_RepoFile.close()
					sysMessage(f"Undefined \"install\" keyword in a YAML-session of the \"{file}\" file", WIN_ERROR_MISSINGDATA)

				elif ("target" in fileSection["install"] and "source" in fileSection["install"]):
					#
					# beforeCopy section
					#
					if ("beforeCopy" in fileSection["install"] and confDB["cmd"] == "install"):
						# TODO: bcpFatory
						pass
						
					#
					# File copying procedure
					#
					source  = getRightValue(fileSection["install"]["source"])
					target  = Path(getRightValue(fileSection["install"]["target"]))

					# Checking for wild chars
					if (re.search(r"\*|\[.+\]|\?", source)):
						tsource = Path(source)
						srcList = tsource.parent.glob(tsource.name)

					elif (re.search(r"[^,]+,[^,]", source)):
						srcList = source.split(",");

					else:
						srcList = {source}

					pTarget = ""
					if (confDB["verbose"]):
						print("\nFiles installing:")
						
					if (target != ""):
						pTarget = Path(PREFIX, target.relative_to(target.anchor))
						try:
							checkAndCreateDir({pTarget}, confDB["verbose"])

						except ConfigError as ec:
							if (is_anError(ec.code)):
								IF_RepoFile.close()
							sysMessage(ec.message, ec.code)
						
						for file in srcList:
							fTarget = Path(pTarget, file)
							if (confDB["verbose"]):
								print(f"\t+ {file} ---> {fTarget}")
							try:
								fTarget = shutil.copy2(file, fTarget)
								
								# Installed files DB updating...
								IF_RepoFile.write(f"{fTarget}\n")
								IF_RepoFile.flush()
	
							except FileNotFoundError:
								IF_RepoFile.close()
								sysMessage(f"The \"{file}\" does not exist or the target folder is not a valid one", WIN_ERROR_FILENOTFOUND)

							except PermissionError:
								IF_RepoFile.close()
								sysMessage(f"Operation not permitted", WIN_ERROR_PERMDENIED)

							except IsADirectoryError:
								IF_RepoFile.close()
								sysMessage(f"The \"{file}\" is not a valid file", WIN_ERROR_ILLEGALREQUEST)

							except NotADirectoryError:
								IF_RepoFile.close()
								sysMessage(f"The \"{pTarget}\" is not a valid folfer", WIN_ERROR_ILLEGALDATA)

							except shutil.SameFileError:
								IF_RepoFile.close()
								sysMessage("BUG!! You should never see this message", WIN_ERROR_INTERNAL)

							except shutil.SpecialFileError:
								IF_RepoFile.close()
								sysMessage(f"The \"{file}\" is not a valid file", WIN_ERROR_ILLEGALREQUEST)
							
							except FileExistsError:
								IF_RepoFile.close()
								sysMessage(f"The \"{file}\" already exist", WIN_ERROR_ILLEGALREQUEST)

							except OSError:
								IF_RepoFile.close()
								sysMessage(f"I/O failed", WIN_ERROR_IOOPERFAILED)

					else:
						sysMessage("Undefined target folder", WIN_ERROR_MISSINGDATA, True)
							
					#
					# Installed files list updating...
					#
					if (confDB["cmd"] == "install"):
						# afterCopy section
						if ("afterCopy" in fileSection):
							# TODO: acpFatory
							pass
						
				else:
					sysMessage(f"Required fields (source, target) missing in {file} YAML file", WIN_ERROR_MISSINGDATA)
					
				# --- files installation is completed ---
			
			# --- YAML sub-section terminated
			
		# --- All sources tree has been analyzed
		
	if (confDB["cmd"] == "pkg"):
		if (confDB["verbose"]):
			printTitle("pkg construction...", 2)
				
	elif (confDB["cmd"] == "install"):
		IF_RepoFile.close()
		if ("postInstScript" in confDB and confDB["postInstScript"]!= ""):
			# TODO: Post-installation script execution
			pass
			
		if (confDB["verbose"]):
			print("The \"" + confDB["prjName"] + "\" software has been correctly installed")
				
	# --- install, pkg, build, and clean options

sys.exit(err)
