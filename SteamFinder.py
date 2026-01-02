import os
import string
import vdf
from pathlib import Path

def FindSteamInstall():
	CommonPaths = [
		os.path.join(os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"), "Steam"),
		os.path.join(os.environ.get("ProgramFiles", "C:\\Program Files"), "Steam"),
		os.path.expanduser("~\\Steam"),
	]

	for PathStr in CommonPaths:
		SteamPath = Path(PathStr)
		if SteamPath.exists() and (SteamPath / "steam.exe").exists():
			return str(SteamPath)

	return None

def FindSteamLibraryFolders():
	SteamLibraries = []

	for DriveLetter in string.ascii_uppercase:
		DrivePath = f"{DriveLetter}:\\"
		SteamLibraryPath = Path(DrivePath) / "SteamLibrary"

		if SteamLibraryPath.exists() and SteamLibraryPath.is_dir():
			SteamAppsDir = SteamLibraryPath / "steamapps"
			if SteamAppsDir.exists():
				SteamLibraries.append(str(SteamLibraryPath))

	return SteamLibraries

def GetSteamLibraries(SteamPath):
	Libraries = []

	if SteamPath:
		Libraries.append(SteamPath)

	LibraryFoldersPath = Path(SteamPath) / "config" / "libraryfolders.vdf" if SteamPath else None
	if LibraryFoldersPath and LibraryFoldersPath.exists():
		try:
			with open(LibraryFoldersPath, "r", encoding="utf-8") as File:
				Data = vdf.load(File)

			LibraryFolders = Data.get("LibraryFolders", {})
			for Key, Value in LibraryFolders.items():
				if isinstance(Value, dict) and "path" in Value:
					LibraryPath = Value["path"]
					if LibraryPath not in Libraries:
						Libraries.append(LibraryPath)
				elif isinstance(Value, str) and Key.isdigit():
					if Value not in Libraries:
						Libraries.append(Value)
		except Exception:
			pass

	SteamLibraryFolders = FindSteamLibraryFolders()
	for SteamLib in SteamLibraryFolders:
		if SteamLib not in Libraries:
			Libraries.append(SteamLib)

	return Libraries if Libraries else ([SteamPath] if SteamPath else [])

def FindGameExe(GameId):
	SteamPath = FindSteamInstall()
	Libraries = GetSteamLibraries(SteamPath)

	for LibraryPath in Libraries:
		if not LibraryPath:
			continue

		LibraryDir = Path(LibraryPath)
		SteamAppsDir = LibraryDir / "steamapps"

		if not SteamAppsDir.exists():
			continue

		ManifestFile = SteamAppsDir / f"appmanifest_{GameId}.acf"
		if not ManifestFile.exists():
			continue

		try:
			with open(ManifestFile, "r", encoding="utf-8") as File:
				ManifestData = vdf.load(File)

			AppState = ManifestData.get("AppState", {})
			InstalledDir = AppState.get("installdir", "")
			if not InstalledDir:
				continue

			GameDir = SteamAppsDir / "common" / InstalledDir
			if not GameDir.exists():
				continue

			ExeFiles = list(GameDir.rglob("*.exe"))
			if not ExeFiles:
				continue

			GameNameLower = InstalledDir.lower()
			UtilityWords = ["launcher", "editor", "crash", "uploader", "eac", "battleye", "easyanticheat", "protect", "setup", "uninstall", "redist", "vcredist", "directx", "dxsetup", "start_protected"]

			BestExe = None
			GoodExe = None
			FirstExe = ExeFiles[0]

			GameNameWords = [Word for Word in GameNameLower.split() if len(Word) > 3]

			for Exe in ExeFiles:
				ExeNameLower = Exe.name.lower()
				ExeNameNoExt = ExeNameLower.replace(".exe", "")

				if ExeNameNoExt == GameNameLower:
					BestExe = Exe
					break

				IsUtility = any(Word in ExeNameLower for Word in UtilityWords)

				if IsUtility:
					continue

				ContainsGameName = GameNameLower in ExeNameNoExt
				ContainsGameWord = any(Word in ExeNameNoExt for Word in GameNameWords)

				if ContainsGameName or ContainsGameWord:
					if GoodExe is None:
						GoodExe = Exe
				elif GoodExe is None:
					GoodExe = Exe

			SelectedExe = BestExe or GoodExe or FirstExe
			return str(SelectedExe)
		except Exception:
			continue

	return None
