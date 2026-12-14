# -*- coding: utf-8 -*-
"""SIMOri 시모리 - 프리셋 화면 (3ds Max 2027 내장 Qt / PySide6)

엔진은 SIMOri.ms (MAXScript). 이 파일은 화면만 담당하고,
적용·다시 굽기·되돌리기는 SIMOri_pyApply / SIMOri_pyRebake / SIMOri_pyRelease 를 부른다.
Max 밖에서 실행하면 가짜 엔진으로 화면만 띄운다 (화면 확인용).
"""
import os
import json
import datetime

from PySide6 import QtCore, QtGui, QtWidgets

try:
    from pymxs import runtime as rt
    IN_MAX = True
except ImportError:  # 화면 확인용
    rt = None
    IN_MAX = False

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
if IN_MAX and not os.path.isfile(os.path.join(HERE, "presets.json")):
    # python.ExecuteFile 은 __file__ 을 주지 않을 수 있다 → 설치 폴더를 쓴다
    HERE = os.path.join(str(rt.getDir(rt.Name("userScripts"))), "SIMOri")
VERSION = "0.3.5"

# Max 기본 회색 테마에 맞춘 색. 라임은 선택과 적용에만 쓴다.
C = {
    "bg": "#444444", "panel": "#3D3D3D", "field": "#4E4E4E", "chip": "#5C5C5C",
    "line": "#2F2F2F", "text": "#DCDCDC", "muted": "#B4B4B4", "dim": "#9A9A9A",
    "card": "#4A4A4A", "cardOn": "#525252", "lime": "#B5D334", "yellow": "#ECE51C",
    "warn": "#F5A524", "err": "#FF6B6E", "blue": "#8EC3F5",
}

QSS = """
QWidget#SIMOri {{ background:{bg}; color:{text}; }}
QWidget {{ color:{text}; }}
QLabel[muted="1"] {{ color:{muted}; }}
QFrame#rail {{ background:{panel}; border-right:1px solid {line}; }}
QFrame#cats {{ background:{bg}; border-right:1px solid {line}; }}
QFrame#side {{ background:{bg}; border-left:1px solid {line}; }}
QFrame#foot {{ background:{bg}; border-top:1px solid {line}; }}
QFrame#status {{ background:{panel}; border-top:1px solid {line}; }}
QFrame#box {{ background:{field}; border-radius:3px; }}
QToolButton#railBtn {{ border:none; border-radius:3px; padding:6px 2px; color:{muted}; }}
QToolButton#railBtn:checked {{ background:{chip}; color:{lime}; }}
QToolButton#railBtn:hover {{ background:{field}; }}
QLineEdit {{ background:{field}; border:1px solid {line}; border-radius:3px; padding:5px 8px; color:{text}; }}
QListWidget#catList {{ background:transparent; border:none; outline:0; }}
QListWidget#catList::item {{ height:30px; padding:0 8px; border-radius:3px; }}
QListWidget#catList::item:selected {{ background:{chip}; color:{lime}; }}
QListWidget#catList::item:hover:!selected {{ background:{field}; }}
QPushButton {{ background:#5A5A5A; border:1px solid {line}; border-radius:3px; padding:5px 10px; color:{text}; }}
QPushButton:hover {{ background:#646464; }}
QPushButton:disabled {{ color:{dim}; background:{field}; }}
QPushButton#seg {{ background:{field}; border:none; border-radius:2px; padding:4px 10px; }}
QPushButton#seg:checked {{ background:{lime}; color:#1E1E1E; font-weight:bold; }}
QPushButton#apply {{ background:{lime}; color:#1E1E1E; border:none; font-size:15px; font-weight:bold; min-height:40px; }}
QPushButton#apply:hover {{ background:#C3DE4E; }}
QPushButton#apply:disabled {{ background:#6B7440; color:#2A2A2A; }}
QPushButton#link {{ background:transparent; border:none; color:{text}; }}
QPushButton#link:hover {{ text-decoration:underline; }}
QCheckBox {{ spacing:8px; }}
QComboBox {{ background:{field}; border:1px solid {line}; border-radius:3px; padding:3px 8px; }}
QSlider::groove:horizontal {{ height:4px; background:#353535; border-radius:2px; }}
QSlider::sub-page:horizontal {{ background:{lime}; border-radius:2px; }}
QSlider::handle:horizontal {{ background:#E6E6E6; width:14px; height:14px; margin:-6px 0; border-radius:7px; }}
QScrollArea {{ border:none; background:transparent; }}
QScrollBar:vertical {{ background:{bg}; width:10px; margin:0; border:none; }}
QScrollBar:horizontal {{ background:{bg}; height:10px; margin:0; border:none; }}
QScrollBar::handle:vertical {{ background:#666; border-radius:4px; min-height:30px; }}
QScrollBar::handle:horizontal {{ background:#666; border-radius:4px; min-width:30px; }}
QScrollBar::handle:hover {{ background:#7A7A7A; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background:{bg}; border:none; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width:0; height:0; border:none; background:none; }}
QScrollBar::up-arrow, QScrollBar::down-arrow, QScrollBar::left-arrow, QScrollBar::right-arrow {{ background:none; }}
QToolTip {{ background:#2B2B2B; color:{text}; border:1px solid {line}; }}
""".format(**C)

CATS = ["제품 광고", "옥외·SNS", "모션·영상", "질감·감성", "건축·공간", "기술·설명"]
USES = {  # 용도 → 해당 분류
    "상세페이지": {"제품 광고", "질감·감성", "기술·설명"},
    "SNS 세로": {"옥외·SNS", "질감·감성"},
    "옥외 전광판": {"옥외·SNS"},
    "유튜브·TV": {"모션·영상", "제품 광고", "건축·공간"},
}


# --------------------------------------------------------------------------
# 엔진 연결
# --------------------------------------------------------------------------
def kv(s):
    out = {}
    for part in str(s).split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = v
    return out


