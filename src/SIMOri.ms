/*
  SIMOri (시모리) - SID MoGraph  v0.7.0
  3ds Max 2027 용. 엔진은 MAXScript, 프리셋 화면은 Max 내장 Qt(simori_ui.py). V-Ray 함수는 쓰지 않는다.

  설계 원칙
  - 결과는 일반 키프레임으로만 남긴다. 렌더 중에 도는 콜백이 없다.
  - 재질, 렌더 설정, 오브젝트 형상은 건드리지 않는다.
  - 부품의 원래 위치는 노드 AppData 에 저장한다 (장면 파일에 함께 저장됨).
*/

global SIMOriUI
global SIMOri_noDialog
try (destroyDialog SIMOriUI) catch ()

-- 설정값 ------------------------------------------------------------------
struct SIMOriParams
(
	mode = 1,      -- 1 분해  2 조립  3 분해 후 재조립  4 등장  5 퇴장
	mv = 4,        -- 이동 방식
	dist = 100.0,  -- 거리 %
	rot = 0.0,     -- 회전 각도
	rotAx = 3,     -- 회전 축
	sc = 100.0,    -- 흩어졌을 때 크기 %
	hideOn = 0,    -- 등장 전 / 퇴장 후 숨김
	ord = 1,       -- 순서
	tie = 1,       -- 같은 높이 부품은 함께
	startF = 0,
	dur = 30,
	stag = 3,
	holdF = 30,
	ez = 1,        -- 움직임
	bnc = 50.0,    -- 튕김 세기 %
	rseed = 1
)

struct SIMOriPart (node, handle, base, cen, pmin, pmax, full, depth, ofs, s1, s2, t1, t2)

global SIMOri_cmpDepth
global SIMOri_cmpPair
fn SIMOri_cmpDepth a b =
(
	if a.depth < b.depth then -1
	else if a.depth > b.depth then 1
	else if a.handle < b.handle then -1
	else if a.handle > b.handle then 1
	else 0
)
fn SIMOri_cmpPair a b =
(
	if a[1] < b[1] then -1
	else if a[1] > b[1] then 1
	else a[2] - b[2]
)

-- 전역 이름
global SIMOri_ver
global SIMOri_A_RIG
global SIMOri_A_TM
global SIMOri_A_HND
global SIMOri_A_FULL
global SIMOri_A_ROT
global SIMOri_A_VIS
global SIMOri_A_BOX
global SIMOri_A_SET
global SIMOri_A_ID
global SIMOri_names
global SIMOri_previewLimit
global SIMOri_packFloats
global SIMOri_unpackFloats
global SIMOri_packTM
global SIMOri_unpackTM
global SIMOri_packParams
global SIMOri_unpackParams
global SIMOri_leafCtrls
global SIMOri_countKeys
global SIMOri_hasTMKeys
global SIMOri_clearTMKeys
global SIMOri_trimTMKeys
global SIMOri_className
global SIMOri_plainController
global SIMOri_ancestorAnimated
global SIMOri_getRigs
global SIMOri_loadParams
global SIMOri_saveParams
global SIMOri_rigExists
global SIMOri_nodeDepth
global SIMOri_getParts
global SIMOri_ease
global SIMOri_weightAt
global SIMOri_rankGroups
global SIMOri_rigBounds
global SIMOri_plan
global SIMOri_needFull
global SIMOri_poseAt
global SIMOri_setPose
global SIMOri_toBase
global SIMOri_makeFull
global SIMOri_visCtrl
global SIMOri_resetVis
global SIMOri_stepKey
global SIMOri_bakeVis
global SIMOri_bake
global SIMOri_preview
global SIMOri_usable
global SIMOri_create
global SIMOri_release
global SIMOri_detach
global SIMOri_presetParams
global SIMOri_trace = ""

SIMOri_ver = "0.7.0"
SIMOri_A_RIG = 827410001 -- 부품: 소속 ID
SIMOri_A_TM = 827410002 -- 부품: 원래 트랜스폼
SIMOri_A_HND = 827410003 -- 부품: 노드 핸들 (복제본 구분용)
SIMOri_A_FULL = 827410004 -- 부품: 회전/크기까지 키를 쓰는 중
SIMOri_A_ROT = 827410005 -- 부품: 원래 회전 컨트롤러가 Euler 였음
SIMOri_A_VIS = 827410006 -- 부품: 시모리가 Visibility 트랙을 추가함
SIMOri_A_BOX = 827410007 -- 부품: 원래 바운딩 박스
SIMOri_A_SET = 827410010 -- 기즈모: 설정값
SIMOri_A_ID = 827410011 -- 기즈모: ID
SIMOri_names = #("mode","mv","dist","rot","rotAx","sc","hideOn","ord","tie","startF","dur","stag","holdF","ez","bnc","rseed")
SIMOri_previewLimit = 600

