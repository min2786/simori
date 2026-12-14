macroScript SIMOri category:"SID" buttonText:"SIMOri" toolTip:"SIMOri 시모리 - 프리셋"
(
	local d = (getDir #userScripts) + "\\SIMOri\\"
	if not (doesFileExist (d + "SIMOri.ms")) then messageBox ("시모리 파일이 없습니다. 다시 설치해 주세요.\n" + d) title:"SIMOri"
	else
	(
		global SIMOri_noDialog = true
		fileIn (d + "SIMOri.ms")
		try (SIMOri_ensureFiles()) catch ()
		if doesFileExist (d + "simori_ui.py") then python.ExecuteFile (d + "simori_ui.py")
		else SIMOri_openClassic()
	)
)
macroScript SIMOri_Classic category:"SID" buttonText:"SIMOri 상세" toolTip:"SIMOri 시모리 - 상세 옵션 (예전 창)"
(
	local f = (getDir #userScripts) + "\\SIMOri\\SIMOri.ms"
	if doesFileExist f then (global SIMOri_noDialog = false; fileIn f)
	else messageBox ("시모리 파일이 없습니다. 다시 설치해 주세요.\n" + f) title:"SIMOri"
)
