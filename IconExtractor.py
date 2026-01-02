import os

def ExtractIconFromExe(ExePath):
	if not os.path.exists(ExePath):
		return None

	return f"{ExePath},0"