-- 업데이트 ---------------------------------------------------------------
-- 저장소 main 의 version.txt 를 읽고, 새 버전이면 src 파일을 내려받아 바꾼다.
SIMOri_updBase = "https://raw.githubusercontent.com/min2786/simori/main/"
fn SIMOri_verNum v =
(
	local p = filterString v "."
	local n = 0
	for i = 1 to 3 do
	(
		local k = if i <= p.count then (p[i] as integer) else 0
		if k == undefined do k = 0
		n = n * 1000 + k
	)
	n
)
fn SIMOri_tls =
(
	try
	(
		local spm = dotNetClass "System.Net.ServicePointManager"
		spm.SecurityProtocol = dotNet.combineEnums spm.SecurityProtocol (dotNetClass "System.Net.SecurityProtocolType").Tls12
	)
	catch ()
)
fn SIMOri_get url =
(
	SIMOri_tls()
	try
	(
		local req = (dotNetClass "System.Net.WebRequest").Create (url + "?t=" + (timeStamp() as string))
		req.Timeout = 3000
		req.ReadWriteTimeout = 3000
		req.UserAgent = "SIMOri"
		local res = req.GetResponse()
		local rd = dotNetObject "System.IO.StreamReader" (res.GetResponseStream()) ((dotNetClass "System.Text.Encoding").UTF8)
		local s = rd.ReadToEnd()
		rd.Close()
		res.Close()
		s
	)
	catch undefined
)
-- 돌려주는 값: #(버전, 안내문) 또는 undefined
fn SIMOri_checkUpdate =
(
	local s = SIMOri_get (SIMOri_updBase + "version.txt")
	if s == undefined then undefined
	else
	(
		local ls = filterString s "\r\n"
		if ls.count == 0 then undefined
		else
		(
			local note = ""
			for i = 2 to ls.count do note += ls[i] + "\n"
			#(trimRight (trimLeft ls[1]), note)
		)
	)
)
-- 설치 파일 목록 (저장소의 files.txt). 받지 못하면 기본 목록을 쓴다
fn SIMOri_manifest =
(
	local s = SIMOri_get (SIMOri_updBase + "src/files.txt")
	local out = #()
	if s != undefined do for l in (filterString s "\r\n") where (trimLeft l) != "" and l[1] != "#" do append out (trimRight (trimLeft l))
	if out.count == 0 do out = #("SIMOri.ms", "header.png", "SID-SIMOri.mcr")
	out
)
-- 저장소 경로(src 기준) → 이 PC 에 놓일 경로
fn SIMOri_localPath f =
(
	if (toLower f) == "sid-simori.mcr" then ((getDir #userMacros) + "\\" + f)
	else ((getDir #userScripts) + "\\SIMOri\\" + (substituteString f "/" "\\"))
)
fn SIMOri_download files dstFn =
(
	SIMOri_tls()
	local wc = dotNetObject "System.Net.WebClient"
	wc.Headers.Add "User-Agent" "SIMOri"
	local ok = true
	for f in files while ok do
	(
		local t = dstFn f
		makeDir (getFilenamePath t) all:true
		try (wc.DownloadFile (SIMOri_updBase + "src/" + f + "?t=" + (timeStamp() as string)) t)
		catch (ok = false)
	)
	ok
)
fn SIMOri_tmpPath f = ((getDir #temp) + "\\SIMOri_update\\" + (substituteString f "/" "\\"))
fn SIMOri_installUpdate newVer =
(
	local files = SIMOri_manifest()
	local tmp = (getDir #temp) + "\\SIMOri_update\\"
	makeDir tmp all:true
	local ok = SIMOri_download files SIMOri_tmpPath
	if ok do
	(
		local txt = try ((dotNetClass "System.IO.File").ReadAllText (tmp + "SIMOri.ms")) catch ""
		ok = (findString txt ("SIMOri_ver = \"" + newVer + "\"")) != undefined
	)
	if ok do
	(
		for f in files do
		(
			local t = SIMOri_localPath f
			makeDir (getFilenamePath t) all:true
			if doesFileExist t do deleteFile t
			if not (copyFile (tmp + (substituteString f "/" "\\")) t) do ok = false
		)
	)
	ok
)
-- 예전 버전에서 업데이트해 새 파일이 빠졌으면 받아 온다
fn SIMOri_ensureFiles =
(
	local need = #("simori_ui.py", "presets.json", "ui/logo.png", "ui/Pretendard-Regular.otf")
	local miss = for f in need where not (doesFileExist (SIMOri_localPath f)) collect f
	if miss.count > 0 do
	(
		local files = for f in SIMOri_manifest() where not (doesFileExist (SIMOri_localPath f)) collect f
		SIMOri_download files SIMOri_localPath
	)
)
fn SIMOri_todayKey = (try (((dotNetClass "System.DateTime").Now).ToString "yyyyMMdd") catch "")

-- 문자열 변환 ---------------------------------------------------------
fn SIMOri_packFloats arr =
(
	local s = ""
	for v in arr do s += (formattedPrint (v as float) format:".9g") + " "
	s
)
fn SIMOri_unpackFloats s = (for tok in (filterString s " ") collect (tok as float))
fn SIMOri_packTM m =
(
	local a = #()
	for r in #(m.row1, m.row2, m.row3, m.row4) do (append a r.x; append a r.y; append a r.z)
	SIMOri_packFloats a
)
fn SIMOri_unpackTM s =
(
	local a = SIMOri_unpackFloats s
	matrix3 [a[1],a[2],a[3]] [a[4],a[5],a[6]] [a[7],a[8],a[9]] [a[10],a[11],a[12]]
)
fn SIMOri_packParams p =
(
	local a = for nm in SIMOri_names collect ((getProperty p (nm as name)) as float)
	SIMOri_packFloats a
)
fn SIMOri_unpackParams s =
(
	local p = SIMOriParams()
	local a = SIMOri_unpackFloats s
	local floats = #("dist","rot","sc","bnc")
	for i = 1 to SIMOri_names.count where i <= a.count and a[i] != undefined do
	(
		local v = a[i]
		if (findItem floats SIMOri_names[i]) == 0 do v = (floor (v + 0.5)) as integer
		setProperty p (SIMOri_names[i] as name) v
	)
	p
)

-- 컨트롤러 ------------------------------------------------------------
fn SIMOri_leafCtrls root =
(
	local todo = #(root)
	local found = #()
	while todo.count > 0 do
	(
		local ctl = todo[todo.count]
		deleteItem todo todo.count
		if ctl != undefined do
		(
			local cnt = ctl.numsubs
			if cnt == 0 then append found ctl
			else for si = 1 to cnt do
			(
				local sub = getSubAnim ctl si
				if sub != undefined and sub.controller != undefined do append todo sub.controller
			)
		)
	)
	found
)
fn SIMOri_countKeys ctl =
(
	local arr = ctl.keys
	if arr == undefined then 0 else arr.count
)
fn SIMOri_hasTMKeys n =
(
	local found = false
	for c in (SIMOri_leafCtrls n.controller) while not found do found = (SIMOri_countKeys c) > 0
	found
)
fn SIMOri_clearTMKeys n =
(
	for c in (SIMOri_leafCtrls n.controller) where (SIMOri_countKeys c) > 0 do deleteKeys c #allKeys
)
-- 첫 키를 만들 때 Max 가 0프레임에 자동으로 넣는 키를 제거
fn SIMOri_trimTMKeys n t1 t2 =
(
	for c in (SIMOri_leafCtrls n.controller) do
		for i = (SIMOri_countKeys c) to 1 by -1 do
		(
			local kt = (getKeyTime c i).frame
			if kt < (t1 - 0.01) or kt > (t2 + 0.01) do deleteKey c i
		)
)
fn SIMOri_className v = (toLower ((classOf v) as string))
fn SIMOri_plainController n =
(
	local good = false
	try
	(
		if (SIMOri_className n.controller) == "prs" do
		(
			local pc = SIMOri_className n.position.controller
			local rc = SIMOri_className n.rotation.controller
			local sc = SIMOri_className n.scale.controller
			good = (findItem #("position_xyz","bezier_position","linear_position","tcb_position") pc) > 0 and (findItem #("euler_xyz","bezier_rotation","linear_rotation","tcb_rotation") rc) > 0 and (findItem #("bezier_scale","linear_scale","tcb_scale","scalexyz") sc) > 0
		)
	)
	catch (good = false)
	good
)
fn SIMOri_ancestorAnimated n =
(
	local found = false
	local a = n.parent
	while a != undefined and not found do
	(
		try (found = SIMOri_hasTMKeys a) catch (found = true)
		a = a.parent
	)
	found
)

-- 장면 조회 -----------------------------------------------------------
fn SIMOri_getRigs = (for o in helpers where (getAppData o SIMOri_A_ID) != undefined collect o)
fn SIMOri_loadParams h =
(
	local s = getAppData h SIMOri_A_SET
	if s == undefined then SIMOriParams() else SIMOri_unpackParams s
)
fn SIMOri_saveParams h p = (setAppData h SIMOri_A_SET (SIMOri_packParams p))
fn SIMOri_rigExists id =
(
	local found = false
	for h in helpers while not found do found = ((getAppData h SIMOri_A_ID) == id)
	found
)
fn SIMOri_nodeDepth n =
(
	local d = 0
	local a = n.parent
	while a != undefined do (d += 1; a = a.parent)
	d
)
fn SIMOri_getParts h =
(
	local id = getAppData h SIMOri_A_ID
	local mem = for o in objects where (getAppData o SIMOri_A_RIG) == id collect o
	local seen = #()
	local res = #()
	-- 1차: 핸들이 일치하는 원본, 2차: 다른 장면에서 병합되어 핸들이 바뀐 것
	for pass = 1 to 2 do
		for o in mem do
		(
			local hs = getAppData o SIMOri_A_HND
			local own = (hs == (o.inode.handle as string))
			if (pass == 1 and own) or (pass == 2 and not own and (findItem seen hs) == 0) do
			(
				append seen hs
				local bx = SIMOri_unpackFloats (getAppData o SIMOri_A_BOX)
				local pt = SIMOriPart node:o handle:o.inode.handle
				pt.base = SIMOri_unpackTM (getAppData o SIMOri_A_TM)
				pt.pmin = [bx[1],bx[2],bx[3]]
				pt.pmax = [bx[4],bx[5],bx[6]]
				pt.cen = (pt.pmin + pt.pmax) / 2.0
				pt.full = (getAppData o SIMOri_A_FULL) == "1"
				pt.depth = SIMOri_nodeDepth o
				append res pt
			)
		)
	if res.count > 1 do qsort res SIMOri_cmpDepth
	res
)

-- 계산 ----------------------------------------------------------------
fn SIMOri_ease kind x0 b =
(
	local x = x0 as float
	if x <= 0.0 then 0.0
	else if x >= 1.0 then 1.0
	else case kind of
	(
		1: (x * x * (3.0 - 2.0 * x))
		2: (1.0 - (1.0 - x) * (1.0 - x) * (1.0 - x))
		3: (1.0 - (exp ((-1.0) * (9.0 - 6.0 * b) * x)) * (cos (720.0 * x)) * (1.0 - x))
		4: (
			local c = 3.4 * b
			local q = x - 1.0
			1.0 + (c + 1.0) * q * q * q + c * q * q
		)
		default: x
	)
)
-- 0 = 원래 자리, 1 = 흩어진 자리
fn SIMOri_weightAt p pt t =
(
	local d = p.dur as float
	local b = p.bnc / 100.0
	local a = SIMOri_ease p.ez ((t - pt.s1) / d) b
	case p.mode of
	(
		1: a
		2: (1.0 - a)
		3: (if t < pt.s2 then a else (1.0 - (SIMOri_ease p.ez ((t - pt.s2) / d) b)))
		4: (1.0 - a)
		default: a
	)
)
-- 값 순서대로 0부터 그룹 번호. tol 이내는 같은 그룹, tol < 0 이면 모두 따로
fn SIMOri_rankGroups vals tol =
(
	local pairs = for i = 1 to vals.count collect #(vals[i], i)
	qsort pairs SIMOri_cmpPair
	local g = 0
	local res = #()
	res.count = vals.count
	local ref = undefined
	for pr in pairs do
	(
		if ref == undefined then ref = pr[1]
		else if tol < 0 or (pr[1] - ref) > tol do
		(
			g += 1
			ref = pr[1]
		)
		res[pr[2]] = g
	)
	res
)
fn SIMOri_rigBounds parts =
(
	local mn = parts[1].pmin
	local mx = parts[1].pmax
	for pt in parts do
	(
		mn = [amin mn.x pt.pmin.x, amin mn.y pt.pmin.y, amin mn.z pt.pmin.z]
		mx = [amax mx.x pt.pmax.x, amax mx.y pt.pmax.y, amax mx.z pt.pmax.z]
	)
	#(mn, mx)
)
-- 각 부품의 이동량과 시작 프레임을 채우고 끝 프레임을 돌려준다
fn SIMOri_plan h parts p =
(
	local n = parts.count
	local bb = SIMOri_rigBounds parts
	local size = distance bb[1] bb[2]
	if size < 0.0001 do size = 1.0
	local orgPt = h.transform.row4
	local d = p.dist / 100.0

	seed p.rseed
	local rdir = for i = 1 to n collect
	(
		local v = [random (-1.0) (1.0), random (-1.0) (1.0), random (-1.0) (1.0)]
		if (length v) < 0.01 do v = [0,0,1]
		normalize v
	)
	local rord = for i = 1 to n collect (random 0.0 1.0)

	-- 이동량
	if p.mv >= 2 and p.mv <= 4 then
	(
		local axv = [0,0,1]
		local pvals = #()
		if p.mv == 2 then
		(
			axv = [1,0,0]
			pvals = for pt in parts collect pt.cen.x
		)
		else if p.mv == 3 then
		(
			axv = [0,1,0]
			pvals = for pt in parts collect pt.cen.y
		)
		else pvals = for pt in parts collect pt.cen.z
		local grp = SIMOri_rankGroups pvals (size * 0.002)
		local gm = 0
		for v in grp where v > gm do gm = v
		for i = 1 to n do
		(
			local amt = 0.0
			if gm > 0 do amt = ((grp[i] as float) / gm - 0.5) * size * d
			parts[i].ofs = axv * amt
		)
	)
	else for i = 1 to n do
	(
		parts[i].ofs = case p.mv of
		(
			1: ((parts[i].cen - orgPt) * d)
			5: ([1,0,0] * (size * d))
			6: ([-1,0,0] * (size * d))
			7: ([0,1,0] * (size * d))
			8: ([0,-1,0] * (size * d))
			9: ([0,0,1] * (size * d))
			10: ([0,0,-1] * (size * d))
			11: (rdir[i] * (size * d))
			default: [0,0,0]
		)
	)

	-- 순서
	local vals = case p.ord of
	(
		1: (for pt in parts collect pt.cen.z)
		2: (for pt in parts collect (0.0 - pt.cen.z))
		3: (for pt in parts collect pt.cen.x)
		4: (for pt in parts collect (0.0 - pt.cen.x))
		5: (for pt in parts collect pt.cen.y)
		6: (for pt in parts collect (0.0 - pt.cen.y))
		7: (for pt in parts collect (distance pt.cen orgPt))
		8: (for pt in parts collect (0.0 - (distance pt.cen orgPt)))
		9: (for pt in parts collect (toLower pt.node.name))
		default: rord
	)
	local tol = if p.tie == 1 and p.ord <= 8 then size * 0.002 else -1.0
	local rk = SIMOri_rankGroups vals tol
	local rmax = 0
	for v in rk where v > rmax do rmax = v

	local back = p.startF + rmax * p.stag + p.dur + p.holdF
	local last = p.startF
	for i = 1 to n do
	(
		local pt = parts[i]
		pt.s1 = p.startF + rk[i] * p.stag
		pt.s2 = back + (rmax - rk[i]) * p.stag
		pt.t1 = pt.s1
		pt.t2 = if p.mode == 3 then pt.s2 + p.dur else pt.s1 + p.dur
		if pt.t2 > last do last = pt.t2
	)

	-- 부모도 같은 묶음이면 부모가 움직이는 동안도 키가 필요하다 (parts 는 부모가 앞)
	local handles = for pt in parts collect pt.handle
	for pt in parts do
	(
		local a = pt.node.parent
		while a != undefined do
		(
			local idx = findItem handles a.inode.handle
			if idx > 0 do
			(
				pt.t1 = amin pt.t1 parts[idx].t1
				pt.t2 = amax pt.t2 parts[idx].t2
				if parts[idx].full do pt.full = true
			)
			a = a.parent
		)
	)
	last
)
fn SIMOri_needFull p = (p.rot != 0.0 or p.sc != 100.0)

fn SIMOri_poseAt p pt t =
(
	local w = SIMOri_weightAt p pt t
	local s = 1.0 + (p.sc / 100.0 - 1.0) * w
	if s < 0.001 do s = 0.001
	local m = pt.base * (transMatrix (-pt.cen))
	m = m * (scaleMatrix [s,s,s])
	if p.rot != 0.0 do
	(
		local axes = #([1,0,0],[0,1,0],[0,0,1])
		local ax = axes[p.rotAx]
		m = m * ((angleaxis (p.rot * w) ax) as matrix3)
	)
	m * (transMatrix (pt.cen + pt.ofs * w))
)
fn SIMOri_setPose p pt t =
(
	if pt.full then pt.node.transform = (SIMOri_poseAt p pt t)
	else
	(
		local w = SIMOri_weightAt p pt t
		in coordsys world (pt.node.pos = pt.base.row4 + pt.ofs * w)
	)
)

-- 장면 변경 -----------------------------------------------------------
fn SIMOri_toBase pt =
(
	SIMOri_clearTMKeys pt.node
	with animate off
	(
		if pt.full then pt.node.transform = pt.base
		else in coordsys world (pt.node.pos = pt.base.row4)
	)
)
-- 회전 키가 180도를 넘을 때 뒤집히지 않도록 쿼터니언 컨트롤러로 바꾼다
fn SIMOri_makeFull pt =
(
	local n = pt.node
	if (SIMOri_className n.rotation.controller) == "euler_xyz" do
	(
		n.rotation.controller = linear_rotation()
		setAppData n SIMOri_A_ROT "1"
	)
	setAppData n SIMOri_A_FULL "1"
	pt.full = true
)
fn SIMOri_visCtrl n =
(
	local c = undefined
	try (c = (getSubAnim n 1).controller) catch (c = undefined)
	c
)
fn SIMOri_resetVis n =
(
	if (getAppData n SIMOri_A_VIS) == "1" do
	(
		local c = SIMOri_visCtrl n
		if c != undefined do
		(
			deleteKeys c #allKeys
			with animate off (c.value = 1.0)
		)
	)
)
fn SIMOri_stepKey c t v =
(
	local newKey = addNewKey c t
	newKey.value = v
	newKey.inTangentType = #step
	newKey.outTangentType = #step
)
fn SIMOri_bakeVis p pt =
(
	local n = pt.node
	SIMOri_resetVis n
	if p.hideOn == 1 and (p.mode == 4 or p.mode == 5) do
	(
		-- 사용자가 만든 Visibility 애니메이션이 이미 있으면 건드리지 않는다
		if (SIMOri_visCtrl n) == undefined do
		(
			n.visibility = bezier_float()
			local nc = SIMOri_visCtrl n
			if nc != undefined do
			(
				with animate off (nc.value = 1.0)
				setAppData n SIMOri_A_VIS "1"
			)
		)
		if (getAppData n SIMOri_A_VIS) == "1" and (SIMOri_visCtrl n) != undefined do
		(
			local c = SIMOri_visCtrl n
			if p.mode == 4 then
			(
				SIMOri_stepKey c (pt.s1 - 1) 0.0
				SIMOri_stepKey c pt.s1 1.0
			)
			else
			(
				SIMOri_stepKey c (pt.s1 + p.dur - 1) 1.0
				SIMOri_stepKey c (pt.s1 + p.dur) 0.0
			)
		)
	)
)
fn SIMOri_bake h p =
(
	local parts = SIMOri_getParts h
	local last = p.startF
	if parts.count > 0 do
	(
		local oldDef = undefined
		try (oldDef = maxOps.autoKeyDefaultKeyOn; maxOps.autoKeyDefaultKeyOn = false) catch ()
		local err = undefined
		local stage = ""
		setWaitCursor()
		try
		(
			undo "SIMOri" on
			(
				with redraw off
				(
					stage = "설정 저장"
					SIMOri_saveParams h p
					local nf = SIMOri_needFull p
					if nf do for pt in parts do SIMOri_makeFull pt
					stage = "위치 계산"
					last = SIMOri_plan h parts p
					-- 부모가 회전/크기 키를 쓰면 자식도 함께 써야 한다
					for pt in parts where pt.full do SIMOri_makeFull pt
					stage = "원래 자리로"
					for pt in parts do SIMOri_toBase pt
					for pt in parts do
					(
						stage = "키 만들기"
						for t = pt.t1 to pt.t2 do
							with animate on (at time t (SIMOri_setPose p pt t))
						stage = "키 정리"
						SIMOri_trimTMKeys pt.node pt.t1 pt.t2
						stage = "숨김 처리"
						SIMOri_bakeVis p pt
					)
				)
			)
		)
		catch
		(
			err = "[" + stage + "] " + (getCurrentException())
			try (SIMOri_trace = getCurrentExceptionStackTrace()) catch (SIMOri_trace = "")
		)
		if oldDef != undefined do try (maxOps.autoKeyDefaultKeyOn = oldDef) catch ()
		setArrowCursor()
		redrawViews()
		if err != undefined do throw err
	)
	last
)
-- 슬라이더를 끄는 동안: 현재 프레임만 갱신. 손을 떼면 bake 가 전체를 다시 쓴다
fn SIMOri_preview h p parts =
(
	if parts.count > 0 and parts.count <= SIMOri_previewLimit do
	(
		local ready = true
		if SIMOri_needFull p do for pt in parts while ready do ready = pt.full
		if ready do
		(
			SIMOri_plan h parts p
			local t = (floor currentTime.frame) as integer
			with undo off
			(
				with redraw off
				(
					with animate on (at time t (for pt in parts do SIMOri_setPose p pt t))
				)
			)
			redrawViews()
		)
	)
)
fn SIMOri_usable n =
(
	local sup = superClassOf n
	local cn = SIMOri_className n.baseObject
	(sup == GeometryClass or sup == Shape) and (not (isGroupHead n)) and cn != "targetobject" and (findString cn "vrayplane") == undefined and (findString cn "tyflow") == undefined and (findString cn "phoenix") == undefined
)
-- 돌려주는 값: #(기즈모 또는 undefined, 적용 수, 이미 적용됨, 애니메이션 있음, 지원 안 함)
fn SIMOri_create p =
(
	local good = #()
	local nUsed = 0
	local nAnim = 0
	local nBad = 0
	for n in (selection as array) do
	(
		local rid = getAppData n SIMOri_A_RIG
		local mine = rid != undefined and (getAppData n SIMOri_A_HND) == (n.inode.handle as string) and (SIMOri_rigExists rid)
		if not (SIMOri_usable n) then
		(
			-- 그룹 헤드, 카메라, 라이트 등은 조용히 제외
		)
		else if mine then nUsed += 1
		else if not (SIMOri_plainController n) then nBad += 1
		else if (SIMOri_hasTMKeys n) or (SIMOri_ancestorAnimated n) then nAnim += 1
		else append good n
	)
	local h = undefined
	if good.count > 0 do
	(
		local id = genGuid()
		undo "SIMOri" on
		(
			local mn = good[1].min
			local mx = good[1].max
			for n in good do
			(
				local a = n.min
				local b = n.max
				mn = [amin mn.x a.x, amin mn.y a.y, amin mn.z a.z]
				mx = [amax mx.x b.x, amax mx.y b.y, amax mx.z b.z]
				for aid in #(SIMOri_A_FULL, SIMOri_A_ROT) do deleteAppData n aid
				setAppData n SIMOri_A_RIG id
				setAppData n SIMOri_A_HND (n.inode.handle as string)
				setAppData n SIMOri_A_TM (SIMOri_packTM n.transform)
				setAppData n SIMOri_A_BOX (SIMOri_packFloats #(a.x, a.y, a.z, b.x, b.y, b.z))
			)
			with animate off
			(
				h = Point pos:((mn + mx) / 2.0) size:((distance mn mx) * 0.1) cross:true box:true
			)
			h.name = uniqueName "SIMOri_"
			setAppData h SIMOri_A_ID id
			SIMOri_saveParams h p
		)
		SIMOri_bake h p
	)
	#(h, good.count, nUsed, nAnim, nBad)
)
-- 원래 자리로 되돌리고 시모리 정보 제거
fn SIMOri_release h =
(
	local parts = SIMOri_getParts h
	undo "SIMOri" on
	(
		with redraw off
		(
			for pt in parts do
			(
				SIMOri_clearTMKeys pt.node
				if (getAppData pt.node SIMOri_A_ROT) == "1" do pt.node.rotation.controller = Euler_XYZ()
			)
			for pt in parts do (SIMOri_toBase pt; SIMOri_resetVis pt.node)
			-- 부품 정보는 남겨 둔다. 기즈모가 없으면 무시되고, Ctrl+Z 로 기즈모가 살아나면 다시 쓰인다
			delete h
		)
	)
	redrawViews()
)
-- 키프레임은 남기고 시모리 정보만 제거
fn SIMOri_detach h =
(
	local parts = SIMOri_getParts h
	undo "SIMOri" on
	(
		delete h
	)
	redrawViews()
)
fn SIMOri_presetParams idx startF =
(
	local p = case idx of
	(
		1: (SIMOriParams mode:1 mv:1 dist:100.0 ord:8 ez:1 dur:40 stag:2)
		2: (SIMOriParams mode:1 mv:4 dist:150.0 ord:2 ez:1 dur:40 stag:3)
		3: (SIMOriParams mode:2 mv:4 dist:150.0 ord:1 ez:2 dur:40 stag:4)
		4: (SIMOriParams mode:3 mv:4 dist:150.0 ord:2 ez:1 dur:40 stag:3 holdF:30)
		5: (SIMOriParams mode:4 mv:12 sc:0.1 hideOn:1 ord:1 ez:4 bnc:50.0 dur:20 stag:3)
		6: (SIMOriParams mode:4 mv:9 dist:60.0 hideOn:1 ord:1 ez:3 bnc:40.0 dur:30 stag:4)
		7: (SIMOriParams mode:4 mv:10 dist:20.0 rot:180.0 rotAx:3 sc:0.1 hideOn:1 ord:7 ez:2 dur:30 stag:3)
		default: (SIMOriParams mode:5 mv:12 sc:0.1 hideOn:1 ord:2 ez:1 dur:20 stag:3)
	)
	p.startF = startF
	p
)


-- 프리셋 화면(simori_ui.py) 연결 ---------------------------------------------
-- 돌려주는 값은 "키=값;키=값" 문자열 (Python 에서 읽기 쉽게)
fn SIMOri_usableSel = (for n in (selection as array) where (SIMOri_usable n) collect n)
fn SIMOri_selInfo =
(
	local sel = selection as array
	local heads = for n in sel where (isGroupHead n) and n.parent == undefined collect n
	local parts = SIMOri_usableSel()
	local nm = if heads.count == 1 then heads[1].name else if parts.count > 0 then parts[1].name else ""
	"name=" + nm + ";count=" + (parts.count as string) + ";groups=" + (heads.count as string)
)
fn SIMOri_rigOfSel =
(
	local h = undefined
	for n in (selection as array) while h == undefined do
	(
		if (getAppData n SIMOri_A_ID) != undefined then h = n
		else
		(
			local rid = getAppData n SIMOri_A_RIG
			if rid != undefined do for g in SIMOri_getRigs() where (getAppData g SIMOri_A_ID) == rid do h = g
		)
	)
	h
)
-- 원하는 전체 길이에 맞춰 시차를 정한다
fn SIMOri_fitLength p n total =
(
	local body = total - p.dur - (if p.mode == 3 then p.holdF else 0)
	p.stag = if n > 1 then (amax 0 (amin 30 ((body / (n - 1)) as integer))) else 0
	p
)
fn SIMOri_extendRange last =
(
	if last != undefined and last > animationRange.end.frame do animationRange = interval animationRange.start (last as integer)
)
fn SIMOri_pyApply paramStr total =
(
	local p = execute ("SIMOriParams " + paramStr)
	local h = SIMOri_rigOfSel()
	local r = ""
	if h != undefined then
	(
		local n = (SIMOri_getParts h).count
		SIMOri_fitLength p n total
		local last = SIMOri_bake h p
		SIMOri_extendRange last
		r = "mode=rebake;rig=" + h.name + ";count=" + (n as string) + ";end=" + (last as string)
	)
	else
	(
		local n = (SIMOri_usableSel()).count
		SIMOri_fitLength p n total
		local res = SIMOri_create p
		local nm = if res[1] != undefined then res[1].name else ""
		local last = if res[1] != undefined then (p.startF + (n - 1) * p.stag + p.dur + (if p.mode == 3 then p.holdF else 0)) else 0
		SIMOri_extendRange last
		r = "mode=new;rig=" + nm + ";count=" + (res[2] as string) + ";used=" + (res[3] as string) + ";anim=" + (res[4] as string) + ";bad=" + (res[5] as string) + ";end=" + (last as string)
	)
	r
)
-- total 이 0 이하면 시차를 그대로 쓴다 (상세 편집)
fn SIMOri_pyRebake rigName paramStr total =
(
	local h = getNodeByName rigName
	if h == undefined or (getAppData h SIMOri_A_ID) == undefined then "mode=gone"
	else
	(
		local p = execute ("SIMOriParams " + paramStr)
		local n = (SIMOri_getParts h).count
		if total > 0 do SIMOri_fitLength p n total
		local last = SIMOri_bake h p
		SIMOri_extendRange last
		"mode=rebake;rig=" + h.name + ";count=" + (n as string) + ";end=" + (last as string)
	)
)
fn SIMOri_pyRelease rigName =
(
	local h = getNodeByName rigName
	if h != undefined and (getAppData h SIMOri_A_ID) != undefined do SIMOri_release h
	"ok"
)

fn SIMOri_pyRigs =
(
	local out = ""
	for h in SIMOri_getRigs() do out += h.name + "," + ((SIMOri_getParts h).count as string) + ";"
	out
)
fn SIMOri_pyParams rigName =
(
	local h = getNodeByName rigName
	if h == undefined then ""
	else
	(
		local p = SIMOri_loadParams h
		local s = ""
		for nm in SIMOri_names do s += nm + ":" + ((getProperty p (nm as name)) as string) + " "
		s
	)
)
fn SIMOri_pyDetach rigName =
(
	local h = getNodeByName rigName
	if h != undefined and (getAppData h SIMOri_A_ID) != undefined do SIMOri_detach h
	"ok"
)
fn SIMOri_pySelectParts rigName =
(
	local h = getNodeByName rigName
	if h != undefined do select (for pt in (SIMOri_getParts h) collect pt.node)
	"ok"
)
fn SIMOri_pyTime = ("s=" + ((animationRange.start.frame as integer) as string) + ";e=" + ((animationRange.end.frame as integer) as string) + ";t=" + ((currentTime.frame as integer) as string))
fn SIMOri_pySetTime f = (sliderTime = f; "ok")
fn SIMOri_pyExtend f = (SIMOri_extendRange f; "ok")



-- 대상 목록 (화면의 '1. 오브젝트나 그룹') ---------------------------------------
-- 맨 위 그룹은 그룹 하나로, 그룹 밖 오브젝트는 하나씩
fn SIMOri_members g =
(
	local out = #()
	local stack = #(g)
	while stack.count > 0 do
	(
		local x = stack[stack.count]
		deleteItem stack stack.count
		for c in x.children do (append out c; append stack c)
	)
	out
)
fn SIMOri_topGroup n =
(
	local g = undefined
	local p = n
	while p != undefined do
	(
		if isGroupHead p do g = p
		p = p.parent
	)
	g
)
-- "이름|핸들|g 또는 o|부품 수;..."
fn SIMOri_pySelList =
(
	local seen = #()
	local out = ""
	for n in (selection as array) do
	(
		local g = SIMOri_topGroup n
		local e = if g != undefined then g else n
		if (findItem seen e) == 0 and (g != undefined or (SIMOri_usable n)) do
		(
			append seen e
			local cnt = if g != undefined then (for m in (SIMOri_members g) where (SIMOri_usable m) collect m).count else 1
			out += e.name + "|" + (e.inode.handle as string) + "|" + (if g != undefined then "g" else "o") + "|" + (cnt as string) + ";"
		)
	)
	out
)
-- 핸들 목록 "1,2,3" 의 부품을 선택한다 (그룹은 안의 부품 전부). 돌려주는 값: 선택한 부품 수
fn SIMOri_pySelectHandles hs =
(
	local nodes = #()
	for t in (filterString hs ",") do
	(
		local n = maxOps.getNodeByHandle (t as integer)
		if n != undefined and (isValidNode n) do
		(
			if isGroupHead n then (for m in (SIMOri_members n) where (SIMOri_usable m) do appendIfUnique nodes m)
			else if (SIMOri_usable n) do appendIfUnique nodes n
		)
	)
	if nodes.count > 0 then select nodes else clearSelection()
	redrawViews()
	nodes.count as string
)
-- 살아 있는 핸들만 "1,2"
fn SIMOri_pyAlive hs =
(
	local out = #()
	for t in (filterString hs ",") do
	(
		local n = maxOps.getNodeByHandle (t as integer)
		if n != undefined and (isValidNode n) do append out t
	)
	local s = ""
	for i = 1 to out.count do s += (if i > 1 then "," else "") + out[i]
	s
)

-- 씬스틸러 (V-Ray 씬 만들기) ------------------------------------------------
-- 조절 중인 씬은 레이어 "SIMOri_씬" 에 있고, 오브젝트마다 사용자 속성 sim_live=true 를 단다.
-- 확정하면 "SIMOri_씬_확정 …" 레이어로 옮기고 표시를 떼어 더는 바꾸거나 지우지 않는다.
-- 지우기(확정 전)는 이 레이어만 지우고 배경·노출·렌더 설정·출력 크기를 만들기 전으로 돌린다.
global SIMOri_scLayerName = "SIMOri_씬"
global SIMOri_scEnvSaved
global SIMOri_scRenderSaved
fn SIMOri_scHasVRay = ((execute "VRayLight") != undefined)
fn SIMOri_scLayer =
(
	local L = LayerManager.getLayerFromName SIMOri_scLayerName
	if L == undefined do L = LayerManager.newLayerFromName SIMOri_scLayerName
	L
)
fn SIMOri_scAdd n = ((SIMOri_scLayer()).addNode n; setUserProp n "sim_live" true; n)
fn SIMOri_scNodes =
(
	local L = LayerManager.getLayerFromName SIMOri_scLayerName
	local arr = #()
	if L != undefined do L.nodes &arr
	arr
)
fn SIMOri_scIsVRay = (matchPattern ((classOf renderers.current) as string) pattern:"V_Ray*" and not (matchPattern ((classOf renderers.current) as string) pattern:"*GPU*"))
fn SIMOri_scPyIsVRay = (if SIMOri_scIsVRay() then "1" else "0")
-- V-Ray(CPU) 렌더러로 바꾼다. 돌려주는 값 "1" 성공
fn SIMOri_scSwitchVRay =
(
	local done = false
	for c in RendererClass.classes while not done do
	(
		local nm = c as string
		if (matchPattern nm pattern:"V_Ray*") and not (matchPattern nm pattern:"*GPU*") and not (matchPattern nm pattern:"*RT*") do
		(
			if SIMOri_scRenderSaved == undefined do SIMOri_scRenderSaved = #(renderers.current, renderWidth, renderHeight, undefined, undefined, undefined)
			renderers.current = c()
			done = true
		)
	)
	if done then "1" else "0"
)
fn SIMOri_scSaveEnv =
(
	if SIMOri_scEnvSaved == undefined do
	(
		local ex = try (SceneExposureControl.exposureControl) catch undefined
		SIMOri_scEnvSaved = #(backgroundColor, environmentMap, useEnvironmentMap, ex)
	)
)
fn SIMOri_scRestoreEnv =
(
	if SIMOri_scEnvSaved != undefined do
	(
		backgroundColor = SIMOri_scEnvSaved[1]
		environmentMap = SIMOri_scEnvSaved[2]
		useEnvironmentMap = SIMOri_scEnvSaved[3]
		try (SceneExposureControl.exposureControl = SIMOri_scEnvSaved[4]) catch ()
		SIMOri_scEnvSaved = undefined
	)
)
-- 렌더 설정: Bucket, Min 1 / Max subdivs, 출력 크기
fn SIMOri_scRender w h maxSub =
(
	local r = renderers.current
	if SIMOri_scRenderSaved == undefined then
		SIMOri_scRenderSaved = #(r, renderWidth, renderHeight, (try (r.imageSampler_type) catch undefined), (try (r.twoLevel_baseSubdivs) catch undefined), (try (r.twoLevel_fineSubdivs) catch undefined))
	else if SIMOri_scRenderSaved[4] == undefined do
	(
		SIMOri_scRenderSaved[4] = try (r.imageSampler_type) catch undefined
		SIMOri_scRenderSaved[5] = try (r.twoLevel_baseSubdivs) catch undefined
		SIMOri_scRenderSaved[6] = try (r.twoLevel_fineSubdivs) catch undefined
	)
	local ok = true
	try (r.imageSampler_type = 1) catch (ok = false)   -- 1 = Bucket
	try (r.twoLevel_baseSubdivs = 1) catch ()
	try (r.twoLevel_fineSubdivs = maxSub) catch (ok = false)
	renderWidth = w
	renderHeight = h
	try (renderSceneDialog.update()) catch ()
	if ok then "1" else "0"
)
fn SIMOri_scRestoreRender =
(
	local s = SIMOri_scRenderSaved
	if s != undefined do
	(
		if renderers.current != s[1] do try (renderers.current = s[1]) catch ()
		local r = renderers.current
		if s[4] != undefined do try (r.imageSampler_type = s[4]) catch ()
		if s[5] != undefined do try (r.twoLevel_baseSubdivs = s[5]) catch ()
		if s[6] != undefined do try (r.twoLevel_fineSubdivs = s[6]) catch ()
		renderWidth = s[2]
		renderHeight = s[3]
		try (renderSceneDialog.update()) catch ()
		SIMOri_scRenderSaved = undefined
	)
)
-- 조절 중인 씬만 지운다 (확정한 씬은 다른 레이어라 건드리지 않음)
fn SIMOri_scClear restore =
(
	local arr = for o in SIMOri_scNodes() where (getUserProp o "sim_live") == true collect o
	local n = arr.count
	undo "SIMOri 씬" on
	(
		local more = #()
		for o in arr where isValidNode o do (try (if o.target != undefined do append more o.target) catch ())
		delete (for o in (arr + more) where isValidNode o collect o)
		if restore do
		(
			SIMOri_scRestoreEnv()
			SIMOri_scRestoreRender()
		)
	)
	-- 4분할의 카메라 칸(오른쪽 위)은 Perspective 로
	try (if viewport.numViews == 4 do (viewport.activeViewport = 2; viewport.setType #view_persp_user)) catch ()
	redrawViews()
	n as string
)
fn SIMOri_scConfirm sceneName =
(
	local arr = for o in SIMOri_scNodes() where (getUserProp o "sim_live") == true collect o
	if arr.count == 0 then "0"
	else
	(
		local base = "SIMOri_씬_확정 " + sceneName
		local nm = base
		local i = 1
		while (LayerManager.getLayerFromName nm) != undefined do (i += 1; nm = base + " " + (i as string))
		local L = LayerManager.newLayerFromName nm
		for o in arr do
		(
			L.addNode o
			setUserPropBuffer o ""
		)
		-- 이제 되돌릴 값은 버린다 (확정이므로)
		SIMOri_scEnvSaved = undefined
		SIMOri_scRenderSaved = undefined
		(arr.count as string) + "|" + nm
	)
)
-- 대상 크기: 선택한 형상(없으면 장면의 형상 전부). 시모리 씬 레이어는 뺀다
fn SIMOri_scBBox =
(
	local pool = for o in (selection as array) where (SIMOri_usable o) collect o
	if pool.count == 0 do pool = for o in geometry where (SIMOri_usable o) and not o.isHidden collect o
	pool = for o in pool where not (matchPattern o.layer.name pattern:"SIMOri_씬*") collect o
	if pool.count == 0 then ""
	else
	(
		local mn = pool[1].min
		local mx = pool[1].max
		for o in pool do
		(
			local a = o.min
			local b = o.max
			mn = [amin mn.x a.x, amin mn.y a.y, amin mn.z a.z]
			mx = [amax mx.x b.x, amax mx.y b.y, amax mx.z b.z]
		)
		(mn.x as string) + "," + (mn.y as string) + "," + (mn.z as string) + "," + (mx.x as string) + "," + (mx.y as string) + "," + (mx.z as string) + "," + (pool.count as string)
	)
)
fn SIMOri_scAim n pos tgt =
(
	local z = normalize (pos - tgt)
	local m = matrixFromNormal z
	m.row4 = pos
	n.transform = m
)
fn SIMOri_scSetKelvin L k =
(
	if k > 0 do
	(
		try (L.color_mode = 1) catch ()
		try (L.color_temperature = k) catch (try (L.temperature = k) catch ())
	)
)
-- kind: "plane" | "sphere" | "dome".  mult·kelvin 은 기준값으로 저장해 두고 실시간 조절 때 곱한다
fn SIMOri_scLight kind pos tgt mult kelvin s0 s1 nm bright kshift =
(
	local L = case kind of
	(
		"dome": VRayLight type:1
		"sphere": VRayLight type:2
		default: VRayLight type:0
	)
	try (L.size0 = s0; L.size1 = s1) catch ()
	try (L.invisible = true) catch ()
	if kind == "dome" then L.pos = tgt else SIMOri_scAim L pos tgt
	L.name = uniqueName ("SIMOri_" + nm)
	SIMOri_scAdd L
	setUserProp L "sim_mult" mult
	setUserProp L "sim_k" kelvin
	L.multiplier = mult * bright
	if kelvin > 0 do SIMOri_scSetKelvin L (amax 1500 (amin 25000 (kelvin + kshift)))
	"ok"
)
fn SIMOri_scSun pos tgt power bright =
(
	local t = Targetobject pos:tgt
	local sun = VRaySun pos:pos target:t
	try (sun.size_multiplier = 3.0) catch ()
	sun.name = uniqueName "SIMOri_태양"
	t.name = sun.name + ".Target"
	SIMOri_scAdd sun
	SIMOri_scAdd t
	setUserProp sun "sim_sun" power
	try (sun.intensity_multiplier = power * bright) catch ()
	SIMOri_scSaveEnv()
	local sky = VRaySky()
	try (sky.manual_sun_node = true; sky.sun_node = sun; sky.sun_intensity_multiplier = power * bright) catch ()
	environmentMap = sky
	useEnvironmentMap = true
	"ok"
)
fn SIMOri_scBackground col =
(
	SIMOri_scSaveEnv()
	backgroundColor = col
	useEnvironmentMap = false
	"ok"
)
-- 3ds Max Physical Camera (V-Ray 가 모든 설정을 지원). 노출은 '목표 EV' 방식
fn SIMOri_scPhysSet cam ev fnum dof tilt focusDist =
(
	try (cam.exposure_gain_type = 1) catch ()       -- 1 = 목표 EV
	try (cam.exposure_value = ev) catch ()
	try (cam.f_number = fnum) catch ()
	try (cam.use_dof = dof) catch ()
	try (cam.specify_focus = true; cam.focus_distance = focusDist) catch ()
	try (cam.auto_vertical_tilt_correction = tilt) catch ()
)
fn SIMOri_scCamera pos tgt focal ev fnum dof tilt =
(
	local cam = Physical()
	try (cam.targeted = true) catch ()
	cam.pos = pos
	local t = try (cam.target) catch undefined
	if t == undefined then (t = Targetobject pos:tgt; try (cam.target = t) catch ())
	else t.pos = tgt
	try (cam.film_width_mm = 36.0) catch ()
	try (cam.focal_length_mm = focal) catch ()
	cam.name = uniqueName "SIMOri_카메라"
	t.name = cam.name + ".Target"
	SIMOri_scAdd cam
	SIMOri_scAdd t
	SIMOri_scPhysSet cam ev fnum dof tilt (distance pos tgt)
	-- 장면 노출을 피지컬 카메라 노출로
	SIMOri_scSaveEnv()
	try
	(
		local ex = Physical_Camera_Exposure_Control()
		try (ex.use_physical_camera_controls = true) catch ()
		SceneExposureControl.exposureControl = ex
	)
	catch ()
	"ok"
)
fn SIMOri_scCamObj = (local c = undefined; for o in SIMOri_scNodes() where (superClassOf o == camera) and (getUserProp o "sim_live") == true do c = o; c)
fn SIMOri_scCamSet pos tgt ev fnum dof tilt =
(
	local cam = SIMOri_scCamObj()
	if cam != undefined do
	(
		with animate off
		(
			cam.pos = pos
			try (cam.target.pos = tgt) catch ()
		)
		SIMOri_scPhysSet cam ev fnum dof tilt (distance pos tgt)
	)
	"ok"
)
-- 4분할: 1 왼쪽 위 Top, 2 오른쪽 위 카메라, 3 왼쪽 아래 Left, 4 오른쪽 아래 Perspective
fn SIMOri_scLayout =
(
	local cam = SIMOri_scCamObj()
	try
	(
		viewport.setLayout #layout_4
		viewport.activeViewport = 1
		viewport.setType #view_top
		viewport.activeViewport = 3
		viewport.setType #view_left
		viewport.activeViewport = 4
		viewport.setType #view_persp_user
		viewport.activeViewport = 2
		if cam != undefined then viewport.setCamera cam else viewport.setType #view_persp_user
		max zoomext sel all
	)
	catch ()
	if cam != undefined do (viewport.activeViewport = 2; try (viewport.setCamera cam) catch ())
	redrawViews()
	"ok"
)
fn SIMOri_scMtl col refl gloss nm =
(
	local m
	if (execute "VRayMtl") != undefined then
	(
		m = VRayMtl()
		m.diffuse = col
		m.reflection = color refl refl refl
		m.reflection_glossiness = gloss
	)
	else m = Standardmaterial diffuse:col
	m.name = "SIMOri_" + nm
	m
)
-- 바닥·무한 배경: 메시로 만들고 Editable Poly 로 바꾼다
fn SIMOri_scMesh nm verts faces col refl gloss =
(
	local m = mesh vertices:verts faces:faces
	for f = 1 to m.numfaces do setFaceSmoothGroup m f 1
	update m
	m.material = SIMOri_scMtl col refl gloss nm
	m.name = uniqueName ("SIMOri_" + nm)
	convertToPoly m
	SIMOri_scAdd m
	setUserProp m "sim_refl" refl
	"ok"
)
-- 실시간 조절: 밝기 배수, 색온도 이동, 바닥 반사 배수
fn SIMOri_scLive bright kshift reflMul =
(
	with undo off
	(
		for o in SIMOri_scNodes() where (getUserProp o "sim_live") == true do
		(
			local m = getUserProp o "sim_mult"
			if m != undefined do
			(
				try (o.multiplier = m * bright) catch ()
				local k = getUserProp o "sim_k"
				if k != undefined and k > 0 do SIMOri_scSetKelvin o (amax 1500 (amin 25000 (k + kshift)))
			)
			local sp = getUserProp o "sim_sun"
			if sp != undefined do
			(
				try (o.intensity_multiplier = sp * bright) catch ()
				try (environmentMap.sun_intensity_multiplier = sp * bright) catch ()
			)
			local rf = getUserProp o "sim_refl"
			if rf != undefined and o.material != undefined do
			(
				local v = amin 255 (rf * reflMul)
				try (o.material.reflection = color v v v) catch ()
			)
		)
	)
	redrawViews()
	"ok"
)

-- 화면 --------------------------------------------------------------------
rollout SIMOriUI "SIMOri 시모리  v0.7.0" width:568 height:540
(
	imgTag imgHead "" pos:[0,0] width:568 height:60
	label tddRig "묶음" pos:[12,78]
	dropdownlist ddRig "" pos:[86,74] width:190 items:#("(없음)") selection:1
	button btRefresh "새로고침" pos:[292,73] width:128 height:24
	button btSelect "부품 선택" pos:[428,73] width:128 height:24
	label tddPreset "프리셋" pos:[12,110]
	dropdownlist ddPreset "" pos:[86,106] width:190 items:#("분해 - 사방으로", "분해 - 위아래로", "조립 - 위아래에서 결합", "분해 후 재조립", "등장 - 커지면서", "등장 - 위에서 떨어지며 튕김", "등장 - 회전하며 커짐", "퇴장 - 작아지면서") selection:2
	button btCreate "선택한 부품에 적용" pos:[292,104] width:264 height:28
	groupBox gb1 "움직임" pos:[6,142] width:276 height:296
	groupBox gb2 "순서와 시간" pos:[286,142] width:276 height:296
	label tddMode "동작" pos:[12,168]
	dropdownlist ddMode "" pos:[86,164] width:190 items:#("분해", "조립", "분해 후 재조립", "등장", "퇴장") selection:1
	label tddMv "이동 방식" pos:[12,198]
	dropdownlist ddMv "" pos:[86,194] width:190 items:#("중심에서 사방으로", "X축으로 펼치기", "Y축으로 펼치기", "Z축으로 펼치기", "오른쪽(+X)", "왼쪽(-X)", "뒤(+Y)", "앞(-Y)", "위(+Z)", "아래(-Z)", "랜덤 방향", "이동 없음") selection:4
	label tspDist "거리 %" pos:[12,228]
	spinner spDist "" pos:[184,226] width:88 fieldWidth:70 range:[0,2000,100] type:#float scale:1
	label tspRot "회전 각도" pos:[12,256]
	spinner spRot "" pos:[184,254] width:88 fieldWidth:70 range:[-3600,3600,0] type:#float scale:1
	label tAx "회전 축" pos:[12,282]
	radiobuttons rbAx "" pos:[122,282] labels:#("X","Y","Z") default:3 columns:3
	label tspSc "흩어졌을 때 크기 %" pos:[12,312]
	spinner spSc "" pos:[184,310] width:88 fieldWidth:70 range:[0.1,500,100] type:#float scale:1
	checkbox ckHide "등장 전 / 퇴장 후 숨기기" pos:[12,338] width:264 checked:false
	label tddEz "느낌" pos:[12,370]
	dropdownlist ddEz "" pos:[86,366] width:190 items:#("부드럽게", "빠르게 나와 천천히", "튕김", "살짝 넘쳤다 돌아옴", "일정한 속도") selection:1
	label tspBnc "튕김 세기 %" pos:[12,400]
	spinner spBnc "" pos:[184,398] width:88 fieldWidth:70 range:[0,100,50] type:#float scale:1
	label tddOrd "순서" pos:[292,168]
	dropdownlist ddOrd "" pos:[366,164] width:190 items:#("아래 → 위", "위 → 아래", "왼쪽 → 오른쪽", "오른쪽 → 왼쪽", "앞 → 뒤", "뒤 → 앞", "안 → 밖", "밖 → 안", "이름순", "랜덤") selection:1
	checkbox ckTie "같은 높이·위치 부품은 함께" pos:[292,196] width:264 checked:true
	label tspStart "시작 프레임" pos:[292,228]
	spinner spStart "" pos:[464,226] width:88 fieldWidth:70 range:[-10000,100000,0] type:#integer
	label tspDur "부품당 길이 (프레임)" pos:[292,256]
	spinner spDur "" pos:[464,254] width:88 fieldWidth:70 range:[2,1000,40] type:#integer
	label tspStag "시차 (프레임)" pos:[292,284]
	spinner spStag "" pos:[464,282] width:88 fieldWidth:70 range:[0,200,3] type:#integer
	label tspHold "펼친 채 유지 (재조립용)" pos:[292,312]
	spinner spHold "" pos:[464,310] width:88 fieldWidth:70 range:[0,5000,30] type:#integer
	label tspSeed "랜덤 번호" pos:[292,340]
	spinner spSeed "" pos:[464,338] width:88 fieldWidth:70 range:[1,9999,1] type:#integer
	label lbEnd "끝 프레임: -" pos:[292,372] width:264
	button btRange "타임라인을 끝 프레임까지 늘리기" pos:[292,396] width:264 height:24
	checkbox ckLive "값을 바꾸면 바로 적용" pos:[12,452] width:264 checked:true
	button btApply "다시 적용" pos:[292,448] width:264 height:24
	button btRelease "원래대로 되돌리기" pos:[12,480] width:264 height:24
	button btDetach "키만 남기고 확정" pos:[292,480] width:264 height:24
	label lbMsg "부품을 선택하고 적용을 누르세요." pos:[12,514] width:410 height:18
	button btUpd "업데이트 확인" pos:[432,510] width:124 height:22

	local rigs = #()
	local cur = undefined
	local dragParts = undefined
	local lastEnd = undefined
	local updVer = undefined
	local updNote = ""

	fn say s = (lbMsg.text = s)
	fn updCheck manual =
	(
		local r = SIMOri_checkUpdate()
		if r == undefined then (if manual do say "업데이트 서버에 연결하지 못했습니다. 인터넷 연결을 확인하세요.")
		else if (SIMOri_verNum r[1]) > (SIMOri_verNum SIMOri_ver) then
		(
			updVer = r[1]
			updNote = r[2]
			btUpd.text = "새 버전 v" + updVer
			say ("시모리 v" + updVer + " 이 나왔습니다. 오른쪽 버튼을 누르면 설치합니다.")
		)
		else if manual do say ("최신 버전입니다. (v" + SIMOri_ver + ")")
	)
	fn showErr s =
	(
		format "SIMOri v% error: %\n%\n" SIMOri_ver s SIMOri_trace
		messageBox ("작업 중 오류가 났습니다. 이 내용을 그대로 알려주세요.\n\n" + s) title:"SIMOri"
	)
	fn readUI =
	(
		local p = SIMOriParams()
		p.mode = ddMode.selection
		p.mv = ddMv.selection
		p.dist = spDist.value
		p.rot = spRot.value
		p.rotAx = rbAx.state
		p.sc = spSc.value
		p.hideOn = if ckHide.checked then 1 else 0
		p.ez = ddEz.selection
		p.bnc = spBnc.value
		p.ord = ddOrd.selection
		p.tie = if ckTie.checked then 1 else 0
		p.startF = spStart.value
		p.dur = spDur.value
		p.stag = spStag.value
		p.holdF = spHold.value
		p.rseed = spSeed.value
		p
	)
	fn updateEnabled =
	(
		spHold.enabled = (ddMode.selection == 3)
		ckHide.enabled = (ddMode.selection >= 4)
		spBnc.enabled = (ddEz.selection == 3 or ddEz.selection == 4)
		local has = (cur != undefined)
		for b in #(btApply, btSelect, btRelease, btDetach, btRange) do b.enabled = has
	)
	fn writeUI p =
	(
		ddMode.selection = p.mode
		ddMv.selection = p.mv
		spDist.value = p.dist
		spRot.value = p.rot
		rbAx.state = p.rotAx
		spSc.value = p.sc
		ckHide.checked = (p.hideOn == 1)
		ddEz.selection = p.ez
		spBnc.value = p.bnc
		ddOrd.selection = p.ord
		ckTie.checked = (p.tie == 1)
		spStart.value = p.startF
		spDur.value = p.dur
		spStag.value = p.stag
		spHold.value = p.holdF
		spSeed.value = p.rseed
		updateEnabled()
	)
	fn showEnd v =
	(
		lastEnd = v
		if v == undefined then lbEnd.text = "끝 프레임: -"
		else
		(
			local over = v > animationRange.end.frame
			lbEnd.text = "끝 프레임: " + (v as string) + (if over then "  (타임라인보다 김)" else "")
		)
	)
	fn checkCur =
	(
		if cur != undefined and not (isValidNode cur) do cur = undefined
		cur != undefined
	)
	fn refresh pick: =
	(
		dragParts = undefined
		rigs = SIMOri_getRigs()
		if pick != unsupplied do cur = pick
		checkCur()
		if cur == undefined and rigs.count > 0 do cur = rigs[rigs.count]
		if rigs.count == 0 then
		(
			ddRig.items = #("(없음)")
			showEnd undefined
		)
		else
		(
			ddRig.items = for r in rigs collect r.name
			local i = findItem rigs cur
			if i == 0 do (i = 1; cur = rigs[1])
			ddRig.selection = i
			writeUI (SIMOri_loadParams cur)
			local parts = SIMOri_getParts cur
			if parts.count > 0 then showEnd (SIMOri_plan cur parts (SIMOri_loadParams cur))
			else showEnd undefined
		)
		updateEnabled()
	)
	fn doApply =
	(
		dragParts = undefined
		updateEnabled()
		if checkCur() then
		(
			try
			(
				showEnd (SIMOri_bake cur (readUI()))
				say "적용했습니다."
			)
			catch (showErr (getCurrentException()))
		)
		else if rigs.count > 0 do refresh()
	)
	fn onEdit = (if ckLive.checked then doApply() else updateEnabled())
	fn spun inSpin =
	(
		if inSpin then
		(
			if ckLive.checked and (checkCur()) do
			(
				try
				(
					if dragParts == undefined do dragParts = SIMOri_getParts cur
					SIMOri_preview cur (readUI()) dragParts
				)
				catch (dragParts = undefined)
			)
		)
		else onEdit()
	)

	on SIMOriUI open do
	(
		-- 로고 이미지가 없어도 기능은 그대로 동작한다
		try
		(
			local hf = (getDir #userScripts) + "\\SIMOri\\header.png"
			if doesFileExist hf do imgHead.bitmap = openBitMap hf
		)
		catch ()
		refresh()
		if cur == undefined do writeUI (SIMOri_presetParams 2 0)
		-- 하루 한 번만 자동으로 새 버전을 확인한다
		try
		(
			local ini = (getDir #userScripts) + "\\SIMOri\\SIMOri.ini"
			local today = SIMOri_todayKey()
			if (getINISetting ini "update" "last") != today do
			(
				setINISetting ini "update" "last" today
				updCheck false
			)
		)
		catch ()
	)
	on btUpd pressed do
	(
		if updVer == undefined do updCheck true
		if updVer != undefined do
			if queryBox ("시모리 v" + updVer + " 을 설치할까요?\n\n" + updNote + "\n장면에 적용한 키와 설정은 그대로 남습니다.") title:"SIMOri" do
			(
				if SIMOri_installUpdate updVer then
				(
					messageBox ("v" + updVer + " 을 설치했습니다. 창을 새로 엽니다.") title:"SIMOri"
					destroyDialog SIMOriUI
					fileIn ((getDir #userMacros) + "\\SID-SIMOri.mcr")
					fileIn ((getDir #userScripts) + "\\SIMOri\\SIMOri.ms")
				)
				else messageBox "설치하지 못했습니다. 잠시 후 다시 누르거나, 설치 파일(.mzp)로 설치해 주세요." title:"SIMOri"
			)
	)
	on btRefresh pressed do refresh()
	on ddRig selected i do (if rigs.count >= i and (isValidNode rigs[i]) then refresh pick:rigs[i] else refresh())
	on ddPreset selected i do
	(
		writeUI (SIMOri_presetParams i spStart.value)
		onEdit()
	)
	on btCreate pressed do
	(
		if selection.count == 0 then say "먼저 부품을 선택하세요."
		else
		(
			try
			(
				local r = SIMOri_create (readUI())
				if r[1] != undefined do refresh pick:r[1]
				local s = (r[2] as string) + "개 적용"
				if r[3] > 0 do s += ", 이미 적용됨 " + (r[3] as string)
				if r[4] > 0 do s += ", 애니메이션 있어 제외 " + (r[4] as string)
				if r[5] > 0 do s += ", 특수 컨트롤러 제외 " + (r[5] as string)
				say s
			)
			catch (showErr (getCurrentException()))
		)
	)
	on ddMode selected i do onEdit()
	on ddMv selected i do onEdit()
	on ddEz selected i do onEdit()
	on ddOrd selected i do onEdit()
	on rbAx changed s do onEdit()
	on ckHide changed s do onEdit()
	on ckTie changed s do onEdit()

	on spDist changed v inSpin do spun inSpin
	on spRot changed v inSpin do spun inSpin
	on spSc changed v inSpin do spun inSpin
	on spBnc changed v inSpin do spun inSpin
	on spStart changed v inSpin do spun inSpin
	on spDur changed v inSpin do spun inSpin
	on spStag changed v inSpin do spun inSpin
	on spHold changed v inSpin do spun inSpin
	on spSeed changed v inSpin do spun inSpin
	on spDist buttonup do onEdit()
	on spRot buttonup do onEdit()
	on spSc buttonup do onEdit()
	on spBnc buttonup do onEdit()
	on spStart buttonup do onEdit()
	on spDur buttonup do onEdit()
	on spStag buttonup do onEdit()
	on spHold buttonup do onEdit()
	on spSeed buttonup do onEdit()

	on btApply pressed do doApply()
	on btSelect pressed do (if checkCur() do select (for pt in (SIMOri_getParts cur) collect pt.node))
	on btRange pressed do
	(
		if lastEnd != undefined and lastEnd > animationRange.end.frame do
			animationRange = interval animationRange.start lastEnd
		showEnd lastEnd
	)
	on btRelease pressed do
	(
		if checkCur() do
		(
			try
			(
				SIMOri_release cur
				cur = undefined
				refresh()
				say "원래 상태로 되돌렸습니다."
			)
			catch (showErr (getCurrentException()))
		)
	)
	on btDetach pressed do
	(
		if checkCur() do
			if queryBox "키프레임만 남기고 시모리 연결을 끊습니다.\n이후에는 슬라이더로 수정할 수 없습니다. 계속할까요?" title:"SIMOri" do
			(
				try
				(
					SIMOri_detach cur
					cur = undefined
					refresh()
					say "키프레임만 남겼습니다."
				)
				catch (showErr (getCurrentException()))
			)
	)
)

fn SIMOri_openClassic =
(
	try (destroyDialog SIMOriUI) catch ()
	createDialog SIMOriUI style:#(#style_titlebar, #style_sysmenu, #style_minimizebox)
)
if SIMOri_noDialog != true do SIMOri_openClassic()
SIMOri_noDialog = false
