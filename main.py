import sys
from ShortcutParser import GetDesktopShortcuts, ParseShortcutTarget, IsSteamShortcut, ExtractGameId
from SteamFinder import FindGameExe
from IconExtractor import ExtractIconFromExe
from ShortcutUpdater import UpdateShortcutIcon

def Main():
	print("Steam Icon Fixer")
	print("=" * 50)

	Shortcuts = GetDesktopShortcuts()
	print(f"Found {len(Shortcuts)} shortcut(s) on desktop")

	FixedCount = 0
	SkippedCount = 0
	ErrorCount = 0

	for Shortcut in Shortcuts:
		ShortcutName = Shortcut.name
		print(f"\nProcessing: {ShortcutName}")

		Target = ParseShortcutTarget(Shortcut)
		if not IsSteamShortcut(Target):
			print(f"  Skipped: Not a Steam game shortcut")
			SkippedCount += 1
			continue

		GameId = ExtractGameId(Target)
		if not GameId:
			print(f"  Error: Could not extract game ID")
			ErrorCount += 1
			continue

		print(f"  Game ID: {GameId}")

		ExePath = FindGameExe(GameId)
		if not ExePath:
			print(f"  Error: Could not find game executable")
			ErrorCount += 1
			continue

		print(f"  Found executable: {ExePath}")

		IconPath = ExtractIconFromExe(ExePath)
		if not IconPath:
			print(f"  Error: Could not extract icon")
			ErrorCount += 1
			continue

		print(f"  Extracted icon: {IconPath}")

		if UpdateShortcutIcon(Shortcut, IconPath):
			print(f"  Success: Icon updated!")
			FixedCount += 1
		else:
			print(f"  Error: Failed to update shortcut")
			ErrorCount += 1

	print("\n" + "=" * 50)
	print(f"Summary:")
	print(f"  Fixed: {FixedCount}")
	print(f"  Skipped: {SkippedCount}")
	print(f"  Errors: {ErrorCount}")
	print("=" * 50)

if __name__ == "__main__":
	try:
		Main()
	except KeyboardInterrupt:
		print("\n\nInterrupted by user")
		sys.exit(1)
	except Exception as E:
		print(f"\n\nUnexpected error: {E}")
		sys.exit(1)
