(
	local src = getFilenamePath (getThisScriptFilename())
	local dst = (getDir #userScripts) + "\\SIMOri\\"
	makeDir dst all:true
	makeDir (dst + "thumbs") all:true
	makeDir (dst + "ui") all:true
	local ok = true
	for f in #("SIMOri.ms", "simori_ui.py", "presets.json", "header.png") do
	(
		if doesFileExist (dst + f) do deleteFile (dst + f)
		if not (copyFile (src + f) (dst + f)) do ok = false
	)
	for f in (getFiles (src + "ui\\*.*")) do
	(
		local t = dst + "ui\\" + (filenameFromPath f)
		if doesFileExist t do deleteFile t
		copyFile f t
	)
	for f in (getFiles (src + "thumbs\\*.jpg")) do
	(
		local t = dst + "thumbs\\" + (filenameFromPath f)
		if doesFileExist t do deleteFile t
		copyFile f t
	)
	if not ok then messageBox ("설치하지 못했습니다.\n" + dst) title:"SIMOri"
	else
	(
		local mac = (getDir #userMacros) + "\\SID-SIMOri.mcr"
		if doesFileExist mac do deleteFile mac
		copyFile (src + "SID-SIMOri.mcr") mac
		fileIn mac
		messageBox "시모리를 설치했습니다.\n\nCustomize > Customize User Interface > Toolbars 에서\nCategory 를 SID 로 고르고 SIMOri 를 툴바로 끌어다 쓰세요.\n(이미 툴바에 있으면 그대로 누르면 새 화면이 열립니다.)" title:"SIMOri"
		macros.run "SID" "SIMOri"
	)
)
