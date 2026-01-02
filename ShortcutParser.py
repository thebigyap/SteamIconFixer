import os
import configparser
import win32com.client
from pathlib import Path

def GetDesktopShortcuts():
	DesktopPath = os.path.join(os.path.expanduser("~"), "Desktop")
	DesktopDir = Path(DesktopPath)
	LnkShortcuts = list(DesktopDir.glob("*.lnk"))
	UrlShortcuts = list(DesktopDir.glob("*.url"))
	AllShortcuts = LnkShortcuts + UrlShortcuts
	return AllShortcuts

def ParseShortcutTarget(ShortcutPath):
	ShortcutPathStr = str(ShortcutPath)

	if ShortcutPathStr.lower().endswith(".url"):
		try:
			Config = configparser.ConfigParser()
			Config.read(ShortcutPathStr, encoding="utf-8")
			if "InternetShortcut" in Config:
				Target = Config["InternetShortcut"].get("URL", "")
				return Target
		except Exception:
			pass
		return None
	else:
		try:
			Shell = win32com.client.Dispatch("WScript.Shell")
			Shortcut = Shell.CreateShortcut(ShortcutPathStr)
			Target = Shortcut.TargetPath
			return Target
		except Exception:
			return None

def IsSteamShortcut(Target):
	if Target is None:
		return False
	return Target.startswith("steam://rungameid/")

def ExtractGameId(Target):
	if not IsSteamShortcut(Target):
		return None
	Prefix = "steam://rungameid/"
	if Target.startswith(Prefix):
		GameId = Target[len(Prefix):]
		return GameId
	return None
