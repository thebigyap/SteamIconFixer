import configparser
import win32com.client

def UpdateShortcutIcon(ShortcutPath, IconPath):
	ShortcutPathStr = str(ShortcutPath)

	if ShortcutPathStr.lower().endswith(".url"):
		try:
			Config = configparser.ConfigParser()
			Config.read(ShortcutPathStr, encoding="utf-8")

			if "InternetShortcut" not in Config:
				Config.add_section("InternetShortcut")

			IconFile = IconPath.split(",")[0]
			Config["InternetShortcut"]["IconFile"] = IconFile
			if "," in IconPath:
				Config["InternetShortcut"]["IconIndex"] = IconPath.split(",")[1]

			with open(ShortcutPathStr, "w", encoding="utf-8") as File:
				Config.write(File, space_around_delimiters=False)
			return True
		except Exception:
			return False
	else:
		try:
			Shell = win32com.client.Dispatch("WScript.Shell")
			Shortcut = Shell.CreateShortcut(ShortcutPathStr)
			Shortcut.IconLocation = IconPath
			Shortcut.Save()
			return True
		except Exception:
			return False
