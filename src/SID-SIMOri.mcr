macroScript SIMOri category:"SID" buttonText:"SIMOri" toolTip:"SIMOri 시모리"
(
	local f = (getDir #userScripts) + "\\SIMOri\\SIMOri.ms"
	if doesFileExist f then fileIn f
	else messageBox ("시모리 파일이 없습니다. 다시 설치해 주세요.\n" + f) title:"SIMOri"
)
