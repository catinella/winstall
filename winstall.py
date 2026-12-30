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
from subModules.utilities     import checkForOS, getRightValue, checkAndCreateDir, getVersion
from subModules.config        import parseConfig, getDefConfValue
from subModules.itemToInstall import itemToInstall

FOLDER_CONF_YAML = "winstall_appFolder.yaml"
MAIN_CONF_YAML   = "winstall_conf.yaml"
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
DEF_EXCLUDEDFOLDER = "winstall"

#-------------------------------------------------------------------------------------------------------------------------------
#                                                      M A I N 
#-------------------------------------------------------------------------------------------------------------------------------
myPwd          = os.path.dirname(os.path.abspath(sys.argv[0]))
callerPWD      = os.getcwd()
CONFFILE       = callerPWD + "/" + MAIN_CONF_YAML
err            = 0
keysInFile     = ("prefix", "prjName", "preInstScript", "postInstScript", "version", "excludedFolder")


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

if (not "excludedFolder" in confDB or confDB["excludedFolder"] == ""):
	confDB["excludedFolder"] = DEF_EXCLUDEDFOLDER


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
	#
	# itemToInstall class configuration
	#
	itemToInstall.verboseFlag_c = confDB["verbose"]
	itemToInstall.debugFlag_c = _DEBUG
		
	# Self calculated version number
	if (confDB["version"] == "auto"):
		confDB["version"] = getVersion()
		
	itemToInstall.set_envVars_c({
		"PRJNAME": confDB["prjName"],
		"PREFIX":  confDB["prefix"],
		"VERSION": confDB["version"]
	})
	
	if (confDB["cmd"] == "pkg"):
		a = Path(TMPFOLDER)
		b = Path(confDB["prefix"])
		itemToInstall.prefix_c = str(a / b.relative_to(b))
	else:
		itemToInstall.prefix_c = confDB["prefix"]
	
	pkgName = confDB["prjName"] + "-" +  confDB["prefix"]

	if (confDB["cmd"] == "install"):
		if (confDB["verbose"]):
			printTitle(f"Software to install: {pkgName}", 2)
			print("")

		#
		# pre-installation script execution
		#
		if ("preInstScript" in confDB and confDB["preInstScript"] != ""):
			envVarsDB = os.environ.copy()
			try:
				subprocess.run(confDB["preInstScript"], env=envVarsDB, check=True)
			
			except subprocess.CalledProcessError as ec:
				sysMessage(f"Script execution failed: {ec.cmd} (retcode={ec.returncode})", WIN_ERROR_EXTTOOLFAILED)


		myFile = Path(confDB["dataLogFolder"], confDB["prjName"])
		if (_DEBUG):
			db = confDB["dataLogFolder"]
			print(f"Packages-DB \"{db}\" is open")
			
		try:
			itemToInstall.repoFileH_c = open(myFile, 'w')

		except PermissionError:
			sysMessage(f"I am not allowed to write the {myFile} file", WIN_ERROR_FORBIDDENDATA)
	
		except OSError as e:
			sysMessage(f"I cannot open the {myFile} file (errno={e.errno}): {e.strerror}", WIN_ERROR_IOOPERFAILED)
		
	
	if (confDB["verbose"]):
		printTitle("Collecting data step...", 2)

	for file in Path(callerPWD).rglob(FOLDER_CONF_YAML):

		# Skip the excluded folder
		if (confDB["excludedFolder"] in file.parent.parts):
			continue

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


		#
		# Action
		#
		for section in appConf:
			# Message is an otional field
			if ("message" in section):
				printTitle(section["message"], 2)

			instObj = itemToInstall(section)
			
			try:
				if (confDB["cmd"] == "clean"):
					instObj.clean()
				else:
					instObj.build()

			except ConfigError as ec:
				if (is_anError(ec.code)):
					sysMessage(ec.message, ec.code)

				elif (confDB["verbose"]):
					sysMessage("Nothing to do", WIN_WARNING_NOTHINGTODO)
				
			if (confDB["cmd"] == "install" or confDB["cmd"] == "pkg"):
				if (confDB["verbose"]):
					print("\nFile installation procedure:")

				try:
					instObj.install()
					
				except ConfigError as ec:
					if (is_anError(ec.code)):
						sysMessage(ec.message, ec.code)
			
			
		# --- All sources tree has been analyzed
		
	if (confDB["cmd"] == "pkg"):
		if (confDB["verbose"]):
			printTitle("pkg construction...", 2)
				
	elif (confDB["cmd"] == "install"):
		# Pkg's files DB closing
		itemToInstall.repoFileH_c.close()
		
		#
		# post-installation script execution
		#
		if ("postInstScript" in confDB and confDB["postInstScript"]!= ""):
			envVarsDB = os.environ.copy()
			scriptFile = Path(callerPWD, confDB["postInstScript"])
			try:
				subprocess.run(scriptFile, env=envVarsDB, check=True)

			except subprocess.CalledProcessError as ec:
				sysMessage(f"Script execution failed: {ec.cmd} (retcode={ec.returncode})", WIN_ERROR_EXTTOOLFAILED)

		if (confDB["verbose"]):
			print("The \"" + confDB["prjName"] + "\" software has been correctly installed")
				
	# --- install, pkg, build, and clean options

sys.exit(err)