class Engine(object):
    """SIMOri.ms 함수 호출. Max 밖에서는 흉내만 낸다."""

    def __init__(self):
        self.ok = IN_MAX
        if IN_MAX:
            try:
                rt.execute("global SIMOri_noDialog = true")
                rt.fileIn(os.path.join(HERE, "SIMOri.ms"))
            except Exception as e:  # noqa
                self.ok = False
                self.error = str(e)

    def sel_info(self):
        if not self.ok:
            return {"name": "Product_A", "count": "38", "groups": "1"}
        return kv(rt.SIMOri_selInfo())

    def apply(self, params, total):
        if not self.ok:
            return {"mode": "new", "rig": "SIMOri_001", "count": "38", "end": str(total)}
        return kv(rt.SIMOri_pyApply(params, total))

    def rebake(self, rig, params, total):
        if not self.ok:
            return {"mode": "rebake", "rig": rig, "count": "38", "end": str(total)}
        return kv(rt.SIMOri_pyRebake(rig, params, total))

    def release(self, rig):
        if self.ok:
            rt.SIMOri_pyRelease(rig)

    def classic(self):
        if self.ok:
            rt.SIMOri_openClassic()

    def check_update(self):
        if not self.ok:
            fake = os.environ.get("SIMORI_FAKE_UPDATE")
            return (fake, "- 예시 안내") if fake else None
        r = rt.SIMOri_checkUpdate()
        if r is None:
            return None
        try:
            ver, note = str(r[0]), str(r[1])
        except Exception:
            return None
        if rt.SIMOri_verNum(ver) > rt.SIMOri_verNum(VERSION):
            return ver, note
        return ("", "")

    def install_update(self, ver):
        return bool(self.ok and rt.SIMOri_installUpdate(ver))

    def undo_hint(self):
        return "Ctrl+Z 로 되돌릴 수 있습니다." if self.ok else ""


# --------------------------------------------------------------------------
# 로그
# --------------------------------------------------------------------------
def log_dir():
    if IN_MAX:
        base = os.path.join(str(rt.getDir(rt.Name("userScripts"))), "SIMOri", "logs")
    else:
        base = os.path.join(HERE or ".", "logs")
    try:
        os.makedirs(base, exist_ok=True)
    except Exception:
        pass
    return base


def write_log(level, msg):
    now = datetime.datetime.now()
    path = os.path.join(log_dir(), "simori_%s.log" % now.strftime("%Y%m%d"))
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write("%s [%s] %s\n" % (now.strftime("%H:%M:%S"), level, msg))
    except Exception:
        pass


# --------------------------------------------------------------------------
# 프리셋 카드 (그리드)
# --------------------------------------------------------------------------
ROLE_P = QtCore.Qt.UserRole + 1


