(
	local src = getFilenamePath (getThisScriptFilename())
	local dst = (getDir #userScripts) + "\\SIMOri\\"
	makeDir dst all:true
	local img = dst + "header.png"
	if doesFileExist img do deleteFile img
	copyFile (src + "header.png") img
	local target = dst + "SIMOri.ms"
	if doesFileExist target do deleteFile target
	if not (copyFile (src + "SIMOri.ms") target) then
		messageBox ("설치하지 못했습니다.\n" + target) title:"SIMOri"
	else
	(
		local mac = (getDir #userMacros) + "\\SID-SIMOri.mcr"
		if doesFileExist mac do deleteFile mac
		copyFile (src + "SID-SIMOri.mcr") mac
		fileIn mac
		fileIn target
		messageBox "시모리를 설치했습니다.\n\n다음부터는 Customize > Customize User Interface > Toolbars 에서\nCategory 를 SID 로 고르고 SIMOri 를 툴바로 끌어다 쓰세요." title:"SIMOri"
	)
)