class CardDelegate(QtWidgets.QStyledItemDelegate):
    def __init__(self, view, pix):
        super().__init__(view)
        self.view = view
        self.pix = pix  # id -> QPixmap

    def sizeHint(self, option, index):
        return self.view.gridSize()

    def paint(self, p, option, index):
        pr = index.data(ROLE_P)
        if not pr:
            return
        g = self.view.gridSize()
        r = QtCore.QRect(option.rect.left() + GAP // 2, option.rect.top() + GAP // 2, g.width() - GAP, g.height() - GAP)
        on = bool(option.state & QtWidgets.QStyle.State_Selected)
        hover = bool(option.state & QtWidgets.QStyle.State_MouseOver)
        p.save()
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setPen(QtGui.QPen(QtGui.QColor(C["lime"]), 2) if on else QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor(C["cardOn"] if (on or hover) else C["card"]))
        p.drawRoundedRect(QtCore.QRectF(r).adjusted(1, 1, -1, -1), 4, 4)

        img = QtCore.QRect(r.left() + 6, r.top() + 6, r.width() - 12, int((r.width() - 12) * 0.42))
        pm = self.pix.get(pr["id"])
        if pm and not pm.isNull():
            scaled = pm.scaled(img.size(), QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
            sx = (scaled.width() - img.width()) // 2
            sy = (scaled.height() - img.height()) // 2
            path = QtGui.QPainterPath()
            path.addRoundedRect(QtCore.QRectF(img), 3, 3)
            p.setClipPath(path)
            p.drawPixmap(img, scaled, QtCore.QRect(sx, sy, img.width(), img.height()))
            p.setClipping(False)
        else:
            p.fillRect(img, QtGui.QColor("#333"))
        if on:
            c = QtCore.QRectF(img.right() - 28, img.top() + 6, 22, 22)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(QtGui.QColor(C["lime"]))
            p.drawEllipse(c)
            p.setPen(QtGui.QPen(QtGui.QColor("#1E1E1E"), 2.2))
            p.drawPolyline([QtCore.QPointF(c.left() + 6, c.center().y()), QtCore.QPointF(c.left() + 10, c.bottom() - 7), QtCore.QPointF(c.right() - 5, c.top() + 7)])

        f = QtGui.QFont(option.font)
        y = img.bottom() + 8
        f.setPointSizeF(f.pointSizeF() + 1.5)
        f.setBold(True)
        p.setFont(f)
        fm = QtGui.QFontMetrics(f)
        lenTxt = "%df" % pr["len"]
        f2 = QtGui.QFont(option.font)
        fm2 = QtGui.QFontMetrics(f2)
        lw = fm2.horizontalAdvance(lenTxt)
        nameRect = QtCore.QRect(r.left() + 9, y, r.width() - 24 - lw, fm.height())
        p.setPen(QtGui.QColor(C["text"]))
        p.drawText(nameRect, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, fm.elidedText(pr["name"], QtCore.Qt.ElideRight, nameRect.width()))
        p.setFont(f2)
        p.setPen(QtGui.QColor("#D0D0D0"))
        p.drawText(QtCore.QRect(r.right() - 9 - lw, y, lw, fm.height()), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, lenTxt)

        y2 = y + fm.height() + 4
        p.setPen(QtGui.QColor(C["muted"]))
        p.drawText(QtCore.QRect(r.left() + 9, y2, r.width() - 18, fm2.height() + 4), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, pr["tag"])
        if pr.get("pop"):
            t = pr["pop"] + " 인기"
            w = fm2.horizontalAdvance(t) + 14
            b = QtCore.QRectF(r.right() - 9 - w, y2, w, fm2.height() + 4)
            dom = pr["pop"] == "국내"
            p.setPen(QtGui.QPen(QtGui.QColor("#8F8B2A" if dom else "#3A5F86"), 1))
            p.setBrush(QtGui.QColor(C["field"]))
            p.drawRoundedRect(b, 2, 2)
            p.setPen(QtGui.QColor(C["yellow"] if dom else C["blue"]))
            p.drawText(b, QtCore.Qt.AlignCenter, t)
        p.restore()


GAP = 12  # 카드 사이 간격


class Grid(QtWidgets.QListWidget):
    COLS = 3

    def __init__(self, pix):
        super().__init__()
        self.setViewMode(QtWidgets.QListView.IconMode)
        self.setResizeMode(QtWidgets.QListView.Adjust)
        self.setMovement(QtWidgets.QListView.Static)
        self.setUniformItemSizes(True)
        self.setSpacing(0)
        self.setMouseTracking(True)
        self.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(24)
        # 스크롤바가 생겼다 사라지면 폭이 바뀌어 카드가 계속 다시 배치된다 → 자리를 항상 잡아 둔다
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self._last = None
        self.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.setStyleSheet("QListWidget{background:transparent;outline:0;} QListWidget::item{background:transparent;}")
        self.setItemDelegate(CardDelegate(self, pix))

    def resizeEvent(self, e):
        self.relayout()
        super().resizeEvent(e)

    def relayout(self):
        w = self.viewport().width() - 2
        cw = max(190, w // self.COLS)
        fn = QtGui.QFont(self.font())
        fn.setPointSizeF(fn.pointSizeF() + 1.5)
        fn.setBold(True)
        h_name = QtGui.QFontMetrics(fn).height()
        h_small = QtGui.QFontMetrics(self.font()).height()
        img_h = int((cw - GAP - 12) * 0.42)
        # 카드 = 여백6 + 사진 + 8 + 이름 + 4 + 분류줄(+4) + 아래 여백 10, 바깥 간격 GAP
        size = QtCore.QSize(cw, 6 + img_h + 8 + h_name + 4 + h_small + 4 + 10 + GAP)
        if size != self._last:
            self._last = size
            self.setGridSize(size)


# --------------------------------------------------------------------------
# 작은 부품들
# --------------------------------------------------------------------------
def label(text, muted=False, bold=False, size=None):
    l = QtWidgets.QLabel(text)
    if muted:
        l.setProperty("muted", "1")
    f = l.font()
    if bold:
        f.setBold(True)
    if size:
        f.setPointSizeF(f.pointSizeF() + size)
    l.setFont(f)
    return l


class Segmented(QtWidgets.QFrame):
    changed = QtCore.Signal(int)

    def __init__(self, items, disabled=(), tips=None):
        super().__init__()
        self.setObjectName("box")
        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(2)
        self.group = QtWidgets.QButtonGroup(self)
        for i, t in enumerate(items):
            b = QtWidgets.QPushButton(t)
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setCursor(QtCore.Qt.PointingHandCursor)
            if i in disabled:
                b.setEnabled(False)
                b.setToolTip((tips or {}).get(i, "다음 버전에서 열립니다."))
            self.group.addButton(b, i)
            lay.addWidget(b)
        self.group.button(0).setChecked(True)
        self.group.idClicked.connect(self.changed.emit)


class Knob(QtWidgets.QFrame):
    """한 조절 = 한 칸. 윗줄: 이름 · 값,  아랫줄: 낮은 쪽 ─ 슬라이더 ─ 높은 쪽"""
    released = QtCore.Signal()

    def __init__(self, name, lo, hi, fmt, rng=(0, 100), val=50):
        super().__init__()
        self.fmt = fmt
        self.setObjectName("knob")
        self.setStyleSheet("QFrame#knob{background:%s;border-radius:3px;} QFrame#knob:disabled{background:#474747;}" % C["field"])
        v = QtWidgets.QVBoxLayout(self)
        v.setContentsMargins(10, 7, 10, 8)
        v.setSpacing(4)
        top = QtWidgets.QHBoxLayout()
        self.nameLbl = label(name, bold=True)
        top.addWidget(self.nameLbl)
        top.addStretch(1)
        self.val = QtWidgets.QLabel()
        self.val.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.val.setStyleSheet("color:%s;font-weight:bold;" % C["lime"])
        top.addWidget(self.val)
        v.addLayout(top)
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(8)
        small = QtGui.QFont(self.font())
        small.setPointSizeF(max(7.5, small.pointSizeF() - 1))
        self.lo = label(lo, muted=True)
        self.hi = label(hi, muted=True)
        for l, al in ((self.lo, QtCore.Qt.AlignLeft), (self.hi, QtCore.Qt.AlignRight)):
            l.setFont(small)
            l.setMinimumWidth(34)
            l.setAlignment(al | QtCore.Qt.AlignVCenter)
        self.s = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.s.setRange(*rng)
        self.s.setValue(val)
        self.s.setCursor(QtCore.Qt.PointingHandCursor)
        row.addWidget(self.lo)
        row.addWidget(self.s, 1)
        row.addWidget(self.hi)
        v.addLayout(row)
        self.s.valueChanged.connect(self._show)
        self.s.sliderReleased.connect(self.released.emit)
        self._show(self.s.value())

    def setEnabled(self, on):
        super().setEnabled(on)
        self.val.setStyleSheet("color:%s;font-weight:bold;" % (C["lime"] if on else C["dim"]))

    def _show(self, x):
        self.val.setText(self.fmt(x))

    def value(self):
        return self.s.value()

    def set(self, x, rng=None):
        self.s.blockSignals(True)
        if rng:
            self.s.setRange(*rng)
        self.s.setValue(x)
        self.s.blockSignals(False)
        self._show(self.s.value())


# --------------------------------------------------------------------------
# 메인 창
# --------------------------------------------------------------------------
class SIMOriWindow(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, QtCore.Qt.Window)
        self.setObjectName("SIMOri")
        self.setWindowTitle("SIMOri 시모리 - 프리셋  v" + VERSION)
        f = QtGui.QFont(self.font())
        try:
            f.setFamilies(["Segoe UI", "Malgun Gothic", "맑은 고딕"])
        except AttributeError:
            f.setFamily("Malgun Gothic")
        f.setStyleStrategy(QtGui.QFont.PreferAntialias)
        if f.pointSizeF() < 9:
            f.setPointSizeF(9)
        self.setFont(f)
        self.setStyleSheet(QSS)
        self.resize(1300, 820)
        self.setMinimumSize(1060, 640)
        ico = os.path.join(HERE, "header.png")
        self.engine = Engine()
        self.rig = None
        self.cur = None
        self.update_ver = None

        data = json.load(open(os.path.join(HERE, "presets.json"), encoding="utf-8"))
        self.presets = data["presets"]
        self.pix = {}
        for pr in self.presets:
            self.pix[pr["id"]] = QtGui.QPixmap(os.path.join(HERE, pr["thumb"]))

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        body = QtWidgets.QHBoxLayout()
        body.setSpacing(0)
        root.addLayout(body, 1)
        body.addWidget(self._rail())
        body.addWidget(self._cats())
        body.addWidget(self._main(), 1)
        body.addWidget(self._side())
        root.addWidget(self._notice())
        root.addWidget(self._status())

        self.refresh_target()
        self.filter()
        self.grid.setCurrentRow(0)
        QtCore.QTimer.singleShot(1500, self.auto_update_check)
        self.updTimer = QtCore.QTimer(self)
        self.updTimer.timeout.connect(self.auto_update_check)
        self.updTimer.start(30 * 60 * 1000)  # 창을 켜 둔 동안 30분마다 확인
        if IN_MAX and not self.engine.ok:
            self.say("엔진을 불러오지 못했습니다: " + getattr(self.engine, "error", ""), "err")

    # ---- 왼쪽 메뉴 ------------------------------------------------------
    def _rail(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("rail")
        fr.setFixedWidth(78)
        v = QtWidgets.QVBoxLayout(fr)
        v.setContentsMargins(6, 10, 6, 10)
        v.setSpacing(4)
        st = self.style()
        items = [
            ("프리셋", QtWidgets.QStyle.SP_FileDialogContentsView, None),
            ("상세 편집", QtWidgets.QStyle.SP_FileDialogDetailedView, self.open_detail),
            ("내 프리셋", QtWidgets.QStyle.SP_DialogSaveButton, None),
            ("설정", QtWidgets.QStyle.SP_BrowserReload, None),
        ]
        for i, (t, icon, fn) in enumerate(items):
            b = QtWidgets.QToolButton()
            b.setObjectName("railBtn")
            b.setText(t)
            b.setIcon(st.standardIcon(icon))
            b.setIconSize(QtCore.QSize(20, 20))
            b.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
            b.setFixedSize(66, 58)
            b.setCursor(QtCore.Qt.PointingHandCursor)
            if i == 0:
                b.setCheckable(True)
                b.setChecked(True)
            if t == "내 프리셋":
                b.setEnabled(False)
                b.setToolTip("다음 버전에서 열립니다.")
            if t == "설정":
                b.setEnabled(False)
                b.setToolTip("다음 버전에서 열립니다. 업데이트는 아래쪽 '업데이트' 버튼을 누르세요.")
            if fn:
                b.clicked.connect(fn)
            v.addWidget(b, 0, QtCore.Qt.AlignHCenter)
        v.addStretch(1)
        return fr

    # ---- 분류 ----------------------------------------------------------
    def _cats(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("cats")
        fr.setFixedWidth(190)
        v = QtWidgets.QVBoxLayout(fr)
        v.setContentsMargins(10, 14, 10, 10)
        v.setSpacing(6)
        self.search = QtWidgets.QLineEdit()
        self.search.setPlaceholderText("프리셋 찾기")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.filter)
        v.addWidget(self.search)
        v.addSpacing(6)
        v.addWidget(label("종류", muted=True))
        self.kind = Segmented(["풀프리셋", "모션", "스테이지"], disabled=(1, 2))
        v.addWidget(self.kind)
        v.addSpacing(6)
        v.addWidget(label("분류", muted=True))
        self.catList = QtWidgets.QListWidget()
        self.catList.setObjectName("catList")
        self.catList.setCursor(QtCore.Qt.PointingHandCursor)
        self.catList.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        for name in ["전체"] + CATS:
            n = len(self.presets) if name == "전체" else sum(1 for p in self.presets if p["tag"] == name)
            it = QtWidgets.QListWidgetItem("%s\t%d" % (name, n))
            it.setData(QtCore.Qt.UserRole, name)
            self.catList.addItem(it)
        self.catList.setItemDelegate(CatDelegate(self.catList))
        self.catList.setFixedHeight(32 * self.catList.count() + 4)
        self.catList.setCurrentRow(0)
        self.catList.currentRowChanged.connect(self.filter)
        v.addWidget(self.catList)
        v.addSpacing(8)
        v.addWidget(label("용도", muted=True))
        self.useChecks = {}
        for name in list(USES) + ["국내·해외 인기만"]:
            c = QtWidgets.QCheckBox(name)
            c.setCursor(QtCore.Qt.PointingHandCursor)
            c.toggled.connect(self.filter)
            self.useChecks[name] = c
            v.addWidget(c)
        v.addStretch(1)
        return fr

    # ---- 가운데 ----------------------------------------------------------
    def _main(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        v.setContentsMargins(16, 12, 10, 0)
        v.setSpacing(10)
        steps = QtWidgets.QHBoxLayout()
        steps.setSpacing(8)
        self.stepLabels = []
        for i, t in enumerate(["대상 확인", "프리셋 고르기", "간단 조절", "적용"]):
            dot = QtWidgets.QLabel(str(i + 1))
            dot.setFixedSize(22, 22)
            dot.setAlignment(QtCore.Qt.AlignCenter)
            tx = QtWidgets.QLabel(t)
            self.stepLabels.append((dot, tx))
            steps.addWidget(dot)
            steps.addWidget(tx)
            if i < 3:
                ln = QtWidgets.QFrame()
                ln.setFixedSize(28, 1)
                ln.setStyleSheet("background:#5A5A5A;")
                steps.addWidget(ln)
        steps.addStretch(1)
        v.addLayout(steps)
        head = QtWidgets.QHBoxLayout()
        self.listTitle = label("전체 프리셋", bold=True, size=3)
        head.addWidget(self.listTitle)
        self.listCount = label("", muted=True)
        head.addWidget(self.listCount)
        head.addStretch(1)
        head.addWidget(label("정렬", muted=True))
        self.sort = QtWidgets.QComboBox()
        self.sort.addItems(["기본 순서", "이름순", "짧은 순", "긴 순"])
        self.sort.currentIndexChanged.connect(self.filter)
        head.addWidget(self.sort)
        v.addLayout(head)
        self.grid = Grid(self.pix)
        self.grid.currentItemChanged.connect(lambda cur, prev: self.pick(cur))
        self.grid.itemDoubleClicked.connect(lambda it: self.apply())
        v.addWidget(self.grid, 1)
        return w

    # ---- 오른쪽 ----------------------------------------------------------
    def _side(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("side")
        fr.setFixedWidth(330)
        outer = QtWidgets.QVBoxLayout(fr)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        sc = QtWidgets.QScrollArea()
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        inner = QtWidgets.QWidget()
        inner.setObjectName("inner")
        inner.setStyleSheet("QWidget#inner{background:%s;}" % C["bg"])
        v = QtWidgets.QVBoxLayout(inner)
        v.setContentsMargins(14, 14, 14, 14)
        v.setSpacing(10)

        # ① 대상
        box = QtWidgets.QFrame()
        box.setObjectName("box")
        bv = QtWidgets.QVBoxLayout(box)
        bv.setContentsMargins(10, 8, 10, 10)
        bv.setSpacing(8)
        r1 = QtWidgets.QHBoxLayout()
        r1.addWidget(label("1. 오브젝트나 그룹을 선택하세요.", bold=True))
        r1.addStretch(1)
        b = QtWidgets.QPushButton("선택")
        b.setCursor(QtCore.Qt.PointingHandCursor)
        b.setToolTip("지금 뷰포트에서 선택한 오브젝트를 대상으로 잡습니다.")
        b.clicked.connect(self.refresh_target)
        r1.addWidget(b)
        bv.addLayout(r1)
        self.targetLbl = QtWidgets.QLabel()
        self.targetLbl.setWordWrap(True)
        bv.addWidget(self.targetLbl)
        r2 = QtWidgets.QHBoxLayout()
        r2.addWidget(label("묶음 기준", muted=True))
        self.groupMode = Segmented(["오브젝트별", "그룹 단위"], disabled=(1,), tips={1: "그룹 단위는 다음 버전에서 열립니다. 지금은 그룹 안 부품이 하나씩 움직입니다."})
        r2.addWidget(self.groupMode)
        r2.addStretch(1)
        bv.addLayout(r2)
        v.addWidget(box)

        # 미리보기
        self.preview = QtWidgets.QLabel()
        self.preview.setFixedHeight(128)
        self.preview.setAlignment(QtCore.Qt.AlignCenter)
        self.preview.setStyleSheet("background:#333;border-radius:3px;")
        v.addWidget(self.preview)

        # ② 이름
        nm = QtWidgets.QHBoxLayout()
        self.pName = label("", bold=True, size=4)
        nm.addWidget(self.pName)
        self.pLen = label("", muted=True)
        nm.addWidget(self.pLen)
        nm.addStretch(1)
        v.addLayout(nm)
        self.pDesc = QtWidgets.QLabel()
        self.pDesc.setWordWrap(True)
        self.pDesc.setStyleSheet("color:#C8C8C8;")
        v.addWidget(self.pDesc)
        self.pMotion = label("", muted=True)
        self.pMotion.setWordWrap(True)
        v.addWidget(self.pMotion)

        # ③ 간단 조절
        v.addSpacing(6)
        v.addWidget(label("3. 간단 조절", bold=True))
        self.kLen = Knob("길이", "짧게", "길게", lambda x: "%df" % x, (30, 600), 240)
        self.kPow = Knob("강도", "은은", "화려", lambda x: "%d %%" % x, (0, 100), 70)
        self.kSpd = Knob("속도감", "차분", "역동", lambda x: ["차분", "보통", "역동"][min(2, x // 34)], (0, 100), 50)
        self.kCam = Knob("카메라 흔들림", "고정", "핸드헬드", lambda x: "%d %%" % x, (0, 100), 0)
        self.kCam.setEnabled(False)
        self.kCam.setToolTip("카메라 자동 연출은 다음 버전에서 열립니다.")
        self.kRnd = Knob("랜덤", "정돈", "자유", lambda x: "%d" % x, (1, 99), 12)
        kv_ = QtWidgets.QVBoxLayout()
        kv_.setSpacing(6)
        for k in (self.kLen, self.kPow, self.kSpd, self.kCam, self.kRnd):
            kv_.addWidget(k)
            k.released.connect(self.live)
        v.addLayout(kv_)
        v.addSpacing(6)
        v.addWidget(label("출력 옵션", bold=True))
        optBox = QtWidgets.QFrame()
        optBox.setObjectName("box")
        g = QtWidgets.QGridLayout(optBox)
        g.setContentsMargins(10, 8, 10, 8)
        g.setHorizontalSpacing(10)
        g.setVerticalSpacing(8)
        g.addWidget(label("포인트 색"), 0, 0)
        sw = QtWidgets.QHBoxLayout()
        for col in (C["lime"], C["yellow"], "#5EA8F0", "#F2F2F2"):
            s = QtWidgets.QLabel()
            s.setFixedSize(18, 18)
            s.setStyleSheet("background:%s;border-radius:2px;" % col)
            sw.addWidget(s)
        sw.addStretch(1)
        g.addLayout(sw, 0, 1)
        g.addWidget(label("출력"), 1, 0)
        self.outSeg = Segmented(["16:9", "9:16", "둘 다"], disabled=(1, 2))
        g.addWidget(self.outSeg, 1, 1, QtCore.Qt.AlignLeft)
        g.addWidget(label("마무리"), 2, 0)
        self.ending = QtWidgets.QComboBox()
        self.ending.addItems(["없음", "로고 등장 (다음 버전)"])
        g.addWidget(self.ending, 2, 1)
        note = label("포인트 색·출력·마무리·카메라·조명 연출은 다음 버전에서 엔진에 연결됩니다. 지금은 오브젝트 움직임만 만듭니다.", muted=True)
        note.setWordWrap(True)
        v.addWidget(optBox)
        v.addWidget(note)
        v.addStretch(1)
        sc.setWidget(inner)
        outer.addWidget(sc, 1)

        foot = QtWidgets.QFrame()
        foot.setObjectName("foot")
        fv = QtWidgets.QVBoxLayout(foot)
        fv.setContentsMargins(14, 10, 14, 10)
        fv.setSpacing(6)
        self.summary = label("", muted=True)
        fv.addWidget(self.summary)
        self.applyBtn = QtWidgets.QPushButton("4. 적용")
        self.applyBtn.setObjectName("apply")
        self.applyBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.applyBtn.clicked.connect(self.apply)
        fv.addWidget(self.applyBtn)
        row = QtWidgets.QHBoxLayout()
        self.undoBtn = QtWidgets.QPushButton("원래대로")
        self.undoBtn.setObjectName("link")
        self.undoBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.undoBtn.setToolTip("방금 적용한 움직임을 지우고 부품을 원래 자리로 돌립니다.")
        self.undoBtn.clicked.connect(self.release)
        self.undoBtn.setEnabled(False)
        row.addWidget(self.undoBtn)
        row.addStretch(1)
        more = QtWidgets.QPushButton("상세 옵션 열기 ›")
        more.setObjectName("link")
        more.setCursor(QtCore.Qt.PointingHandCursor)
        more.clicked.connect(self.open_detail)
        row.addWidget(more)
        fv.addLayout(row)
        outer.addWidget(foot)
        return fr

    # ---- 새 버전 알림 줄 ----------------------------------------------------
    def _notice(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("notice")
        fr.setStyleSheet("QFrame#notice{background:#5A5420;border-top:1px solid %s;}" % C["yellow"])
        h = QtWidgets.QHBoxLayout(fr)
        h.setContentsMargins(12, 6, 8, 6)
        self.noticeLbl = QtWidgets.QLabel()
        self.noticeLbl.setStyleSheet("color:#FFF7B0;")
        h.addWidget(self.noticeLbl, 1)
        go = QtWidgets.QPushButton("지금 설치")
        go.setStyleSheet("QPushButton{background:%s;color:#1E1E1E;border:none;font-weight:bold;padding:4px 14px;}" % C["yellow"])
        go.setCursor(QtCore.Qt.PointingHandCursor)
        go.clicked.connect(self.manual_update)
        h.addWidget(go)
        later = QtWidgets.QPushButton("나중에")
        later.setObjectName("link")
        later.setCursor(QtCore.Qt.PointingHandCursor)
        later.clicked.connect(fr.hide)
        h.addWidget(later)
        fr.hide()
        self.noticeBar = fr
        return fr

    # ---- 상태 줄 ----------------------------------------------------------
    def _status(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("status")
        fr.setFixedHeight(28)
        h = QtWidgets.QHBoxLayout(fr)
        h.setContentsMargins(12, 0, 8, 0)
        self.dot = QtWidgets.QLabel()
        self.dot.setFixedSize(8, 8)
        h.addWidget(self.dot)
        self.statusLbl = label("", muted=True)
        h.addWidget(self.statusLbl, 1)
        self.verLbl = label("v" + VERSION, muted=True)
        h.addWidget(self.verLbl)
        self.updBtn = QtWidgets.QPushButton("업데이트")
        self.updBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.updBtn.setToolTip("새 버전이 있는지 확인하고 설치합니다.")
        self.updBtn.clicked.connect(self.manual_update)
        h.addWidget(self.updBtn)
        lb = QtWidgets.QPushButton("로그 보기")
        lb.setCursor(QtCore.Qt.PointingHandCursor)
        lb.clicked.connect(self.open_log)
        h.addWidget(lb)
        self.say("프리셋을 고르고 4. 적용을 누르세요.")
        return fr

    # ---- 동작 ------------------------------------------------------------
    def say(self, msg, level="info"):
        col = {"info": C["lime"], "warn": C["warn"], "err": C["err"]}[level]
        self.dot.setStyleSheet("background:%s;border-radius:4px;" % col)
        self.statusLbl.setText(msg)
        write_log({"info": "정보", "warn": "경고", "err": "오류"}[level], msg)

    def set_step(self, n):
        for i, (dot, tx) in enumerate(self.stepLabels):
            if i + 1 < n:
                dot.setText("✓")
                dot.setStyleSheet("background:#555;color:%s;border-radius:11px;font-weight:bold;" % C["lime"])
                tx.setStyleSheet("color:%s;" % C["muted"])
            elif i + 1 == n:
                dot.setText(str(i + 1))
                dot.setStyleSheet("background:%s;color:#1E1E1E;border-radius:11px;font-weight:bold;" % C["lime"])
                tx.setStyleSheet("font-weight:bold;")
            else:
                dot.setText(str(i + 1))
                dot.setStyleSheet("border:1px solid #777;color:%s;border-radius:11px;" % C["muted"])
                tx.setStyleSheet("color:%s;" % C["muted"])

    def refresh_target(self):
        info = self.engine.sel_info()
        n = int(info.get("count", "0") or 0)
        if n == 0:
            self.targetLbl.setText("<span style='color:%s'>선택한 오브젝트가 없습니다.</span> 뷰포트에서 오브젝트나 그룹을 고른 뒤 '선택'을 누르세요." % C["warn"])
            self.target_n = 0
        else:
            self.targetLbl.setText("객체 <b>%s</b> · 부품 <b>%d</b>개 &nbsp; 카메라·조명 <span style='color:%s'>그대로</span>" % (info.get("name", ""), n, C["muted"]))
            self.target_n = n
        self.set_step(2 if n else 1)
        self.update_summary()

    def filter(self, *a):
        it = self.catList.currentItem()
        cat = it.data(QtCore.Qt.UserRole) if it else "전체"
        q = self.search.text().strip()
        uses = [u for u, c in self.useChecks.items() if c.isChecked() and u in USES]
        popOnly = self.useChecks["국내·해외 인기만"].isChecked()
        rows = []
        for p in self.presets:
            if cat != "전체" and p["tag"] != cat:
                continue
            if q and q not in p["name"] and q not in p["desc"] and q not in p["tag"]:
                continue
            if uses and not any(p["tag"] in USES[u] for u in uses):
                continue
            if popOnly and not p.get("pop"):
                continue
            rows.append(p)
        s = self.sort.currentIndex()
        if s == 1:
            rows.sort(key=lambda p: p["name"])
        elif s == 2:
            rows.sort(key=lambda p: p["len"])
        elif s == 3:
            rows.sort(key=lambda p: -p["len"])
        keep = self.cur["id"] if self.cur else None
        self.grid.setUpdatesEnabled(False)
        self.grid.blockSignals(True)
        self.grid.clear()
        sel = 0
        for i, p in enumerate(rows):
            item = QtWidgets.QListWidgetItem()
            item.setData(ROLE_P, p)
            item.setToolTip("%s\n%s\n움직임: %s" % (p["name"], p["desc"], p["motion"]))
            self.grid.addItem(item)
            if p["id"] == keep:
                sel = i
        self.grid.blockSignals(False)
        self.grid.scrollToTop()
        self.grid.setUpdatesEnabled(True)
        self.listTitle.setText(("전체" if cat == "전체" else cat) + " 프리셋")
        self.listCount.setText("%d개 · 카드를 고르면 오른쪽에서 바로 조절합니다 · 두 번 누르면 바로 적용" % len(rows))
        if rows:
            self.grid.setCurrentRow(sel)
            self.pick(self.grid.currentItem())

    def pick(self, item):
        if item is None:
            return
        p = item.data(ROLE_P)
        if not p:
            return
        changed = self.cur is None or self.cur["id"] != p["id"]
        self.cur = p
        self.pName.setText("2. " + p["name"])
        self.pLen.setText("%df" % p["len"])
        self.pDesc.setText(p["desc"])
        self.pMotion.setText("움직임: " + p["motion"] + " · 분류: " + p["tag"])
        pm = self.pix.get(p["id"])
        if pm and not pm.isNull():
            self.preview.setPixmap(pm.scaled(302, 128, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation).copy(0, 0, 302, 128))
        if changed:
            self.kLen.set(p["len"])
        self.update_summary()

    def update_summary(self):
        if not self.cur:
            return
        n = getattr(self, "target_n", 0)
        self.summary.setText("부품 %d개 · %df · %s" % (n, self.kLen.value(), self.cur["motion"]))
        self.applyBtn.setEnabled(n > 0 or not IN_MAX)
        self.applyBtn.setToolTip("" if self.applyBtn.isEnabled() else "먼저 뷰포트에서 대상을 선택하세요.")

    def params(self):
        """프리셋 기본값 + 간단 조절 → MAXScript SIMOriParams 인자 문자열"""
        base = {}
        for tok in self.cur["params"].split():
            k, v = tok.split(":")
            base[k] = v
        total = self.kLen.value()
        powr = self.kPow.value() / 100.0
        scale = 0.4 + 1.2 * powr
        for k in ("dist", "rot"):
            if k in base:
                base[k] = "%.1f" % (float(base[k]) * scale)
        if "bnc" in base:
            base["bnc"] = "%.1f" % min(100.0, float(base["bnc"]) * (0.6 + 0.8 * powr))
        spd = self.kSpd.value()
        if spd < 34 and base.get("ez") not in ("3", "4"):
            base["ez"] = "1"
        elif spd > 66 and base.get("ez") not in ("3", "4"):
            base["ez"] = "2"
        # 부품당 길이: 전체 길이의 35% (재조립은 유지 구간 포함)
        dur = max(6, int(total * (0.28 if base.get("mode") == "3" else 0.35)))
        if spd > 66:
            dur = max(6, int(dur * 0.7))
        elif spd < 34:
            dur = int(dur * 1.25)
        base["dur"] = str(dur)
        if base.get("mode") == "3":
            base["holdF"] = str(max(6, int(total * 0.15)))
        base["rseed"] = str(self.kRnd.value())
        try:
            base["startF"] = str(int(rt.animationRange.start.frame)) if IN_MAX else "0"
        except Exception:
            base["startF"] = "0"
        return " ".join("%s:%s" % kv_ for kv_ in base.items()), total

    def apply(self):
        if not self.cur:
            return
        self.refresh_target()
        if IN_MAX and self.target_n == 0 and not self.rig:
            self.say("먼저 뷰포트에서 부품이나 그룹을 선택하세요.", "warn")
            return
        ps, total = self.params()
        t0 = datetime.datetime.now()
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            r = self.engine.apply(ps, total)
        except Exception as e:
            QtWidgets.QApplication.restoreOverrideCursor()
            self.say("적용 중 오류: %s" % e, "err")
            write_log("오류", "프리셋=%s 값=%s" % (self.cur["name"], ps))
            return
        QtWidgets.QApplication.restoreOverrideCursor()
        sec = (datetime.datetime.now() - t0).total_seconds()
        if r.get("rig"):
            self.rig = r["rig"]
            self.undoBtn.setEnabled(True)
            extra = []
            for k, t in (("used", "이미 적용됨"), ("anim", "애니메이션 있어 제외"), ("bad", "특수 컨트롤러 제외")):
                if int(r.get(k, "0") or 0) > 0:
                    extra.append("%s %s" % (t, r[k]))
            msg = "%s 적용 완료 · 부품 %s개 · 끝 %sf · %.1fs" % (self.cur["name"], r.get("count", "?"), r.get("end", "?"), sec)
            if extra:
                msg += " · " + ", ".join(extra)
            self.say(msg, "warn" if extra else "info")
            self.set_step(4)
            write_log("정보", "적용 프리셋=%s 값=%s" % (self.cur["name"], ps))
        else:
            bad = ", ".join("%s %s" % (t, r.get(k)) for k, t in (("used", "이미 적용됨"), ("anim", "애니메이션 있음"), ("bad", "특수 컨트롤러")) if int(r.get(k, "0") or 0) > 0)
            self.say("적용할 부품이 없습니다. " + (bad or "선택을 확인하세요."), "warn")

    def live(self):
        """적용한 뒤 슬라이더를 놓으면 바로 다시 굽는다"""
        self.update_summary()
        if not self.rig or not self.cur:
            return
        ps, total = self.params()
        try:
            r = self.engine.rebake(self.rig, ps, total)
        except Exception as e:
            self.say("다시 적용 중 오류: %s" % e, "err")
            return
        if r.get("mode") == "gone":
            self.rig = None
            self.undoBtn.setEnabled(False)
            self.say("적용했던 묶음이 장면에서 사라졌습니다. 다시 4. 적용을 누르세요.", "warn")
        else:
            self.say("바로 반영 · 부품 %s개 · 끝 %sf" % (r.get("count", "?"), r.get("end", "?")))

    def release(self):
        if not self.rig:
            return
        self.engine.release(self.rig)
        self.say("원래 자리로 되돌렸습니다. " + self.engine.undo_hint())
        self.rig = None
        self.undoBtn.setEnabled(False)
        self.set_step(2)

    def open_detail(self):
        if IN_MAX:
            self.engine.classic()
            self.say("상세 옵션 창을 열었습니다. 묶음 목록에서 방금 적용한 것을 고르면 세부 값을 바꿀 수 있습니다.")

    def open_log(self):
        path = log_dir()
        try:
            os.startfile(path)  # noqa  (Windows)
        except Exception:
            self.say("로그 폴더: " + path)

    # ---- 업데이트 ---------------------------------------------------------
    def auto_update_check(self):
        try:
            r = self.engine.check_update()
        except Exception:
            r = None
        if r and r[0]:
            first = self.update_ver is None or self.update_ver[0] != r[0]
            self.update_ver = r
            self.updBtn.setText("새 버전 v%s 설치" % r[0])
            self.updBtn.setStyleSheet("QPushButton{background:%s;color:#1E1E1E;border:none;font-weight:bold;padding:3px 10px;}" % C["yellow"])
            if first:
                note = " / ".join(l.strip("- ").strip() for l in r[1].splitlines() if l.strip())
                self.noticeLbl.setText("<b>시모리 새 버전 v%s</b> 이 나왔습니다.  %s" % (r[0], note))
                self.noticeBar.show()
                QtWidgets.QApplication.beep()
                write_log("정보", "새 버전 알림 v%s" % r[0])

    def manual_update(self):
        r = self.update_ver
        if not r:
            try:
                r = self.engine.check_update()
            except Exception:
                r = None
            if r is None:
                self.say("업데이트 서버에 연결하지 못했습니다. 인터넷 연결을 확인하세요.", "warn")
                return
            if not r[0]:
                self.say("최신 버전입니다. (v%s)" % VERSION)
                return
        ver, note = r
        q = QtWidgets.QMessageBox.question(self, "SIMOri", "시모리 v%s 을 설치할까요?\n\n%s\n장면에 적용한 키는 그대로 남습니다." % (ver, note))
        if q != QtWidgets.QMessageBox.Yes:
            return
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        ok = self.engine.install_update(ver)
        QtWidgets.QApplication.restoreOverrideCursor()
        if ok:
            QtWidgets.QMessageBox.information(self, "SIMOri", "v%s 을 설치했습니다.\n창을 닫았다가 툴바의 SIMOri 를 다시 누르세요." % ver)
            self.close()
        else:
            self.say("설치하지 못했습니다. 잠시 후 다시 시도하거나 .mzp 로 설치하세요.", "err")


class CatDelegate(QtWidgets.QStyledItemDelegate):
    """분류 이름은 왼쪽, 개수는 오른쪽"""

    def paint(self, p, option, index):
        text = index.data(QtCore.Qt.DisplayRole) or ""
        name, _, n = text.partition("\t")
        on = bool(option.state & QtWidgets.QStyle.State_Selected)
        hover = bool(option.state & QtWidgets.QStyle.State_MouseOver)
        p.save()
        r = option.rect.adjusted(0, 1, 0, -1)
        if on or hover:
            p.setRenderHint(QtGui.QPainter.Antialiasing)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(QtGui.QColor(C["chip"] if on else C["field"]))
            p.drawRoundedRect(QtCore.QRectF(r), 3, 3)
        f = QtGui.QFont(option.font)
        f.setBold(on)
        p.setFont(f)
        p.setPen(QtGui.QColor(C["lime"] if on else C["text"]))
        p.drawText(r.adjusted(10, 0, -10, 0), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, name)
        p.setFont(option.font)
        p.setPen(QtGui.QColor(C["muted"]))
        p.drawText(r.adjusted(10, 0, -10, 0), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, n)
        p.restore()

    def sizeHint(self, option, index):
        return QtCore.QSize(160, 32)


# --------------------------------------------------------------------------
def show():
    import builtins
    old = getattr(builtins, "_simori_win", None)
    if old is not None:
        try:
            old.close()
            old.deleteLater()
        except Exception:
            pass
    parent = None
    if IN_MAX:
        try:
            import qtmax
            parent = qtmax.GetQMaxMainWindow()
        except Exception:
            parent = None
    w = SIMOriWindow(parent)
    w.setAttribute(QtCore.Qt.WA_DeleteOnClose)
    w.show()
    builtins._simori_win = w
    return w


if IN_MAX:
    show()
elif __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    app.setFont(QtGui.QFont("Noto Sans CJK KR", int(__import__("os").environ.get("FS","9"))))
    win = show()
    if len(sys.argv) > 1:  # 화면 캡처
        def grab():
            win.grab().save(sys.argv[1])
            app.quit()
        QtCore.QTimer.singleShot(2600, grab)
    sys.exit(app.exec())
