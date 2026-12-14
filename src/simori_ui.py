# -*- coding: utf-8 -*-
"""SIMOri 시모리 - 화면 (3ds Max 2027 내장 Qt / PySide6)

시안 'A. 프리셋 홈 · Max 기본 느낌' 기준.
  - 프리셋 홈 : 대상 → 프리셋 고르기 → 간단 조절 → 적용
  - 상세 편집 : 스택 · 프레임 타임라인 · 블록 값 · 도구
  - 로그      : 정보/경고/오류 필터, 오류 보고용 복사 (별도 창)
엔진은 SIMOri.ms (MAXScript). 여기서는 SIMOri_py* 함수만 부른다.
Max 밖에서 실행하면 가짜 엔진으로 화면만 띄운다 (화면 확인용).
"""
import os
import json
import math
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
VERSION = "0.7.0"

# Max 기본 회색 테마. 라임은 선택과 적용에만, 노랑은 바뀐 값·알림에만 쓴다.
C = {
    "bg": "#1E1E1E", "panel": "#232323", "field": "#2A2A2A", "chip": "#343434",
    "line": "#404040", "text": "#F2F2F2", "muted": "#A8A8A8", "dim": "#7A7A7A",
    "card": "#272727", "cardOn": "#303030", "lime": "#B5D334", "yellow": "#ECE51C",
    "warn": "#F5A524", "err": "#FF6B6E", "blue": "#5EA8F0", "deep": "#1E1E1E",
    "ui": os.path.join(HERE, "ui").replace("\\", "/"),
}

QSS = """
QWidget#SIMOri {{ background:{bg}; color:{text}; }}
QWidget {{ color:{text}; }}
QLabel[muted="1"] {{ color:{muted}; }}
QFrame#rail {{ background:{panel}; border-right:1px solid {line}; }}
QFrame#side {{ background:{bg}; border-left:1px solid {line}; }}
QFrame#foot {{ background:{bg}; border-top:1px solid {line}; }}
QFrame#status {{ background:{panel}; border-top:1px solid {line}; }}
QFrame#box {{ background:{field}; border-radius:10px; }}
QFrame#pane {{ background:{panel}; border:1px solid {line}; border-radius:10px; }}
QToolButton#railBtn {{ border:none; border-radius:10px; padding:6px 2px; color:{muted}; }}
QToolButton#railBtn:checked {{ background:{chip}; color:{lime}; }}
QToolButton#railBtn:hover:!checked {{ background:{field}; }}
QToolButton#railBtn:disabled {{ color:#777; }}
QLineEdit, QSpinBox, QDoubleSpinBox {{ background:{field}; border:1px solid {line}; border-radius:10px; padding:4px 6px; color:{text}; }}
QPushButton {{ background:#5A5A5A; border:1px solid {line}; border-radius:10px; padding:5px 10px; color:{text}; }}
QPushButton:hover {{ background:#646464; }}
QPushButton:disabled {{ color:{dim}; background:{field}; }}
QPushButton#seg {{ background:transparent; border:none; border-radius:7px; padding:4px 12px; }}
QPushButton#seg:checked {{ background:{lime}; color:#1E1E1E; font-weight:bold; }}
QPushButton#seg:disabled {{ color:{dim}; }}
QPushButton#chip {{ background:{field}; border:1px solid transparent; border-radius:10px; padding:4px 10px; }}
QPushButton#chip:hover {{ background:{chip}; }}
QPushButton#chip:checked {{ background:{chip}; border:1px solid {lime}; color:{lime}; }}
QPushButton#apply {{ background:{lime}; color:#1E1E1E; border:none; font-size:15px; font-weight:bold; min-height:40px; }}
QPushButton#apply:hover {{ background:#C3DE4E; }}
QPushButton#apply:disabled {{ background:#6B7440; color:#2A2A2A; }}
QPushButton#link {{ background:transparent; border:none; color:{text}; padding:4px 6px; }}
QPushButton#link:hover {{ text-decoration:underline; }}
QPushButton#link:disabled {{ color:{dim}; }}
QPushButton#tool {{ text-align:left; padding:8px 10px; background:{field}; border:1px solid {line}; }}
QPushButton#tool:hover {{ background:{chip}; }}
QCheckBox {{ spacing:8px; }}
QComboBox {{ background:{field}; border:1px solid {line}; border-radius:10px; padding:3px 8px; min-height:20px; }}
QComboBox QAbstractItemView {{ background:{field}; selection-background-color:{chip}; selection-color:{lime}; }}
QSlider::groove:horizontal {{ height:4px; background:#353535; border-radius:7px; }}
QSlider::sub-page:horizontal {{ background:{lime}; border-radius:7px; }}
QSlider::sub-page:horizontal:disabled {{ background:#6A6A6A; }}
QSlider::handle:horizontal {{ background:#E6E6E6; width:14px; height:14px; margin:-6px 0; border-radius:7px; }}
QScrollArea {{ border:none; background:transparent; }}
QScrollBar:vertical {{ background:{bg}; width:10px; margin:0; border:none; }}
QScrollBar:horizontal {{ background:{bg}; height:10px; margin:0; border:none; }}
QScrollBar::handle:vertical {{ background:#666; border-radius:5px; min-height:30px; }}
QScrollBar::handle:horizontal {{ background:#666; border-radius:5px; min-width:30px; }}
QScrollBar::handle:hover {{ background:#7A7A7A; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background:{bg}; border:none; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width:0; height:0; border:none; background:none; }}
QScrollBar::up-arrow, QScrollBar::down-arrow, QScrollBar::left-arrow, QScrollBar::right-arrow {{ background:none; }}
QTreeWidget, QTableWidget {{ background:{bg}; border:none; outline:0; alternate-background-color:#474747; }}
QTreeWidget::item {{ height:28px; }}
QTreeWidget::item:selected, QTableWidget::item:selected {{ background:{chip}; color:{text}; }}
QHeaderView::section {{ background:{panel}; color:{muted}; border:none; border-bottom:1px solid {line}; padding:6px 8px; }}
QToolTip {{ background:{field}; color:{text}; border:1px solid {line}; border-radius:6px; padding:4px 6px; }}
QFrame#header {{ background:{field}; border-bottom:1px solid {lime}; }}
QComboBox {{ padding:4px 28px 4px 10px; }}
QComboBox:hover {{ border:1px solid #5E5E5E; }}
QComboBox::drop-down {{ border:none; width:24px; }}
QComboBox::down-arrow {{ image:url({ui}/arrow_down.png); width:10px; height:6px; }}
QComboBox QAbstractItemView {{ border:1px solid {line}; border-radius:8px; padding:4px; outline:0; }}
QSpinBox, QDoubleSpinBox {{ padding-right:22px; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-origin:border; subcontrol-position:top right; width:20px; border:none; background:transparent; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-origin:border; subcontrol-position:bottom right; width:20px; border:none; background:transparent; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image:url({ui}/arrow_up.png); width:9px; height:5px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image:url({ui}/arrow_down.png); width:9px; height:5px; }}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{ border:1px solid {lime}; }}
QCheckBox::indicator {{ width:16px; height:16px; border:1.5px solid #6A6A6A; border-radius:5px; background:{field}; }}
QCheckBox::indicator:hover {{ border:1.5px solid {muted}; }}
QCheckBox::indicator:checked {{ background:{lime}; border:1.5px solid {lime}; image:url({ui}/check.png); }}
QCheckBox::indicator:disabled {{ border:1.5px solid #4A4A4A; }}
QCheckBox::indicator:checked:disabled {{ background:#6B7440; border:1.5px solid #6B7440; }}
QCheckBox:disabled {{ color:{dim}; }}
QMenu {{ background:{field}; border:1px solid {line}; border-radius:10px; padding:5px; }}
QMenu::item {{ padding:6px 18px; border-radius:6px; }}
QMenu::item:selected {{ background:{chip}; color:{lime}; }}
QMessageBox {{ background:{bg}; }}
QMessageBox QPushButton {{ min-width:72px; }}
QSlider::groove:horizontal {{ height:6px; background:{chip}; border-radius:3px; }}
QSlider::sub-page:horizontal {{ background:{lime}; border-radius:3px; }}
QSlider::handle:horizontal {{ background:#F2F2F2; width:14px; height:14px; margin:-4px 0; border-radius:7px; }}
""".format(**C)

CATS = ["제품 광고", "옥외·SNS", "모션·영상", "질감·감성", "건축·공간", "기술·설명"]
USES = {  # 용도 → 해당 분류
    "상세페이지": {"제품 광고", "질감·감성", "기술·설명"},
    "SNS 세로": {"옥외·SNS", "질감·감성"},
    "옥외 전광판": {"옥외·SNS"},
    "유튜브·TV": {"모션·영상", "제품 광고", "건축·공간"},
}
NEXT = "다음 버전에서 열립니다."

# 엔진 값 이름과 선택지 (SIMOri.ms 의 SIMOriParams 와 같은 순서)
MODES = ["분해", "조립", "분해 후 재조립", "등장", "퇴장"]
MOVES = ["중심에서 사방으로", "X축으로 펼치기", "Y축으로 펼치기", "Z축으로 펼치기", "오른쪽(+X)", "왼쪽(-X)", "뒤(+Y)", "앞(-Y)", "위(+Z)", "아래(-Z)", "랜덤 방향", "이동 없음"]
EASES = ["부드럽게", "빠르게 나와 천천히", "튕김", "살짝 넘쳤다 돌아옴", "일정한 속도"]
ORDERS = ["아래 → 위", "위 → 아래", "왼쪽 → 오른쪽", "오른쪽 → 왼쪽", "앞 → 뒤", "뒤 → 앞", "안 → 밖", "밖 → 안", "이름순", "랜덤"]
DEFAULTS = {"mode": 1, "mv": 4, "dist": 100.0, "rot": 0.0, "rotAx": 3, "sc": 100.0, "hideOn": 0, "ord": 1, "tie": 1,
            "startF": 0, "dur": 30, "stag": 3, "holdF": 30, "ez": 1, "bnc": 50.0, "rseed": 1}
FLOATS = {"dist", "rot", "sc", "bnc"}


def parse_params(s):
    d = dict(DEFAULTS)
    for tok in str(s).split():
        if ":" in tok:
            k, v = tok.split(":", 1)
            if k in d:
                try:
                    d[k] = float(v) if k in FLOATS else int(round(float(v)))
                except ValueError:
                    pass
    return d


def pack_params(d):
    return " ".join("%s:%s" % (k, ("%.3f" % d[k]) if k in FLOATS else int(d[k])) for k in DEFAULTS)


def ease(kind, x, b):
    """SIMOri.ms 의 SIMOri_ease 와 같은 식"""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    if kind == 1:
        return x * x * (3 - 2 * x)
    if kind == 2:
        return 1 - (1 - x) ** 3
    if kind == 3:
        return 1 - math.exp(-(9 - 6 * b) * x) * math.cos(math.radians(720 * x)) * (1 - x)
    if kind == 4:
        c = 3.4 * b
        q = x - 1
        return 1 + (c + 1) * q ** 3 + c * q * q
    return x


def end_frame(d, n):
    if d["mode"] == 3:
        return d["startF"] + 2 * ((max(1, n) - 1) * d["stag"] + d["dur"]) + d["holdF"]
    return d["startF"] + (max(1, n) - 1) * d["stag"] + d["dur"]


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
        self.error = ""
        self._fake = {}
        self._t = 0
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

    def sel_list(self):
        """지금 뷰포트 선택 → [(이름, 핸들, 'g'|'o', 부품 수)]"""
        if not self.ok:
            return [("Car_A", "101", "g", 24), ("Logo_SID", "102", "o", 1)]
        out = []
        for part in str(rt.SIMOri_pySelList()).split(";"):
            p = part.split("|")
            if len(p) == 4:
                out.append((p[0], p[1], p[2], int(p[3] or 0)))
        return out

    def select_handles(self, handles):
        if not self.ok:
            return 38
        return int(str(rt.SIMOri_pySelectHandles(",".join(handles))) or 0)

    def alive(self, handles):
        if not self.ok:
            return list(handles)
        s = str(rt.SIMOri_pyAlive(",".join(handles)))
        return [h for h in s.split(",") if h]

    def apply(self, params, total):
        if not self.ok:
            self._fake["SIMOri_001"] = params
            return {"mode": "new", "rig": "SIMOri_001", "count": "38", "end": str(total)}
        return kv(rt.SIMOri_pyApply(params, total))

    def rebake(self, rig, params, total):
        if not self.ok:
            self._fake[rig] = params
            return {"mode": "rebake", "rig": rig, "count": "38", "end": str(end_frame(parse_params(params), 38))}
        return kv(rt.SIMOri_pyRebake(rig, params, total))

    def release(self, rig):
        if self.ok:
            rt.SIMOri_pyRelease(rig)
        self._fake.pop(rig, None)

    def detach(self, rig):
        if self.ok:
            rt.SIMOri_pyDetach(rig)
        self._fake.pop(rig, None)

    def rigs(self):
        """[(이름, 부품 수)]"""
        if not self.ok:
            return [(k, 38) for k in self._fake]
        out = []
        for part in str(rt.SIMOri_pyRigs()).split(";"):
            if "," in part:
                n, c = part.rsplit(",", 1)
                out.append((n, int(c or 0)))
        return out

    def rig_params(self, rig):
        if not self.ok:
            return parse_params(self._fake.get(rig, ""))
        return parse_params(rt.SIMOri_pyParams(rig))

    def select_parts(self, rig):
        if self.ok:
            rt.SIMOri_pySelectParts(rig)

    def time(self):
        if not self.ok:
            return {"s": 0, "e": 240, "t": self._t}
        d = kv(rt.SIMOri_pyTime())
        return {k: int(d.get(k, 0)) for k in ("s", "e", "t")}

    def set_time(self, f):
        self._t = f
        if self.ok:
            rt.SIMOri_pySetTime(int(f))

    def extend(self, f):
        if self.ok:
            rt.SIMOri_pyExtend(int(f))

    def check_update(self):
        if not self.ok:
            fake = os.environ.get("SIMORI_FAKE_UPDATE")
            return (fake, "- 예시 안내") if fake else ("", "")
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

    def env(self):
        if not self.ok:
            return "화면 확인 모드"
        try:
            r = str(rt.execute("try (renderers.current as string) catch \"\""))
        except Exception:
            r = ""
        return "3ds Max 2027 · 렌더러 %s" % r


# --------------------------------------------------------------------------
# 로그  (파일: 사용자 scripts\SIMOri\logs\simori_YYYYMMDD.log, 30일 보관)
# 한 줄: 시각<TAB>종류<TAB>분류<TAB>내용
# --------------------------------------------------------------------------
LEVELS = ("정보", "경고", "오류")


class Bus(QtCore.QObject):
    logged = QtCore.Signal()
    _i = None

    @classmethod
    def inst(cls):
        if cls._i is None:
            cls._i = Bus()
        return cls._i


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


def log_path(day=None):
    day = day or datetime.date.today()
    return os.path.join(log_dir(), "simori_%s.log" % day.strftime("%Y%m%d"))


def write_log(level, cat, msg):
    now = datetime.datetime.now()
    try:
        with open(log_path(), "a", encoding="utf-8") as f:
            f.write("%s\t%s\t%s\t%s\n" % (now.strftime("%H:%M:%S"), level, cat, str(msg).replace("\n", " ")))
    except Exception:
        pass
    Bus.inst().logged.emit()


def read_log(day=None):
    rows = []
    try:
        with open(log_path(day), encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                p = line.split("\t")
                if len(p) >= 4:
                    rows.append((p[0], p[1], p[2], "\t".join(p[3:])))
                elif line.strip():  # 예전 형식: 시각 [종류] 내용
                    t, _, rest = line.partition(" ")
                    lv = rest[1:3] if rest.startswith("[") else "정보"
                    rows.append((t, lv if lv in LEVELS else "정보", "", rest[5:] if rest.startswith("[") else rest))
    except Exception:
        pass
    return rows


def clean_logs(days=30):
    cut = datetime.date.today() - datetime.timedelta(days=days)
    try:
        for fn in os.listdir(log_dir()):
            if fn.startswith("simori_") and fn.endswith(".log"):
                try:
                    d = datetime.datetime.strptime(fn[7:15], "%Y%m%d").date()
                except ValueError:
                    continue
                if d < cut:
                    os.remove(os.path.join(log_dir(), fn))
    except Exception:
        pass


def open_folder(path):
    try:
        os.startfile(path)  # noqa  (Windows)
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------
# 즐겨찾기
# --------------------------------------------------------------------------
def fav_path():
    base = os.path.join(str(rt.getDir(rt.Name("userScripts"))), "SIMOri") if IN_MAX else (HERE or ".")
    return os.path.join(base, "favorites.json")


def load_favs():
    try:
        return set(json.load(open(fav_path(), encoding="utf-8")))
    except Exception:
        return set()


def save_favs(s):
    try:
        json.dump(sorted(s), open(fav_path(), "w", encoding="utf-8"))
    except Exception:
        pass


# --------------------------------------------------------------------------
# 작은 부품들
# --------------------------------------------------------------------------
def label(text, muted=False, bold=False, size=None, color=None):
    l = QtWidgets.QLabel(text)
    if muted:
        l.setProperty("muted", "1")
    f = l.font()
    if bold:
        f.setBold(True)
    if size:
        f.setPointSizeF(f.pointSizeF() + size)
    l.setFont(f)
    if color:
        l.setStyleSheet("color:%s;" % color)
    return l


def dot(color, size=8):
    d = QtWidgets.QLabel()
    d.setFixedSize(size, size)
    d.setStyleSheet("background:%s;border-radius:%dpx;" % (color, size // 2))
    return d


def vline(h=18):
    ln = QtWidgets.QFrame()
    ln.setFixedSize(1, h)
    ln.setStyleSheet("background:#5A5A5A;")
    return ln


def line_icon(kind):
    """왼쪽 메뉴용 선 아이콘 (기본 회색, 선택되면 라임)"""
    icon = QtGui.QIcon()
    for state, col in ((QtGui.QIcon.Off, C["muted"]), (QtGui.QIcon.On, C["lime"])):
        for mode, c2 in ((QtGui.QIcon.Normal, col), (QtGui.QIcon.Disabled, "#5A5A5A")):
            pm = QtGui.QPixmap(48, 48)
            pm.fill(QtCore.Qt.transparent)
            p = QtGui.QPainter(pm)
            p.setRenderHint(QtGui.QPainter.Antialiasing)
            pen = QtGui.QPen(QtGui.QColor(c2), 3.2)
            pen.setCapStyle(QtCore.Qt.RoundCap)
            pen.setJoinStyle(QtCore.Qt.RoundJoin)
            p.setPen(pen)
            if kind == "grid":
                for x, y in ((8, 8), (26, 8), (8, 26), (26, 26)):
                    p.drawRoundedRect(QtCore.QRectF(x, y, 14, 14), 3, 3)
            elif kind == "sliders":
                for y, k in ((12, 16), (24, 30), (36, 20)):
                    p.drawLine(8, y, 40, y)
                    p.setBrush(QtGui.QColor(C["bg"]))
                    p.drawEllipse(QtCore.QPointF(k, y), 4, 4)
                    p.setBrush(QtCore.Qt.NoBrush)
            elif kind == "scene":
                # 조명 스탠드 + 빛
                p.drawLine(24, 22, 24, 40)
                p.drawLine(16, 40, 32, 40)
                path = QtGui.QPainterPath()
                path.moveTo(14, 8)
                path.lineTo(34, 8)
                path.lineTo(30, 20)
                path.lineTo(18, 20)
                path.closeSubpath()
                p.drawPath(path)
                p.drawLine(10, 26, 6, 30)
                p.drawLine(38, 26, 42, 30)
            elif kind == "star":
                path = QtGui.QPainterPath()
                for i in range(10):
                    r = 16 if i % 2 == 0 else 7
                    a = math.radians(-90 + i * 36)
                    pt = QtCore.QPointF(24 + r * math.cos(a), 25 + r * math.sin(a))
                    path.moveTo(pt) if i == 0 else path.lineTo(pt)
                path.closeSubpath()
                p.drawPath(path)
            elif kind == "gear":
                p.drawEllipse(QtCore.QPointF(24, 24), 6, 6)
                for i in range(8):
                    a = math.radians(i * 45)
                    p.drawLine(QtCore.QPointF(24 + 11 * math.cos(a), 24 + 11 * math.sin(a)), QtCore.QPointF(24 + 16 * math.cos(a), 24 + 16 * math.sin(a)))
                p.drawEllipse(QtCore.QPointF(24, 24), 11, 11)
            p.end()
            icon.addPixmap(pm, mode, state)
    return icon



class Segmented(QtWidgets.QFrame):
    changed = QtCore.Signal(int)

    def __init__(self, items, disabled=(), tips=None):
        super().__init__()
        self.setObjectName("seggrp")
        self.setStyleSheet("QFrame#seggrp{background:%s;border-radius:10px;}" % C["deep"])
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
                b.setToolTip((tips or {}).get(i, NEXT))
            self.group.addButton(b, i)
            lay.addWidget(b)
        self.group.button(0).setChecked(True)
        self.group.idClicked.connect(self.changed.emit)


def chip(text, checkable=True, tip=None):
    b = QtWidgets.QPushButton(text)
    b.setObjectName("chip")
    b.setCheckable(checkable)
    b.setCursor(QtCore.Qt.PointingHandCursor)
    if tip:
        b.setToolTip(tip)
    return b


class Knob(QtWidgets.QFrame):
    """한 조절 = 한 칸. 윗줄: 이름 · 값,  아랫줄: 낮은 쪽 ─ 슬라이더 ─ 높은 쪽"""
    released = QtCore.Signal()

    def __init__(self, name, lo, hi, fmt, rng=(0, 100), val=50):
        super().__init__()
        self.fmt = fmt
        self.setObjectName("knob")
        self.setStyleSheet("QFrame#knob{background:%s;border-radius:10px;}" % C["field"])
        v = QtWidgets.QVBoxLayout(self)
        v.setContentsMargins(10, 7, 10, 8)
        v.setSpacing(4)
        top = QtWidgets.QHBoxLayout()
        top.addWidget(label(name, bold=True))
        top.addStretch(1)
        self.val = QtWidgets.QLabel()
        self.val.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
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
        self._on = True
        self._show(self.s.value())

    def setEnabled(self, on):
        super().setEnabled(on)
        self._on = on
        self._show(self.s.value())

    def _show(self, x):
        self.val.setText(self.fmt(x))
        self.val.setStyleSheet("color:%s;font-weight:bold;" % (C["lime"] if self._on else C["dim"]))

    def value(self):
        return self.s.value()

    def set(self, x):
        self.s.blockSignals(True)
        self.s.setValue(x)
        self.s.blockSignals(False)
        self._show(self.s.value())


# --------------------------------------------------------------------------
# 프리셋 카드 (그리드)
# --------------------------------------------------------------------------
ROLE_P = QtCore.Qt.UserRole + 1
GAP = 10  # 카드 사이 간격


class CardDelegate(QtWidgets.QStyledItemDelegate):
    def __init__(self, view, pix, favs):
        super().__init__(view)
        self.view = view
        self.pix = pix
        self.favs = favs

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
        p.drawRoundedRect(QtCore.QRectF(r).adjusted(1, 1, -1, -1), 12, 12)

        img = QtCore.QRect(r.left() + 5, r.top() + 5, r.width() - 10, int((r.width() - 10) * 0.42))
        pm = self.pix.get(pr["id"])
        if pm and not pm.isNull():
            scaled = pm.scaled(img.size(), QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
            sx = (scaled.width() - img.width()) // 2
            sy = (scaled.height() - img.height()) // 2
            path = QtGui.QPainterPath()
            path.addRoundedRect(QtCore.QRectF(img), 9, 9)
            p.setClipPath(path)
            p.drawPixmap(img, scaled, QtCore.QRect(sx, sy, img.width(), img.height()))
            p.setClipping(False)
        else:
            p.fillRect(img, QtGui.QColor("#333"))

        fs = QtGui.QFont(option.font)
        fms = QtGui.QFontMetrics(fs)
        p.setFont(fs)
        # 사진 위: 분류(왼쪽 위), 인기(오른쪽 위)
        tag = QtCore.QRectF(img.left() + 4, img.top() + 4, fms.horizontalAdvance(pr["tag"]) + 10, fms.height() + 2)
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor(0, 0, 0, 140))
        p.drawRoundedRect(tag, 5, 5)
        p.setPen(QtGui.QColor("#EDEDED"))
        p.drawText(tag, QtCore.Qt.AlignCenter, pr["tag"])
        if pr.get("pop"):
            t = pr["pop"] + " 인기"
            w = fms.horizontalAdvance(t) + 10
            b = QtCore.QRectF(img.right() - 4 - w, img.top() + 4, w, fms.height() + 2)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(QtGui.QColor(0, 0, 0, 150))
            p.drawRoundedRect(b, 5, 5)
            p.setPen(QtGui.QColor(C["yellow"] if pr["pop"] == "국내" else C["blue"]))
            p.drawText(b, QtCore.Qt.AlignCenter, t)
        if pr["id"] in self.favs:
            p.setPen(QtGui.QColor(C["yellow"]))
            p.drawText(QtCore.QRectF(img.left() + 6, img.bottom() - fms.height() - 4, 20, fms.height()), QtCore.Qt.AlignLeft, "★")
        if on:
            c = QtCore.QRectF(img.right() - 26, img.bottom() - 26, 22, 22)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(QtGui.QColor(C["lime"]))
            p.drawEllipse(c)
            p.setPen(QtGui.QPen(QtGui.QColor("#1E1E1E"), 2.2))
            p.drawPolyline([QtCore.QPointF(c.left() + 6, c.center().y()), QtCore.QPointF(c.left() + 10, c.bottom() - 7), QtCore.QPointF(c.right() - 5, c.top() + 7)])

        # 아래 줄: 이름 · 길이
        fn = QtGui.QFont(option.font)
        fn.setBold(True)
        fmn = QtGui.QFontMetrics(fn)
        lenTxt = "%df" % pr["len"]
        lw = fms.horizontalAdvance(lenTxt)
        y = img.bottom() + 7
        nameRect = QtCore.QRect(r.left() + 8, y, r.width() - 22 - lw, fmn.height())
        p.setFont(fn)
        p.setPen(QtGui.QColor(C["text"]))
        p.drawText(nameRect, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, fmn.elidedText(pr["name"], QtCore.Qt.ElideRight, nameRect.width()))
        p.setFont(fs)
        p.setPen(QtGui.QColor(C["muted"]))
        p.drawText(QtCore.QRect(r.right() - 8 - lw, y, lw, fmn.height()), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, lenTxt)
        p.restore()


class Grid(QtWidgets.QListWidget):
    COLS = 4

    def __init__(self, pix, favs):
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
        self.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.setStyleSheet("QListWidget{background:transparent;outline:0;} QListWidget::item{background:transparent;}")
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.setItemDelegate(CardDelegate(self, pix, favs))
        self._last = None

    def resizeEvent(self, e):
        self.relayout()
        super().resizeEvent(e)

    def relayout(self):
        w = self.viewport().width() - 2
        cw = max(170, w // self.COLS)
        fn = QtGui.QFont(self.font())
        fn.setBold(True)
        h_name = QtGui.QFontMetrics(fn).height()
        img_h = int((cw - GAP - 10) * 0.42)
        size = QtCore.QSize(cw, 5 + img_h + 7 + h_name + 9 + GAP)
        if size != self._last:
            self._last = size
            self.setGridSize(size)



class TargetBox(QtWidgets.QFrame):
    """1. 대상 고르기
    윗줄: 제목 · 지금 뷰포트에서 고른 것(실시간) · [선택하기] · 전체 선택 취소
    아랫줄: 넣은 대상 칩 (이름 누르면 뷰포트에서 선택, ✕ 누르면 빼기)"""
    changed = QtCore.Signal()

    def __init__(self, win, title):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.items = []   # [(이름, 핸들, 종류, 부품 수)]
        self.setObjectName("box")
        v = QtWidgets.QVBoxLayout(self)
        v.setContentsMargins(10, 7, 8, 8)
        v.setSpacing(6)
        top = QtWidgets.QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(label(title, bold=True))
        self.live = QtWidgets.QLabel()
        self.live.setStyleSheet("color:%s;" % C["muted"])
        top.addWidget(self.live, 1)
        self.addBtn = QtWidgets.QPushButton("선택하기")
        self.addBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.addBtn.setToolTip("지금 뷰포트에서 고른 오브젝트나 그룹을 대상에 넣습니다. 여러 번 누르면 계속 더해집니다.")
        self.addBtn.setStyleSheet("QPushButton{background:%s;color:#1E1E1E;border:none;font-weight:bold;padding:5px 14px;} QPushButton:disabled{background:#6B7440;color:#2A2A2A;}" % C["lime"])
        self.addBtn.clicked.connect(self.add_current)
        top.addWidget(self.addBtn)
        self.clearBtn = QtWidgets.QPushButton("전체 선택 취소")
        self.clearBtn.setObjectName("link")
        self.clearBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.clearBtn.clicked.connect(self.clear)
        top.addWidget(self.clearBtn)
        v.addLayout(top)
        self.chipRow = QtWidgets.QHBoxLayout()
        self.chipRow.setSpacing(6)
        v.addLayout(self.chipRow)
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.last_sel = None
        self.rebuild()

    def showEvent(self, e):
        super().showEvent(e)
        self.poll()
        self.timer.start(700)

    def hideEvent(self, e):
        super().hideEvent(e)
        self.timer.stop()

    @staticmethod
    def describe(it):
        name, h, kind, n = it
        return ("그룹 %s · 부품 %d" % (name, n)) if kind == "g" else name

    def poll(self):
        try:
            sel = self.engine.sel_list() if self.engine.ok else (self.last_sel or self.engine.sel_list())
        except Exception:
            sel = []
        self.last_sel = sel
        have = {it[1] for it in self.items}
        new = [x for x in sel if x[1] not in have]
        if not sel:
            self.live.setText("뷰포트에서 오브젝트나 그룹을 고르세요")
        else:
            names = ", ".join(self.describe(x) for x in sel[:3]) + (" 외 %d개" % (len(sel) - 3) if len(sel) > 3 else "")
            self.live.setText("지금 고른 것: <span style='color:%s'>%s</span>%s" % (C["text"], names, "" if new else " · 이미 넣음"))
        self.addBtn.setEnabled(bool(new))

    def add_current(self):
        sel = self.engine.sel_list()
        have = {it[1] for it in self.items}
        new = [x for x in sel if x[1] not in have]
        if not new:
            self.win.say("새로 넣을 것이 없습니다. 뷰포트에서 다른 오브젝트나 그룹을 고르세요.", log=False)
            return
        self.items += new
        self.rebuild()
        names = ", ".join(("%s 그룹" % x[0]) if x[2] == "g" else ("%s 오브젝트" % x[0]) for x in new)
        n = sum(x[3] for x in new)
        self.win.say("%s 이(가) 선택되었습니다 (부품 %d개). 대상 %d개 · 부품 %d개" % (names, n, len(self.items), self.count()), "정보", "대상")
        self.changed.emit()
        self.poll()

    def remove(self, h):
        it = next((x for x in self.items if x[1] == h), None)
        self.items = [x for x in self.items if x[1] != h]
        self.rebuild()
        if it:
            self.win.say("%s 을(를) 대상에서 뺐습니다." % it[0], log=False)
        self.changed.emit()
        self.poll()

    def clear(self):
        if not self.items:
            return
        self.items = []
        self.rebuild()
        self.win.say("대상을 모두 비웠습니다.", log=False)
        self.changed.emit()
        self.poll()

    def focus(self, h):
        self.engine.select_handles([h])

    def count(self):
        return sum(x[3] for x in self.items)

    def handles(self):
        alive = set(self.engine.alive([x[1] for x in self.items]))
        gone = [x for x in self.items if x[1] not in alive]
        if gone:
            self.items = [x for x in self.items if x[1] in alive]
            self.rebuild()
            self.win.say("장면에서 사라진 대상을 뺐습니다: " + ", ".join(x[0] for x in gone), "경고", "대상")
        return [x[1] for x in self.items]

    def rebuild(self):
        while self.chipRow.count():
            w = self.chipRow.takeAt(0).widget()
            if w:
                w.deleteLater()
        if not self.items:
            l = label("아직 넣은 대상이 없습니다 — 뷰포트에서 고르고 '선택하기'를 누르세요.", muted=True)
            self.chipRow.addWidget(l)
        for it in self.items:
            name, h, kind, n = it
            fr = QtWidgets.QFrame()
            fr.setObjectName("tchip")
            fr.setStyleSheet("QFrame#tchip{background:%s;border:1px solid %s;border-radius:10px;}" % (C["chip"], C["lime"]))
            hl = QtWidgets.QHBoxLayout(fr)
            hl.setContentsMargins(8, 1, 2, 1)
            hl.setSpacing(2)
            nb = QtWidgets.QPushButton(("▣ " if kind == "g" else "● ") + name + ("  %d" % n if kind == "g" else ""))
            nb.setObjectName("link")
            nb.setStyleSheet("QPushButton#link{color:%s;padding:2px 2px;}" % C["text"])
            nb.setCursor(QtCore.Qt.PointingHandCursor)
            nb.setToolTip(("그룹 · 부품 %d개" % n if kind == "g" else "오브젝트") + "\n누르면 뷰포트에서 선택합니다.")
            nb.clicked.connect(lambda _=False, h=h: self.focus(h))
            xb = QtWidgets.QPushButton("✕")
            xb.setObjectName("link")
            xb.setStyleSheet("QPushButton#link{color:%s;padding:2px 6px;} QPushButton#link:hover{color:%s;}" % (C["muted"], C["err"]))
            xb.setCursor(QtCore.Qt.PointingHandCursor)
            xb.setToolTip("대상에서 빼기")
            xb.clicked.connect(lambda _=False, h=h: self.remove(h))
            hl.addWidget(nb)
            hl.addWidget(xb)
            self.chipRow.addWidget(fr)
        self.chipRow.addStretch(1)
        if self.items:
            t = label("합계 %d개 · 부품 %d" % (len(self.items), self.count()), muted=True)
            self.chipRow.addWidget(t)
        self.clearBtn.setEnabled(bool(self.items))


# --------------------------------------------------------------------------
# 1) 프리셋 홈
# --------------------------------------------------------------------------
class HomePage(QtWidgets.QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.presets = win.presets
        self.pix = win.pix
        self.favs = load_favs()
        self.cur = None
        h = QtWidgets.QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        h.addWidget(self._main(), 1)
        h.addWidget(self._side())

    # ---- 가운데 ----------------------------------------------------------
    def _main(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        v.setContentsMargins(14, 12, 8, 0)
        v.setSpacing(9)

        # 1. 대상
        self.target = TargetBox(self.win, "1. 오브젝트나 그룹을 선택하세요.")
        self.target.changed.connect(self.update_summary)
        v.addWidget(self.target)

        # 2. 프리셋 줄
        r2 = QtWidgets.QHBoxLayout()
        r2.setSpacing(10)
        r2.addWidget(label("2. 프리셋", muted=True))
        self.motions = self.make_motions()
        self.kind = Segmented(["풀프리셋 %d" % len(self.presets), "모션 %d" % len(self.motions), "씬스틸러 %d ›" % len(SCENES)])
        self.kind.group.button(1).setToolTip("움직임 하나만 골라 쓰는 기본 모션입니다.")
        self.kind.group.button(2).setToolTip("V-Ray 씬(스튜디오·공장·야외·제품·건축 뷰)은 씬스틸러에서 만듭니다.")
        self.kind.changed.connect(self.kind_changed)
        r2.addWidget(self.kind)
        r2.addStretch(1)
        self.search = QtWidgets.QLineEdit()
        self.search.setPlaceholderText("프리셋 찾기")
        self.search.setClearButtonEnabled(True)
        self.search.setFixedWidth(230)
        self.search.textChanged.connect(self.filter)
        r2.addWidget(self.search)
        v.addLayout(r2)

        # 분류 칩
        r3 = QtWidgets.QHBoxLayout()
        r3.setSpacing(6)
        self.catGroup = QtWidgets.QButtonGroup(self)
        self.catGroup.setExclusive(True)
        for i, name in enumerate(["전체"] + CATS + ["★ 즐겨찾기"]):
            if name == "전체":
                n = len(self.presets)
            elif name.startswith("★"):
                n = None
            else:
                n = sum(1 for p in self.presets if p["tag"] == name)
            c = chip(name if n is None else "%s %d" % (name, n))
            c.setProperty("cat", name)
            self.catGroup.addButton(c, i)
            r3.addWidget(c)
            if i == 0:
                c.setChecked(True)
        self.catGroup.idClicked.connect(self.filter)
        self.favChip = self.catGroup.buttons()[-1]
        self.favChip.setToolTip("카드를 오른쪽 클릭하면 즐겨찾기에 넣고 뺄 수 있습니다.")
        if self.favs:
            self.favChip.setText("★ 즐겨찾기 %d" % len(self.favs))
        r3.addStretch(1)
        v.addLayout(r3)

        # 용도 · 인기 · 정렬
        r4 = QtWidgets.QHBoxLayout()
        r4.setSpacing(6)
        r4.addWidget(label("용도", muted=True))
        self.useGroup = QtWidgets.QButtonGroup(self)
        for i, name in enumerate(["전체"] + list(USES)):
            c = chip(name)
            self.useGroup.addButton(c, i)
            r4.addWidget(c)
            if i == 0:
                c.setChecked(True)
        self.useGroup.idClicked.connect(self.filter)
        r4.addSpacing(4)
        r4.addWidget(vline())
        r4.addSpacing(4)
        self.popDom = chip("국내 인기")
        self.popDom.setStyleSheet("QPushButton#chip{color:%s;} QPushButton#chip:checked{border:1px solid %s;color:%s;}" % (C["yellow"], C["yellow"], C["yellow"]))
        self.popInt = chip("해외 인기")
        self.popInt.setStyleSheet("QPushButton#chip{color:%s;} QPushButton#chip:checked{border:1px solid %s;color:%s;}" % (C["blue"], C["blue"], C["blue"]))
        for c in (self.popDom, self.popInt):
            c.toggled.connect(self.filter)
            r4.addWidget(c)
        r4.addStretch(1)
        r4.addWidget(label("정렬", muted=True))
        self.sort = QtWidgets.QComboBox()
        self.sort.addItems(["기본 순서", "이름순", "짧은 순", "긴 순"])
        self.sort.currentIndexChanged.connect(self.filter)
        r4.addWidget(self.sort)
        v.addLayout(r4)

        self.grid = Grid(self.pix, self.favs)
        self.grid.currentItemChanged.connect(lambda cur, prev: self.pick(cur))
        self.grid.itemDoubleClicked.connect(lambda it: self.apply())
        self.grid.customContextMenuRequested.connect(self.card_menu)
        v.addWidget(self.grid, 1)
        return w

    def make_motions(self):
        """풀프리셋의 움직임 종류마다 하나씩 → 기본 모션 목록"""
        out, seen = [], set()
        for p in self.presets:
            if p["motion"] in seen:
                continue
            seen.add(p["motion"])
            m = dict(p)
            m["id"] = 1000 + len(out) + 1
            m["name"] = p["motion"]
            m["tag"] = "모션"
            m["pop"] = ""
            m["len"] = 120
            m["desc"] = "움직임만 쓰는 기본 모션 · 예: %s" % p["name"]
            self.pix[m["id"]] = self.pix.get(p["id"])
            out.append(m)
        return out

    def kind_changed(self, i):
        if i == 2:
            self.kind.group.button(0).setChecked(True)
            self.win.go(2)
            return
        for g in (self.catGroup, self.useGroup):
            for b in g.buttons():
                b.setEnabled(i == 0)
        self.popDom.setEnabled(i == 0)
        self.popInt.setEnabled(i == 0)
        self.filter()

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
        v.setContentsMargins(14, 12, 14, 14)
        v.setSpacing(9)

        self.preview = QtWidgets.QLabel()
        self.preview.setFixedHeight(126)
        self.preview.setAlignment(QtCore.Qt.AlignCenter)
        self.preview.setStyleSheet("background:%s;border-radius:10px;" % C["field"])
        v.addWidget(self.preview)
        nm = QtWidgets.QHBoxLayout()
        self.pName = label("", bold=True, size=4)
        nm.addWidget(self.pName)
        self.pLen = label("", muted=True)
        nm.addWidget(self.pLen)
        nm.addStretch(1)
        self.favBtn = QtWidgets.QPushButton("☆")
        self.favBtn.setObjectName("link")
        self.favBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.favBtn.setToolTip("즐겨찾기")
        self.favBtn.clicked.connect(lambda: self.toggle_fav(self.cur))
        nm.addWidget(self.favBtn)
        v.addLayout(nm)
        self.pDesc = QtWidgets.QLabel()
        self.pDesc.setWordWrap(True)
        self.pDesc.setStyleSheet("color:#C8C8C8;")
        v.addWidget(self.pDesc)
        made = QtWidgets.QFrame()
        made.setObjectName("box")
        ml = QtWidgets.QVBoxLayout(made)
        ml.setContentsMargins(10, 6, 10, 6)
        ml.setSpacing(2)
        ml.addWidget(QtWidgets.QLabel("<span style='color:%s'>●</span> 만드는 것: 오브젝트 움직임 (키프레임)" % C["lime"]))
        cam = QtWidgets.QHBoxLayout()
        cam.addWidget(QtWidgets.QLabel("<span style='color:%s'>●</span> 카메라·조명: 지금 장면 것을 그대로 씀" % C["dim"]))
        cam.addStretch(1)
        go = QtWidgets.QPushButton("씬스틸러 ›")
        go.setObjectName("link")
        go.setCursor(QtCore.Qt.PointingHandCursor)
        go.setToolTip("카메라·조명·바닥·배경은 씬스틸러에서 만듭니다.")
        go.clicked.connect(lambda: self.win.go(2))
        cam.addWidget(go)
        ml.addLayout(cam)
        v.addWidget(made)
        self.pMotion = label("", muted=True)
        v.addWidget(self.pMotion)

        v.addSpacing(4)
        v.addWidget(label("3. 간단 조절", bold=True))
        self.kLen = Knob("길이", "짧게", "길게", lambda x: "%df" % x, (30, 600), 240)
        self.kPow = Knob("강도", "은은", "화려", lambda x: "%d %%" % x, (0, 100), 70)
        self.kSpd = Knob("속도감", "차분", "역동", lambda x: ["차분", "보통", "역동"][min(2, x // 34)], (0, 100), 50)
        self.kCam = Knob("카메라 흔들림", "고정", "핸드헬드", lambda x: "%d %%" % x, (0, 100), 0)
        self.kCam.setEnabled(False)
        self.kCam.setToolTip("카메라 자동 연출은 " + NEXT)
        self.kRnd = Knob("랜덤", "정돈", "자유", lambda x: "%d" % x, (1, 99), 12)
        kv_ = QtWidgets.QVBoxLayout()
        kv_.setSpacing(6)
        for k in (self.kLen, self.kPow, self.kSpd, self.kCam, self.kRnd):
            kv_.addWidget(k)
            k.released.connect(self.live)
        v.addLayout(kv_)

        v.addSpacing(4)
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
            s.setStyleSheet("background:%s;border-radius:7px;" % col)
            s.setToolTip("포인트 색은 " + NEXT)
            sw.addWidget(s)
        sw.addStretch(1)
        g.addLayout(sw, 0, 1)
        g.addWidget(label("출력"), 1, 0)
        g.addWidget(Segmented(["16:9", "9:16", "둘 다"], disabled=(1, 2)), 1, 1, QtCore.Qt.AlignLeft)
        g.addWidget(label("마무리"), 2, 0)
        self.ending = QtWidgets.QComboBox()
        self.ending.addItems(["없음", "로고 등장 (다음 버전)"])
        g.addWidget(self.ending, 2, 1)
        v.addWidget(optBox)
        note = label("포인트 색·출력·마무리·카메라·조명 연출은 다음 버전에서 엔진에 연결됩니다. 지금은 오브젝트 움직임만 만듭니다.", muted=True)
        note.setWordWrap(True)
        v.addWidget(note)
        v.addStretch(1)
        sc.setWidget(inner)
        outer.addWidget(sc, 1)

        foot = QtWidgets.QFrame()
        foot.setObjectName("foot")
        fv = QtWidgets.QVBoxLayout(foot)
        fv.setContentsMargins(14, 10, 14, 8)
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
        more.clicked.connect(lambda: self.win.go(1))
        row.addWidget(more)
        fv.addLayout(row)
        outer.addWidget(foot)
        return fr

    # ---- 동작 ------------------------------------------------------------
    def refresh_target(self):
        self.update_summary()

    def filter(self, *a):
        b = self.catGroup.checkedButton()
        cat = b.property("cat") if b else "전체"
        ub = self.useGroup.checkedButton()
        use = ub.text() if ub else "전체"
        q = self.search.text().strip()
        dom, intl = self.popDom.isChecked(), self.popInt.isChecked()
        rows = []
        motion_mode = self.kind.group.checkedId() == 1
        for p in (self.motions if motion_mode else self.presets):
            if motion_mode:
                if not q or q in p["name"] or q in p["desc"]:
                    rows.append(p)
                continue
            if cat == "★ 즐겨찾기":
                if p["id"] not in self.favs:
                    continue
            elif cat != "전체" and p["tag"] != cat:
                continue
            if use != "전체" and p["tag"] not in USES[use]:
                continue
            if q and q not in p["name"] and q not in p["desc"] and q not in p["tag"]:
                continue
            if (dom or intl) and not ((dom and p.get("pop") == "국내") or (intl and p.get("pop") == "해외")):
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
            item.setToolTip("%s · %df\n%s\n움직임: %s\n두 번 누르면 바로 적용 · 오른쪽 클릭: 즐겨찾기" % (p["name"], p["len"], p["desc"], p["motion"]))
            self.grid.addItem(item)
            if p["id"] == keep:
                sel = i
        self.grid.blockSignals(False)
        self.grid.scrollToTop()
        self.grid.setUpdatesEnabled(True)
        if rows:
            self.grid.setCurrentRow(sel)
            self.pick(self.grid.currentItem())
        elif cat == "★ 즐겨찾기":
            self.win.say("즐겨찾기가 비어 있습니다. 카드를 오른쪽 클릭해 넣으세요.", log=False)

    def card_menu(self, pos):
        it = self.grid.itemAt(pos)
        if not it:
            return
        p = it.data(ROLE_P)
        m = QtWidgets.QMenu(self)
        a1 = m.addAction("적용")
        a2 = m.addAction("즐겨찾기에서 빼기" if p["id"] in self.favs else "즐겨찾기에 넣기")
        r = m.exec(self.grid.viewport().mapToGlobal(pos))
        if r == a1:
            self.grid.setCurrentItem(it)
            self.apply()
        elif r == a2:
            self.toggle_fav(p)

    def toggle_fav(self, p):
        if not p:
            return
        if p["id"] in self.favs:
            self.favs.discard(p["id"])
        else:
            self.favs.add(p["id"])
        save_favs(self.favs)
        self.show_fav(p)
        self.favChip.setText("★ 즐겨찾기 %d" % len(self.favs) if self.favs else "★ 즐겨찾기")
        self.grid.viewport().update()
        if self.catGroup.checkedButton() is self.favChip:
            self.filter()

    def show_fav(self, p):
        on = p["id"] in self.favs
        self.favBtn.setText("★" if on else "☆")
        self.favBtn.setStyleSheet("QPushButton#link{color:%s;font-size:16px;}" % (C["yellow"] if on else C["muted"]))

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
        self.pMotion.setText("움직임: %s · 분류: %s" % (p["motion"], p["tag"]))
        self.show_fav(p)
        pm = self.pix.get(p["id"])
        if pm and not pm.isNull():
            w, h = 302, 126
            sp = pm.scaled(w, h, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
            self.preview.setPixmap(sp.copy((sp.width() - w) // 2, (sp.height() - h) // 2, w, h))
        if changed:
            self.kLen.set(p["len"])
        self.update_summary()

    def update_summary(self):
        if not self.cur:
            return
        n = self.target.count()
        self.summary.setText("부품 %d개 · %df · %s" % (n, self.kLen.value(), self.cur["motion"]) if n else "대상 없음 · 1. 에서 '선택하기'를 누르세요")
        self.applyBtn.setEnabled(n > 0)
        self.applyBtn.setToolTip("" if n else "먼저 뷰포트에서 고르고 1. 의 '선택하기'를 누르세요.")

    def params(self):
        """프리셋 기본값 + 간단 조절 → 엔진 값 문자열"""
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
        dur = max(6, int(total * (0.28 if base.get("mode") == "3" else 0.35)))
        if spd > 66:
            dur = max(6, int(dur * 0.7))
        elif spd < 34:
            dur = int(dur * 1.25)
        base["dur"] = str(dur)
        if base.get("mode") == "3":
            base["holdF"] = str(max(6, int(total * 0.15)))
        base["rseed"] = str(self.kRnd.value())
        base["startF"] = str(self.engine.time()["s"])
        return " ".join("%s:%s" % x for x in base.items()), total

    def apply(self):
        if not self.cur:
            return
        hs = self.target.handles()
        if not hs:
            self.win.say("먼저 뷰포트에서 고르고 1. 의 '선택하기'를 누르세요.", "경고", "대상")
            self.update_summary()
            return
        if self.engine.select_handles(hs) == 0:
            self.win.say("대상 안에 움직일 수 있는 부품이 없습니다.", "경고", "대상")
            return
        ps, total = self.params()
        t0 = datetime.datetime.now()
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            r = self.engine.apply(ps, total)
        except Exception as e:
            QtWidgets.QApplication.restoreOverrideCursor()
            self.win.say("적용 중 오류: %s" % e, "오류", "적용")
            write_log("오류", "적용", "프리셋=%s 값=%s" % (self.cur["name"], ps))
            return
        QtWidgets.QApplication.restoreOverrideCursor()
        sec = (datetime.datetime.now() - t0).total_seconds()
        if r.get("rig"):
            self.win.rig = r["rig"]
            self.undoBtn.setEnabled(True)
            write_log("정보", "프리셋", "%s 선택 · 값 %s" % (self.cur["name"], ps))
            self.win.say("%s 적용 · 부품 %s개 · 끝 %sf (%.1fs)" % (self.cur["name"], r.get("count", "?"), r.get("end", "?"), sec), "정보", "적용")
            extra = ["%s %s" % (t, r[k]) for k, t in (("used", "이미 적용됨"), ("anim", "애니메이션 있어 제외"), ("bad", "특수 컨트롤러 제외")) if int(r.get(k, "0") or 0) > 0]
            if extra:
                self.win.say("일부 제외: " + ", ".join(extra), "경고", "대상")
        else:
            bad = ", ".join("%s %s" % (t, r.get(k)) for k, t in (("used", "이미 적용됨"), ("anim", "애니메이션 있음"), ("bad", "특수 컨트롤러")) if int(r.get(k, "0") or 0) > 0)
            self.win.say("적용할 부품이 없습니다. " + (bad or "선택을 확인하세요."), "경고", "적용")

    def live(self):
        """적용한 뒤 슬라이더를 놓으면 바로 다시 굽는다"""
        self.update_summary()
        if not self.win.rig or not self.cur:
            return
        ps, total = self.params()
        t0 = datetime.datetime.now()
        try:
            r = self.engine.rebake(self.win.rig, ps, total)
        except Exception as e:
            self.win.say("다시 적용 중 오류: %s" % e, "오류", "조절")
            return
        if r.get("mode") == "gone":
            self.win.rig = None
            self.undoBtn.setEnabled(False)
            self.win.say("적용했던 묶음이 장면에서 사라졌습니다. 다시 4. 적용을 누르세요.", "경고", "조절")
        else:
            self.win.say("간단 조절 반영 · 부품 %s개 · 끝 %sf (%.1fs)" % (r.get("count", "?"), r.get("end", "?"), (datetime.datetime.now() - t0).total_seconds()), "정보", "조절")

    def release(self):
        if not self.win.rig:
            return
        self.engine.release(self.win.rig)
        self.win.say("원래 자리로 되돌렸습니다. Ctrl+Z 로 다시 살릴 수 있습니다.", "정보", "되돌리기")
        self.win.rig = None
        self.undoBtn.setEnabled(False)


# --------------------------------------------------------------------------
# 2) 상세 편집
# --------------------------------------------------------------------------
class Timeline(QtWidgets.QWidget):
    """프레임 눈금 + 줄(카메라/조명/객체/필드/마무리) + 현재 프레임"""
    moved = QtCore.Signal(int)   # 블록 시작 프레임 변경 (놓았을 때)
    scrub = QtCore.Signal(int)   # 현재 프레임 변경
    ROWS = ["카메라", "조명", "객체", "필드·이펙터", "마무리"]
    RULER = 30

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(200)
        self.setMouseTracking(True)
        self.rng = (0, 240)
        self.cur = 0
        self.block = None    # (시작, 끝, 이름)
        self.zoom = 1.0
        self.drag = None

    def set_data(self, rng, cur, block):
        self.rng = rng
        self.cur = cur
        self.block = block
        self.update()

    def _geom(self):
        left = 96
        w = max(10, self.width() - left - 34)
        s, e = self.rng
        span = max(10, (e - s)) / self.zoom
        return left, w, s, span

    def fx(self, f):
        left, w, s, span = self._geom()
        return left + (f - s) / span * w

    def xf(self, x):
        left, w, s, span = self._geom()
        return s + (x - left) / w * span

    def _row_rect(self, i):
        left, w, s, span = self._geom()
        rh = (self.height() - self.RULER - 6) / len(self.ROWS)
        return QtCore.QRectF(left, self.RULER + 3 + i * rh, w, rh)

    def paintEvent(self, e):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.fillRect(self.rect(), QtGui.QColor(C["panel"]))
        left, w, s, span = self._geom()
        fm = QtGui.QFontMetrics(self.font())
        R = self.RULER
        major = 30 if span > 100 else 10
        if span > 600:
            major = 100
        minor = 5 if major >= 30 else 1
        f = int(math.floor(s))
        while f <= s + span:
            x = self.fx(f)
            if f % major == 0:
                p.setPen(QtGui.QColor(C["muted"]))
                p.drawLine(QtCore.QPointF(x, R - 11), QtCore.QPointF(x, R))
                p.drawText(QtCore.QRectF(x + 3, 3, 70, 16), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, "%df" % f)
            elif f % minor == 0:
                p.setPen(QtGui.QColor("#6A6A6A"))
                p.drawLine(QtCore.QPointF(x, R - 4), QtCore.QPointF(x, R))
            f += 1
        p.setPen(QtGui.QColor(C["line"]))
        p.drawLine(0, R, self.width(), R)
        for i, name in enumerate(self.ROWS):
            rr = self._row_rect(i)
            p.setPen(QtGui.QColor(C["text"] if name == "객체" else "#8A8A8A"))
            p.drawText(QtCore.QRectF(10, rr.top(), left - 16, rr.height()), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, name)
            p.fillRect(rr.adjusted(0, 3, 0, -3), QtGui.QColor("#2C2C2C"))
            if name != "객체":
                p.setPen(QtGui.QColor("#767676"))
                p.drawText(rr.adjusted(0, 0, -10, 0), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, "다음 버전")
        if self.block:
            bs, be, nm = self.block
            rr = self._row_rect(2)
            r = QtCore.QRectF(self.fx(bs), rr.top() + 4, max(8, self.fx(be) - self.fx(bs)), rr.height() - 8)
            p.setPen(QtGui.QPen(QtGui.QColor("#E8F5A6"), 1.2))
            p.setBrush(QtGui.QColor(C["lime"]))
            p.drawRoundedRect(r, 3, 3)
            f2 = QtGui.QFont(self.font())
            f2.setBold(True)
            p.setFont(f2)
            p.setPen(QtGui.QColor("#1E1E1E"))
            p.drawText(r.adjusted(6, 0, -4, 0), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter,
                       QtGui.QFontMetrics(f2).elidedText("%s  %d–%df" % (nm, bs, be), QtCore.Qt.ElideRight, int(max(0, r.width() - 10))))
            p.setFont(self.font())
        x = self.fx(self.cur)
        if left <= x <= left + w:
            p.setPen(QtGui.QPen(QtGui.QColor(C["yellow"]), 1.5))
            p.drawLine(QtCore.QPointF(x, R - 2), QtCore.QPointF(x, self.height()))
            t = "현재 %df" % self.cur
            bw = fm.horizontalAdvance(t) + 10
            b = QtCore.QRectF(max(left, min(x - bw / 2, self.width() - bw - 2)), R + 2, bw, fm.height() + 2)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(QtGui.QColor(C["yellow"]))
            p.drawRoundedRect(b, 5, 5)
            p.setPen(QtGui.QColor("#1E1E1E"))
            p.drawText(b, QtCore.Qt.AlignCenter, t)
        p.end()

    def _on_block(self, pos):
        if not self.block:
            return False
        rr = self._row_rect(2)
        bs, be, _ = self.block
        return self.fx(bs) <= pos.x() <= self.fx(be) and rr.top() <= pos.y() <= rr.bottom()

    @staticmethod
    def _pos(e):
        return e.position() if hasattr(e, "position") else QtCore.QPointF(e.pos())

    def mousePressEvent(self, e):
        pos = self._pos(e)
        if pos.y() < self.RULER:
            self.cur = int(round(self.xf(pos.x())))
            self.scrub.emit(self.cur)
            self.update()
        elif self._on_block(pos):
            self.drag = (pos.x(), self.block[0], self.block[1])
            self.setCursor(QtCore.Qt.ClosedHandCursor)

    def mouseMoveEvent(self, e):
        pos = self._pos(e)
        if self.drag:
            x0, bs, be = self.drag
            d = int(round(self.xf(pos.x()) - self.xf(x0)))
            self.block = (bs + d, be + d, self.block[2])
            self.update()
        elif (e.buttons() & QtCore.Qt.LeftButton) and pos.y() < self.RULER:
            self.cur = int(round(self.xf(pos.x())))
            self.scrub.emit(self.cur)
            self.update()
        else:
            self.setCursor(QtCore.Qt.OpenHandCursor if self._on_block(pos) else QtCore.Qt.ArrowCursor)

    def mouseReleaseEvent(self, e):
        if self.drag:
            if self.block[0] != self.drag[1]:
                self.moved.emit(self.block[0])
            self.drag = None
            self.setCursor(QtCore.Qt.OpenHandCursor)


class Curve(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(200, 110)
        self.kind, self.b = 1, 0.5

    def set(self, kind, b):
        self.kind, self.b = kind, b
        self.update()

    def paintEvent(self, e):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        r = QtCore.QRectF(self.rect()).adjusted(8, 14, -8, -10)
        p.setPen(QtGui.QPen(QtGui.QColor("#5A5A5A"), 1, QtCore.Qt.DashLine))
        top = r.bottom() - r.height() * 0.85
        p.drawLine(QtCore.QPointF(r.left(), top), QtCore.QPointF(r.right(), top))
        p.setPen(QtGui.QColor("#5A5A5A"))
        p.drawLine(r.bottomLeft(), r.bottomRight())
        path = QtGui.QPainterPath()
        for i in range(81):
            x = i / 80.0
            pt = QtCore.QPointF(r.left() + x * r.width(), r.bottom() - ease(self.kind, x, self.b) * r.height() * 0.85)
            if i == 0:
                path.moveTo(pt)
            else:
                path.lineTo(pt)
        p.setPen(QtGui.QPen(QtGui.QColor(C["yellow"]), 2))
        p.drawPath(path)
        p.end()


class EditorPage(QtWidgets.QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.d = dict(DEFAULTS)
        self.base = dict(DEFAULTS)
        self.n = 0
        self.loading = False
        v = QtWidgets.QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        v.addWidget(self._top())
        body = QtWidgets.QHBoxLayout()
        body.setSpacing(0)
        body.addWidget(self._stack())
        body.addWidget(self._center(), 1)
        body.addWidget(self._tools())
        v.addLayout(body, 1)
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.poll_time)
        self.bakeTimer = QtCore.QTimer(self)
        self.bakeTimer.setSingleShot(True)
        self.bakeTimer.timeout.connect(self.rebake)

    # ---- 위 줄 -------------------------------------------------------------
    def _top(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("etop")
        fr.setStyleSheet("QFrame#etop{background:%s;border-bottom:1px solid %s;}" % (C["bg"], C["line"]))
        h = QtWidgets.QHBoxLayout(fr)
        h.setContentsMargins(12, 8, 12, 8)
        h.setSpacing(8)
        back = QtWidgets.QPushButton("‹ 프리셋")
        back.setObjectName("link")
        back.setCursor(QtCore.Qt.PointingHandCursor)
        back.clicked.connect(lambda: self.win.go(0))
        h.addWidget(back)
        h.addWidget(vline())
        h.addWidget(label("묶음", muted=True))
        self.rigCombo = QtWidgets.QComboBox()
        self.rigCombo.setMinimumWidth(220)
        self.rigCombo.currentIndexChanged.connect(self.load_rig)
        h.addWidget(self.rigCombo)
        rf = QtWidgets.QPushButton("새로고침")
        rf.setCursor(QtCore.Qt.PointingHandCursor)
        rf.clicked.connect(self.refresh)
        h.addWidget(rf)
        self.changedLbl = QtWidgets.QLabel()
        h.addWidget(self.changedLbl)
        h.addStretch(1)
        self.resetBtn = QtWidgets.QPushButton("모두 되돌리기")
        self.resetBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.resetBtn.setToolTip("이 묶음을 처음 불러왔을 때의 값으로 돌립니다.")
        self.resetBtn.clicked.connect(self.reset)
        h.addWidget(self.resetBtn)
        sv = QtWidgets.QPushButton("내 프리셋으로 저장")
        sv.setEnabled(False)
        sv.setToolTip("내 프리셋은 " + NEXT)
        h.addWidget(sv)
        self.applyBtn = QtWidgets.QPushButton("적용")
        self.applyBtn.setObjectName("apply")
        self.applyBtn.setStyleSheet("QPushButton#apply{min-height:24px;font-size:13px;padding:3px 20px;}")
        self.applyBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.applyBtn.setToolTip("값은 바꾸면 바로 반영됩니다. 다시 한 번 굽고 싶을 때 누르세요.")
        self.applyBtn.clicked.connect(self.rebake)
        h.addWidget(self.applyBtn)
        return fr

    # ---- 왼쪽 스택 -----------------------------------------------------------
    def _stack(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("estack")
        fr.setFixedWidth(220)
        fr.setStyleSheet("QFrame#estack{background:%s;border-right:1px solid %s;}" % (C["bg"], C["line"]))
        v = QtWidgets.QVBoxLayout(fr)
        v.setContentsMargins(10, 10, 10, 10)
        v.setSpacing(6)
        top = QtWidgets.QHBoxLayout()
        top.addWidget(label("스택", bold=True))
        top.addStretch(1)
        top.addWidget(label("위에서부터 계산", muted=True))
        v.addLayout(top)
        self.tree = QtWidgets.QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(10)
        self.tree.setRootIsDecorated(False)
        v.addWidget(self.tree, 1)
        r = QtWidgets.QHBoxLayout()
        for t in ("+ 블록", "+ 이펙터"):
            b = QtWidgets.QPushButton(t)
            b.setEnabled(False)
            b.setToolTip(NEXT)
            r.addWidget(b)
        v.addLayout(r)
        return fr

    def fill_tree(self, rig):
        self.tree.clear()
        groups = [("카메라", None), ("조명", None), ("객체", rig), ("필드·이펙터", None)]
        for g, item in groups:
            top = QtWidgets.QTreeWidgetItem([g])
            f = top.font(0)
            f.setBold(True)
            top.setFont(0, f)
            top.setForeground(0, QtGui.QBrush(QtGui.QColor(C["muted"])))
            top.setFlags(QtCore.Qt.ItemIsEnabled)
            self.tree.addTopLevelItem(top)
            if item:
                c = QtWidgets.QTreeWidgetItem(["●  %s · %s" % (MODES[self.d["mode"] - 1], MOVES[self.d["mv"] - 1])])
                c.setForeground(0, QtGui.QBrush(QtGui.QColor(C["lime"])))
                c.setToolTip(0, item)
                top.addChild(c)
                c.setSelected(True)
            else:
                c = QtWidgets.QTreeWidgetItem(["   " + ("적용한 묶음 없음" if g == "객체" else "다음 버전")])
                c.setForeground(0, QtGui.QBrush(QtGui.QColor("#808080")))
                c.setFlags(QtCore.Qt.NoItemFlags)
                top.addChild(c)
            top.setExpanded(True)

    # ---- 가운데: 타임라인 + 블록 값 -------------------------------------------------
    def _center(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        v.setContentsMargins(12, 10, 12, 10)
        v.setSpacing(8)
        th = QtWidgets.QHBoxLayout()
        th.addWidget(label("타임라인", bold=True))
        self.rangeLbl = label("", muted=True)
        th.addWidget(self.rangeLbl)
        th.addStretch(1)
        th.addWidget(label("확대", muted=True))
        for t, z in (("−", 0.8), ("+", 1.25)):
            b = QtWidgets.QPushButton(t)
            b.setFixedWidth(30)
            b.setCursor(QtCore.Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, z=z: self.set_zoom(z))
            th.addWidget(b)
        v.addLayout(th)
        self.tl = Timeline()
        self.tl.moved.connect(self.block_moved)
        self.tl.scrub.connect(self.engine.set_time)
        tlf = QtWidgets.QFrame()
        tlf.setObjectName("pane")
        tl_l = QtWidgets.QVBoxLayout(tlf)
        tl_l.setContentsMargins(1, 1, 1, 1)
        tl_l.addWidget(self.tl)
        v.addWidget(tlf)
        v.addWidget(label("눈금을 누르거나 끌면 현재 프레임이 바뀝니다 · 초록 블록을 끌면 시작 프레임이 바뀝니다", muted=True))

        low = QtWidgets.QHBoxLayout()
        low.setSpacing(12)
        box = QtWidgets.QFrame()
        box.setObjectName("box")
        bv = QtWidgets.QVBoxLayout(box)
        bv.setContentsMargins(12, 10, 12, 10)
        bv.setSpacing(8)
        hh = QtWidgets.QHBoxLayout()
        self.blockTitle = label("", bold=True, size=1)
        hh.addWidget(self.blockTitle)
        hh.addStretch(1)
        hh.addWidget(label("<span style='color:%s'>●</span> 처음 값과 다름" % C["yellow"], muted=True))
        bv.addLayout(hh)
        g = QtWidgets.QGridLayout()
        g.setHorizontalSpacing(8)
        g.setVerticalSpacing(7)
        self.ctrl = {}
        self.marks = {}

        def add(row, col, key, title, widget):
            m = QtWidgets.QLabel("●")
            m.setFixedWidth(10)
            m.setStyleSheet("color:transparent;")
            self.marks[key] = m
            g.addWidget(m, row, col * 4)
            g.addWidget(label(title), row, col * 4 + 1)
            g.addWidget(widget, row, col * 4 + 2)
            self.ctrl[key] = widget

        def combo(items):
            c = QtWidgets.QComboBox()
            c.addItems(items)
            c.setMinimumWidth(170)
            c.currentIndexChanged.connect(self.changed)
            return c

        def spin(lo, hi, suffix="", dbl=False, dec=0):
            s = QtWidgets.QDoubleSpinBox() if dbl else QtWidgets.QSpinBox()
            s.setRange(lo, hi)
            if dbl:
                s.setDecimals(dec)
            s.setSuffix(suffix)
            s.setKeyboardTracking(False)
            s.valueChanged.connect(self.changed)
            return s

        def check(text):
            c = QtWidgets.QCheckBox(text)
            c.toggled.connect(self.changed)
            return c

        self.titles = {}
        _add = add

        def add(row, col, key, title, widget):
            self.titles[key] = title
            _add(row, col, key, title, widget)

        add(0, 0, "mode", "동작", combo(MODES))
        add(1, 0, "mv", "이동 방식", combo(MOVES))
        add(2, 0, "dist", "거리", spin(0, 2000, " %", True))
        add(3, 0, "rot", "회전 각도", spin(-3600, 3600, "°", True))
        add(4, 0, "rotAx", "회전 축", combo(["X", "Y", "Z"]))
        add(5, 0, "sc", "흩어졌을 때 크기", spin(0.1, 500, " %", True, 1))
        add(6, 0, "hideOn", "숨기기", check("등장 전 / 퇴장 후"))
        add(7, 0, "ez", "느낌", combo(EASES))
        add(0, 1, "bnc", "튕김 세기", spin(0, 100, " %", True))
        add(1, 1, "ord", "순서", combo(ORDERS))
        add(2, 1, "tie", "함께 움직임", check("같은 높이·위치"))
        add(3, 1, "startF", "시작", spin(-10000, 100000, "f"))
        add(4, 1, "dur", "부품당 길이", spin(2, 1000, "f"))
        add(5, 1, "stag", "시차", spin(0, 200, "f"))
        add(6, 1, "holdF", "펼친 채 유지", spin(0, 5000, "f"))
        add(7, 1, "rseed", "랜덤 번호", spin(1, 9999))
        g.setColumnMinimumWidth(3, 14)
        g.setColumnStretch(2, 1)
        g.setColumnStretch(6, 1)
        bv.addLayout(g)
        bv.addStretch(1)
        low.addWidget(box, 1)
        cbox = QtWidgets.QFrame()
        cbox.setObjectName("box")
        cbox.setFixedWidth(250)
        cv = QtWidgets.QVBoxLayout(cbox)
        cv.setContentsMargins(12, 10, 12, 10)
        self.curveLbl = label("움직임 곡선", bold=True)
        cv.addWidget(self.curveLbl)
        self.curve = Curve()
        cv.addWidget(self.curve, 1)
        self.endLbl = label("", muted=True)
        self.endLbl.setWordWrap(True)
        cv.addWidget(self.endLbl)
        low.addWidget(cbox)
        v.addLayout(low, 1)
        return w

    # ---- 오른쪽 도구 -----------------------------------------------------------
    def _tools(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("etools")
        fr.setFixedWidth(210)
        fr.setStyleSheet("QFrame#etools{background:%s;border-left:1px solid %s;}" % (C["bg"], C["line"]))
        v = QtWidgets.QVBoxLayout(fr)
        v.setContentsMargins(10, 10, 10, 10)
        v.setSpacing(6)
        v.addWidget(label("도구", bold=True))
        self.tools = []

        def tool(text, tip, fn=None):
            b = QtWidgets.QPushButton(text)
            b.setObjectName("tool")
            b.setCursor(QtCore.Qt.PointingHandCursor)
            b.setToolTip(tip)
            if fn:
                b.clicked.connect(fn)
                self.tools.append(b)
            else:
                b.setEnabled(False)
            v.addWidget(b)

        tool("부품 선택", "이 묶음의 부품을 뷰포트에서 선택합니다.", self.select_parts)
        tool("타임라인을 끝까지 늘리기", "장면 구간을 이 묶음의 끝 프레임까지 늘립니다.", self.extend)
        tool("키로 굽기 (확정)", "키프레임만 남기고 시모리 연결을 끊습니다. 이후에는 값으로 바꿀 수 없습니다.", self.detach)
        tool("원래대로 되돌리기", "움직임을 지우고 부품을 원래 자리로 돌립니다.", self.release)
        v.addSpacing(10)
        v.addWidget(label("다음 버전", muted=True))
        for t in ("색·재질", "스테이지·V-Ray", "무한 루프", "STP 부품 도우미", "CGI 연출 표기"):
            tool(t, NEXT)
        v.addStretch(1)
        return fr

    # ---- 동작 ------------------------------------------------------------------
    def showEvent(self, e):
        super().showEvent(e)
        self.refresh()
        self.timer.start(400)

    def hideEvent(self, e):
        super().hideEvent(e)
        self.timer.stop()

    def refresh(self):
        rigs = self.engine.rigs()
        want = self.win.rig or self.rigCombo.currentData()
        self.rigCombo.blockSignals(True)
        self.rigCombo.clear()
        for name, n in rigs:
            self.rigCombo.addItem("%s  (부품 %d)" % (name, n), name)
        if not rigs:
            self.rigCombo.addItem("장면에 적용한 묶음이 없습니다", None)
        i = self.rigCombo.findData(want) if want else -1
        self.rigCombo.setCurrentIndex(max(0, i))
        self.rigCombo.blockSignals(False)
        self.load_rig()

    def rig(self):
        return self.rigCombo.currentData()

    def load_rig(self, *a):
        rig = self.rig()
        on = bool(rig)
        for w in list(self.ctrl.values()) + [self.applyBtn, self.resetBtn] + self.tools:
            w.setEnabled(on)
        if not rig:
            self.n = 0
            self.blockTitle.setText("프리셋 홈에서 먼저 4. 적용을 누르세요")
            self.fill_tree(None)
            self.tl.set_data((0, 240), 0, None)
            self.changedLbl.setText("")
            self.endLbl.setText("")
            return
        self.win.rig = rig
        self.n = dict(self.engine.rigs()).get(rig, 0)
        self.d = self.engine.rig_params(rig)
        self.base = dict(self.d)
        self.push_ui()

    def push_ui(self):
        self.loading = True
        for k, w in self.ctrl.items():
            val = self.d[k]
            if isinstance(w, QtWidgets.QComboBox):
                w.setCurrentIndex(max(0, int(val) - 1))
            elif isinstance(w, QtWidgets.QCheckBox):
                w.setChecked(bool(val))
            else:
                w.setValue(val)
        self.loading = False
        self.after_change()

    def read_ui(self):
        for k, w in self.ctrl.items():
            if isinstance(w, QtWidgets.QComboBox):
                self.d[k] = w.currentIndex() + 1
            elif isinstance(w, QtWidgets.QCheckBox):
                self.d[k] = 1 if w.isChecked() else 0
            else:
                self.d[k] = float(w.value()) if k in FLOATS else int(w.value())

    def changed(self, *a):
        if self.loading:
            return
        self.read_ui()
        self.after_change()
        self.bakeTimer.start(300)  # 값을 연달아 바꿀 때는 마지막 값으로 한 번만 굽는다

    def after_change(self):
        d = self.d
        end = end_frame(d, self.n)
        self.blockTitle.setText("객체 · %s → %s   %d–%df" % (MODES[d["mode"] - 1], MOVES[d["mv"] - 1], d["startF"], end))
        diff = 0
        for k, m in self.marks.items():
            same = abs(float(self.base[k]) - float(d[k])) < 1e-6
            m.setStyleSheet("color:%s;" % ("transparent" if same else C["yellow"]))
            diff += 0 if same else 1
        self.changedLbl.setText("<span style='color:%s'>●</span> 바뀐 값 %d" % (C["yellow"], diff) if diff else "")
        self.curve.set(d["ez"], d["bnc"] / 100.0)
        self.curveLbl.setText("움직임 곡선 · " + EASES[d["ez"] - 1])
        self.endLbl.setText("부품 %d개 · 끝 약 %df" % (self.n, end))
        on = bool(self.rig())
        self.ctrl["holdF"].setEnabled(on and d["mode"] == 3)
        self.ctrl["bnc"].setEnabled(on and d["ez"] in (3, 4))
        t = self.engine.time()
        self.rangeLbl.setText("장면 %d–%df · 작은 눈금 5f" % (t["s"], t["e"]))
        self.tl.set_data((min(t["s"], d["startF"]), max(t["e"], end + 10)), t["t"], (d["startF"], end, MODES[d["mode"] - 1]))
        self.fill_tree(self.rig())

    def rebake(self):
        rig = self.rig()
        if not rig:
            return
        t0 = datetime.datetime.now()
        try:
            r = self.engine.rebake(rig, pack_params(self.d), 0)
        except Exception as e:
            self.win.say("상세 적용 중 오류: %s" % e, "오류", "상세")
            return
        if r.get("mode") == "gone":
            self.win.say("묶음이 장면에서 사라졌습니다. 새로고침을 누르세요.", "경고", "상세")
            return
        changed = [k for k in DEFAULTS if abs(float(self.base[k]) - float(self.d[k])) > 1e-6]
        self.win.say("상세 값 반영 · 부품 %s개 · 끝 %sf (%.1fs)%s" % (r.get("count", "?"), r.get("end", "?"), (datetime.datetime.now() - t0).total_seconds(),
                                                              (" · 바뀐 값: " + ", ".join(self.titles.get(k, k) for k in changed)) if changed else ""), "정보", "상세")

    def reset(self):
        self.d = dict(self.base)
        self.push_ui()
        self.rebake()

    def set_zoom(self, z):
        self.tl.zoom = min(8.0, max(1.0, self.tl.zoom * z))
        self.tl.update()

    def block_moved(self, start):
        self.d["startF"] = start
        self.loading = True
        self.ctrl["startF"].setValue(start)
        self.loading = False
        self.after_change()
        self.rebake()

    def poll_time(self):
        if self.tl.drag:
            return
        t = self.engine.time()
        if t["t"] != self.tl.cur:
            self.tl.cur = t["t"]
            self.tl.update()

    def select_parts(self):
        if self.rig():
            self.engine.select_parts(self.rig())
            self.win.say("부품을 선택했습니다.", "정보", "상세", log=False)

    def extend(self):
        if self.rig():
            self.engine.extend(end_frame(self.d, self.n))
            self.after_change()
            self.win.say("타임라인을 끝 프레임까지 늘렸습니다.", "정보", "상세")

    def detach(self):
        rig = self.rig()
        if not rig:
            return
        q = QtWidgets.QMessageBox.question(self, "SIMOri", "키프레임만 남기고 시모리 연결을 끊습니다.\n이후에는 값으로 바꿀 수 없습니다. 계속할까요?")
        if q == QtWidgets.QMessageBox.Yes:
            self.engine.detach(rig)
            self.win.rig = None
            self.win.say("키로 구웠습니다 · 시모리 없이도 렌더됩니다.", "정보", "굽기")
            self.refresh()

    def release(self):
        rig = self.rig()
        if rig:
            self.engine.release(rig)
            self.win.rig = None
            self.win.say("원래 자리로 되돌렸습니다. Ctrl+Z 로 다시 살릴 수 있습니다.", "정보", "되돌리기")
            self.refresh()


# --------------------------------------------------------------------------
# 3) 씬스틸러 — V-Ray 씬 프리셋
#   빛: (종류, 방위각°, 높이각°, 거리배수, 크기배수, 세기, 색온도K, 이름)
#      방위각 0° = 카메라 쪽(정면), 90° = 오른쪽.  거리·크기는 대상 반지름 기준
#   카메라: (방위각, 높이각, 초점거리mm, 거리배수)
#   바닥: (종류 cyc|plane|none, 색, 반사 0~255, 광택 0~1)
#   환경: ("bg", 색) | ("sun", 방위각, 높이각, 세기) | ("dome", 세기)
# --------------------------------------------------------------------------
SCENES = [
    dict(id=17, name="디폴트 스튜디오", cat="스튜디오", mood=("#8C8C8C", "#5E5E5E"), desc="기본 셋팅만: 카메라 · 바닥 · 렌더 설정. 조명과 배경은 만들지 않으니 내 조명으로 시작할 때.",
         lights=[], cam=(-25, 12, 50, 1.0), floor=("plane", (128, 128, 128), 0, 0.5), env=("none",), dof=0),
    dict(id=1, name="화이트 스튜디오", cat="스튜디오", mood=("#F2F2F2", "#D8D8D8"), desc="흰 무한 배경 + 소프트박스 3점 조명. 가장 기본이 되는 제품 컷.",
         lights=[("plane", -40, 35, 3.0, 1.2, 6, 5600, "키"), ("plane", 55, 20, 3.2, 1.4, 2.5, 5600, "필"), ("plane", 170, 45, 3.0, 0.8, 7, 6000, "림"), ("plane", 0, 88, 3.2, 1.6, 2, 5600, "탑")],
         cam=(-20, 12, 85, 1.0), floor=("cyc", (225, 225, 225), 10, 0.6), env=("bg", (235, 235, 235))),
    dict(id=2, name="블랙 스튜디오", cat="스튜디오", mood=("#141414", "#2A2A2A"), desc="검은 배경에 양옆 테두리 빛. 윤곽이 또렷한 고급 컷.",
         lights=[("plane", 120, 15, 2.6, 0.5, 10, 6200, "림 오른쪽"), ("plane", -120, 15, 2.6, 0.5, 10, 6200, "림 왼쪽"), ("plane", 0, 70, 3.0, 1.0, 2.5, 5600, "탑")],
         cam=(-15, 8, 100, 1.0), floor=("plane", (6, 6, 6), 140, 0.85), env=("bg", (5, 5, 5))),
    dict(id=3, name="그레이 무한배경", cat="스튜디오", mood=("#9A9A9A", "#6E6E6E"), desc="중간 회색 무한 배경. 색이 있는 제품도 무난하게.",
         lights=[("plane", -35, 40, 3.0, 1.3, 5, 5400, "키"), ("plane", 60, 25, 3.2, 1.3, 2, 5600, "필"), ("plane", 180, 40, 3.0, 0.8, 6, 6000, "림")],
         cam=(-25, 14, 70, 1.0), floor=("cyc", (120, 120, 120), 15, 0.6), env=("bg", (120, 120, 120))),
    dict(id=4, name="파스텔 컬러 스튜디오", cat="스튜디오", mood=("#F6C9D6", "#C9DDF6"), desc="파스텔 배경과 색 조명. SNS·뷰티 느낌.",
         lights=[("plane", -45, 35, 3.0, 1.2, 5, 4800, "키 따뜻"), ("plane", 60, 20, 3.0, 1.2, 3, 9000, "필 차가움"), ("plane", 180, 40, 3.0, 0.8, 5, 6500, "림")],
         cam=(-20, 10, 70, 1.0), floor=("cyc", (240, 205, 215), 8, 0.6), env=("bg", (240, 210, 220))),
    dict(id=5, name="럭셔리 스포트", cat="분위기", mood=("#0C0C0C", "#3A2E1C"), desc="위에서 떨어지는 좁은 빛 하나. 어둠 속 주인공 연출.",
         lights=[("plane", 0, 80, 2.4, 0.35, 18, 3600, "스포트"), ("plane", 180, 20, 3.0, 0.4, 4, 4200, "림")],
         cam=(-10, 6, 100, 1.05), floor=("plane", (10, 9, 8), 90, 0.8), env=("bg", (3, 3, 3))),
    dict(id=6, name="반사 바닥 쇼룸", cat="스튜디오", mood=("#1C1C1C", "#5A5A5A"), desc="거울 같은 검은 바닥 + 긴 띠 조명. 자동차·가전 쇼룸.",
         lights=[("plane", -70, 25, 3.0, 0.25, 12, 6500, "띠 왼쪽"), ("plane", 70, 25, 3.0, 0.25, 12, 6500, "띠 오른쪽"), ("plane", 0, 85, 3.2, 1.8, 2, 6000, "천장")],
         cam=(-30, 8, 50, 1.0), floor=("plane", (8, 8, 8), 200, 0.95), env=("bg", (10, 10, 10))),
    dict(id=7, name="공장", cat="산업", mood=("#4B5560", "#22272C"), desc="천장 형광등 줄 조명과 콘크리트 바닥. 차가운 공장 분위기.",
         lights=[("plane", -60, 75, 3.6, 0.15, 7, 6800, "천장등 1"), ("plane", 0, 80, 3.6, 0.15, 7, 6800, "천장등 2"), ("plane", 60, 75, 3.6, 0.15, 7, 6800, "천장등 3"),
                 ("plane", 150, 20, 4.0, 1.2, 2, 7500, "창 빛")],
         cam=(-35, 12, 35, 1.1), floor=("plane", (95, 95, 92), 25, 0.55), env=("bg", (40, 44, 48))),
    dict(id=8, name="작업장 · 창고", cat="산업", mood=("#6B4E2E", "#1E1A16"), desc="옆 창으로 들어오는 따뜻한 빛과 어두운 실내.",
         lights=[("plane", -90, 30, 4.0, 1.8, 8, 4300, "옆 창"), ("plane", 0, 80, 3.6, 0.2, 3, 5000, "천장등"), ("dome", 0, 0, 0, 0, 0.3, 6500, "실내 반사")],
         cam=(-20, 10, 35, 1.1), floor=("plane", (70, 62, 55), 15, 0.5), env=("bg", (25, 22, 20))),
    dict(id=9, name="야외 한낮", cat="야외", mood=("#7DB7E8", "#E9E2CF"), desc="높은 해와 맑은 하늘. 건물·제품 야외 컷.",
         lights=[], cam=(-30, 10, 35, 1.2), floor=("plane", (150, 150, 145), 10, 0.5), env=("sun", 45, 60, 1.0)),
    dict(id=10, name="골든아워", cat="야외", mood=("#F2A65A", "#5A3B5E"), desc="낮게 깔린 노을빛과 긴 그림자.",
         lights=[], cam=(-25, 6, 50, 1.2), floor=("plane", (130, 120, 105), 10, 0.5), env=("sun", 120, 8, 1.0)),
    dict(id=11, name="흐린 날 소프트", cat="야외", mood=("#C9CED3", "#9BA3AA"), desc="그림자가 부드러운 흐린 하늘 빛.",
         lights=[("dome", 0, 0, 0, 0, 1.0, 7000, "하늘")], cam=(-25, 10, 50, 1.1), floor=("plane", (140, 140, 140), 8, 0.5), env=("bg", (200, 205, 210))),
    dict(id=12, name="야간 네온", cat="분위기", mood=("#2B0F3A", "#0F2D3A"), desc="어두운 밤, 분홍·청록 네온 테두리 빛.",
         lights=[("plane", 110, 20, 2.6, 0.3, 14, 0, "네온 분홍"), ("plane", -110, 20, 2.6, 0.3, 14, 0, "네온 청록"), ("plane", 0, 75, 3.0, 0.8, 1.5, 9000, "탑")],
         cam=(-15, 6, 60, 1.0), floor=("plane", (6, 6, 8), 150, 0.8), env=("bg", (4, 3, 8)), neon=True),
    dict(id=13, name="상세페이지 화이트", cat="제품 뷰", mood=("#FFFFFF", "#EDEDED"), desc="그림자 옅은 흰 배경. 쇼핑몰 상세페이지용 정면 컷.",
         lights=[("plane", 0, 80, 3.0, 2.0, 5, 5600, "탑"), ("plane", -80, 20, 3.0, 1.5, 3, 5600, "왼쪽"), ("plane", 80, 20, 3.0, 1.5, 3, 5600, "오른쪽"), ("plane", 0, 10, 3.0, 1.5, 2, 5600, "정면")],
         cam=(0, 5, 100, 1.0), floor=("cyc", (245, 245, 245), 0, 0.5), env=("bg", (255, 255, 255))),
    dict(id=14, name="제품 히어로 다크", cat="제품 뷰", mood=("#1A1A1A", "#3F4A1E"), desc="낮은 앵글 + 키 하나 + 양쪽 띠 테두리. 광고 메인 컷.",
         lights=[("plane", -45, 30, 2.8, 0.9, 7, 5200, "키"), ("plane", 140, 10, 2.6, 0.2, 12, 6500, "띠 오른쪽"), ("plane", -140, 10, 2.6, 0.2, 12, 6500, "띠 왼쪽")],
         cam=(-25, -3, 70, 0.95), floor=("plane", (10, 10, 10), 120, 0.8), env=("bg", (8, 8, 8))),
    dict(id=15, name="건축 외관 오후", cat="건축 뷰", mood=("#8FB9DE", "#C9B58F"), desc="오후 3/4 햇빛 + 낮은 광각 카메라. 건물 외관 기본 뷰.",
         lights=[], cam=(-40, 4, 24, 1.6), floor=("plane", (120, 118, 110), 8, 0.5), env=("sun", 60, 35, 1.0)),
    dict(id=16, name="인테리어 낮", cat="건축 뷰", mood=("#E9DCC6", "#9B8B74"), desc="창으로 드는 햇빛 + 하늘 반사. 눈높이 광각 실내 뷰.",
         lights=[("plane", 90, 25, 3.0, 2.0, 6, 5800, "창"), ("dome", 0, 0, 0, 0, 0.4, 7000, "하늘 반사")],
         cam=(-20, 2, 20, 0.9), floor=("plane", (150, 125, 95), 30, 0.7), env=("bg", (220, 228, 235))),
]
SCENE_CATS = ["스튜디오", "제품 뷰", "건축 뷰", "야외", "산업", "분위기"]
# 카메라 기본값: 노출 EV (태양 씬은 실제 햇빛 기준), 배경 흐림 0~100, 세로선 보정
for _s in SCENES:
    _s.setdefault("ev", 13.0 if _s["env"][0] == "sun" else (11.0 if _s["id"] == 10 else 0.0))
    if _s["id"] == 10:
        _s["ev"] = 11.0
    _s.setdefault("dof", {"제품 뷰": 35, "스튜디오": 20, "분위기": 30}.get(_s["cat"], 0))
    _s.setdefault("tilt", _s["cat"] == "건축 뷰")
RENDER_W, RENDER_H, MAX_SUBDIVS = 1920, 1080, 4


def fnum_from_blur(x):
    """배경 흐림 0~100 → 조리개 f값 (0 이면 흐림 없음)"""
    return 16.0 * (1.8 / 16.0) ** (x / 100.0)


def _sph(c, az, el, dist):
    a, e = math.radians(az), math.radians(el)
    return (c[0] + dist * math.cos(e) * math.sin(a), c[1] - dist * math.cos(e) * math.cos(a), c[2] + dist * math.sin(e))


def cyc_mesh(c, r, zmin, cam_az):
    """카메라 반대편에 서는 무한 배경(바닥 → 곡면 → 벽). (꼭짓점 목록, 면 목록) 1부터 시작"""
    rad, depth, wall, half = r * 2.0, r * 5.0, r * 6.0, r * 7.0
    prof = [(-depth, 0.0)]  # (앞뒤 거리, 높이) : +쪽이 벽
    back = r * 3.0
    prof.append((back - rad, 0.0))
    for i in range(1, 9):
        t = math.radians(90.0 * i / 8)
        prof.append((back - rad + rad * math.sin(t), rad - rad * math.cos(t)))
    prof.append((back, wall))
    a = math.radians(cam_az + 180.0)   # 벽은 카메라 반대쪽
    fx, fy = math.sin(a), -math.cos(a)   # 벽 방향
    sx, sy = math.cos(a), math.sin(a)    # 옆 방향
    verts = []
    for d, h in prof:
        for side in (-half, half):
            verts.append((c[0] + fx * d + sx * side, c[1] + fy * d + sy * side, zmin + h))
    faces = []
    for i in range(len(prof) - 1):
        a0, a1, b0, b1 = 2 * i + 1, 2 * i + 2, 2 * i + 3, 2 * i + 4
        faces.append((a0, b0, b1))
        faces.append((a0, b1, a1))
    return verts, faces


class SceneEngine(object):
    """씬스틸러 → SIMOri.ms 의 SIMOri_sc* 함수"""

    def __init__(self, engine):
        self.e = engine
        self.fake_n = 0
        self.geo = None   # 마지막으로 만든 씬의 (중심, 반지름, 바닥 높이)

    def has_vray(self):
        return bool(rt.SIMOri_scHasVRay()) if self.e.ok else True

    def renderer_is_vray(self):
        return str(rt.SIMOri_scPyIsVRay()) == "1" if self.e.ok else True

    def switch_vray(self):
        return str(rt.SIMOri_scSwitchVRay()) == "1" if self.e.ok else True

    def bbox(self):
        if not self.e.ok:
            return (-30, -30, 0, 30, 30, 80), 1
        s = str(rt.SIMOri_scBBox())
        if not s:
            return None, 0
        v = [float(x) for x in s.split(",")]
        return tuple(v[:6]), int(v[6])

    def clear(self, restore=True):
        if not self.e.ok:
            n, self.fake_n = self.fake_n, 0
            return n
        return int(str(rt.SIMOri_scClear(bool(restore))) or 0)

    def confirm(self, name):
        if not self.e.ok:
            n, self.fake_n = self.fake_n, 0
            return n, "SIMOri_씬_확정 " + name
        r = str(rt.SIMOri_scConfirm(name))
        if "|" not in r:
            return 0, ""
        n, layer = r.split("|", 1)
        return int(n), layer

    def cam_pose(self, sc, opt):
        c, r, zmin = self.geo
        az, el, focal, df = sc["cam"]
        el = el + opt["height"]
        fov = math.degrees(2 * math.atan(36.0 / (2 * focal)))
        dist = r * 1.25 / math.tan(math.radians(fov / 2)) * df * opt["dist"]
        ct = (c[0], c[1], zmin + (c[2] - zmin) * 0.9)
        return _sph(ct, az, el, dist), ct, focal

    def cam_look(self, sc, opt):
        ev = sc["ev"] + opt["ev"]
        blur = opt["blur"]
        return float(ev), float(fnum_from_blur(blur) if blur > 0 else 16.0), blur > 0, bool(sc["tilt"])

    def build(self, sc, opt):
        """opt: bright, kelvin, dist, height, refl, ev, blur, cam, layout, floor, env, render"""
        box, n = self.bbox()
        if box is None:
            box = (-50, -50, 0, 50, 50, 100)
        c = ((box[0] + box[3]) / 2, (box[1] + box[4]) / 2, (box[2] + box[5]) / 2)
        r = max(1.0, max(box[3] - box[0], box[4] - box[1], box[5] - box[2]) / 2.0)
        zmin = box[2]
        self.geo = (c, r, zmin)
        made = {"light": 0, "cam": 0, "floor": 0, "env": "", "render": ""}
        if not self.e.ok:
            made["light"] = len(sc["lights"]) + (1 if sc["env"][0] == "sun" else 0)
            made["cam"] = 1 if opt["cam"] else 0
            made["floor"] = 1 if opt["floor"] and sc["floor"][0] != "none" else 0
            made["env"] = {"bg": "배경색", "sun": "태양+하늘"}.get(sc["env"][0], "") if opt["env"] else ""
            made["light"] = len(sc["lights"]) + (1 if sc["env"][0] == "sun" else 0)
            made["render"] = "Bucket · Max subdivs %d · %dx%d" % (MAX_SUBDIVS, RENDER_W, RENDER_H) if opt["render"] else ""
            self.fake_n = made["light"] + made["cam"] + made["floor"]
            return made
        P = lambda t: rt.Point3(float(t[0]), float(t[1]), float(t[2]))
        tgt = P(c)
        for kind, az, el, df, sf, mult, k, nm in sc["lights"]:
            pos = _sph(c, az, el, r * df)
            rt.SIMOri_scLight(kind, P(pos), tgt, float(mult), float(k), float(r * sf), float(r * sf * (3.0 if sf < 0.4 else 1.0)), nm,
                              float(opt["bright"]), float(opt["kelvin"]))
            made["light"] += 1
        if sc.get("neon"):
            rt.execute('(local ls = for o in (SIMOri_scNodes()) where (findString o.name "네온") != undefined collect o; '
                       'local cs = #(color 255 60 180, color 40 230 220); for i = 1 to ls.count do (try (ls[i].color_mode = 0; ls[i].color = cs[amin i 2]) catch ()))')
        if opt["env"]:
            env = sc["env"]
            if env[0] == "bg":
                rt.SIMOri_scBackground(rt.Color(*env[1]))
                made["env"] = "배경색"
            elif env[0] == "sun":
                rt.SIMOri_scSun(P(_sph(c, env[1], env[2], r * 30)), tgt, float(env[3]), float(opt["bright"]))
                made["env"] = "태양+하늘"
                made["light"] += 1
        if opt["floor"] and sc["floor"][0] != "none":
            kind, col, refl, gloss = sc["floor"]
            if kind == "cyc":
                verts, faces = cyc_mesh(c, r, zmin, sc["cam"][0])
            else:
                s = r * 40
                verts = [(c[0] - s, c[1] - s, zmin), (c[0] + s, c[1] - s, zmin), (c[0] + s, c[1] + s, zmin), (c[0] - s, c[1] + s, zmin)]
                faces = [(1, 2, 3), (1, 3, 4)]
            rt.SIMOri_scMesh("바닥" if kind == "plane" else "무한배경", [P(v) for v in verts], [P(f) for f in faces], rt.Color(*col), float(refl), float(gloss))
            if opt["refl"] != 1.0:
                rt.SIMOri_scLive(float(opt["bright"]), float(opt["kelvin"]), float(opt["refl"]))
            made["floor"] = 1
        if opt["cam"]:
            pos, ct, focal = self.cam_pose(sc, opt)
            ev, fnum, dof, tilt = self.cam_look(sc, opt)
            rt.SIMOri_scCamera(P(pos), P(ct), float(focal), ev, fnum, dof, tilt)
            made["cam"] = 1
        if opt["render"]:
            ok = str(rt.SIMOri_scRender(RENDER_W, RENDER_H, MAX_SUBDIVS)) == "1"
            made["render"] = "Bucket · Max subdivs %d · %dx%d" % (MAX_SUBDIVS, RENDER_W, RENDER_H) + ("" if ok else " (샘플러 일부 못 바꿈)")
        if opt["layout"]:
            rt.SIMOri_scLayout()
        rt.redrawViews()
        return made

    def live(self, sc, opt):
        """확정 전: 만든 씬에 슬라이더 값을 바로 반영"""
        if not self.e.ok or not self.geo:
            return
        rt.SIMOri_scLive(float(opt["bright"]), float(opt["kelvin"]), float(opt["refl"]))
        if opt["cam"]:
            P = lambda t: rt.Point3(float(t[0]), float(t[1]), float(t[2]))
            pos, ct, focal = self.cam_pose(sc, opt)
            ev, fnum, dof, tilt = self.cam_look(sc, opt)
            rt.SIMOri_scCamSet(P(pos), P(ct), ev, fnum, dof, tilt)


class SceneDelegate(QtWidgets.QStyledItemDelegate):
    """씬 카드: 분위기 색 + 위에서 본 조명 배치 그림"""

    def __init__(self, view):
        super().__init__(view)
        self.view = view

    def sizeHint(self, option, index):
        return self.view.gridSize()

    def paint(self, p, option, index):
        sc = index.data(ROLE_P)
        if not sc:
            return
        g = self.view.gridSize()
        r = QtCore.QRect(option.rect.left() + GAP // 2, option.rect.top() + GAP // 2, g.width() - GAP, g.height() - GAP)
        on = bool(option.state & QtWidgets.QStyle.State_Selected)
        hover = bool(option.state & QtWidgets.QStyle.State_MouseOver)
        p.save()
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setPen(QtGui.QPen(QtGui.QColor(C["lime"]), 2) if on else QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor(C["cardOn"] if (on or hover) else C["card"]))
        p.drawRoundedRect(QtCore.QRectF(r).adjusted(1, 1, -1, -1), 12, 12)
        img = QtCore.QRectF(r.left() + 5, r.top() + 5, r.width() - 10, int((r.width() - 10) * 0.5))
        grad = QtGui.QLinearGradient(img.topLeft(), img.bottomLeft())
        grad.setColorAt(0, QtGui.QColor(sc["mood"][0]))
        grad.setColorAt(1, QtGui.QColor(sc["mood"][1]))
        path = QtGui.QPainterPath()
        path.addRoundedRect(img, 9, 9)
        p.fillPath(path, grad)
        p.setClipPath(path)
        # 바닥
        fy = img.top() + img.height() * 0.68
        dark = QtGui.QColor(sc["mood"][1]).lightness() < 110
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor(255, 255, 255, 30) if dark else QtGui.QColor(0, 0, 0, 25))
        p.drawRect(QtCore.QRectF(img.left(), fy, img.width(), img.bottom() - fy))
        # 대상
        cx, cy = img.center().x(), fy
        p.setBrush(QtGui.QColor(30, 30, 30) if not dark else QtGui.QColor(200, 200, 200))
        p.drawRoundedRect(QtCore.QRectF(cx - 9, cy - 30, 18, 30), 3, 3)
        p.setBrush(QtGui.QColor(C["lime"]))
        p.drawRect(QtCore.QRectF(cx - 9, cy - 18, 18, 2.5))
        # 조명 (정면에서 본 위치)
        for kind, az, el, df, sf, mult, k, nm in sc["lights"]:
            if kind == "dome":
                continue
            x = cx + math.sin(math.radians(az)) * img.width() * 0.38
            y = max(img.top() + 8, cy - 30 - math.sin(math.radians(el)) * img.height() * 0.42)
            col = QtGui.QColor("#FFF2B0") if k and k < 5000 else QtGui.QColor("#FFFFFF")
            if k == 0:
                col = QtGui.QColor("#FF5ABE") if az > 0 else QtGui.QColor("#3FE6DC")
            p.setBrush(col)
            w = max(6, min(26, sf * 14))
            p.drawRoundedRect(QtCore.QRectF(x - w / 2, y - 3, w, 6), 2, 2)
        if sc["env"][0] == "sun":
            x = cx + math.sin(math.radians(sc["env"][1])) * img.width() * 0.4
            y = img.top() + img.height() * (0.65 - 0.55 * math.sin(math.radians(sc["env"][2])))
            p.setBrush(QtGui.QColor("#FFE38A"))
            p.drawEllipse(QtCore.QPointF(x, y), 8, 8)
        p.setClipping(False)
        fs = QtGui.QFont(option.font)
        fms = QtGui.QFontMetrics(fs)
        p.setFont(fs)
        tag = QtCore.QRectF(img.left() + 4, img.top() + 4, fms.horizontalAdvance(sc["cat"]) + 10, fms.height() + 2)
        p.setBrush(QtGui.QColor(0, 0, 0, 140))
        p.drawRoundedRect(tag, 5, 5)
        p.setPen(QtGui.QColor("#EDEDED"))
        p.drawText(tag, QtCore.Qt.AlignCenter, sc["cat"])
        if on:
            cc = QtCore.QRectF(img.right() - 26, img.bottom() - 26, 22, 22)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(QtGui.QColor(C["lime"]))
            p.drawEllipse(cc)
            p.setPen(QtGui.QPen(QtGui.QColor("#1E1E1E"), 2.2))
            p.drawPolyline([QtCore.QPointF(cc.left() + 6, cc.center().y()), QtCore.QPointF(cc.left() + 10, cc.bottom() - 7), QtCore.QPointF(cc.right() - 5, cc.top() + 7)])
        fn = QtGui.QFont(option.font)
        fn.setBold(True)
        fmn = QtGui.QFontMetrics(fn)
        y = int(img.bottom()) + 7
        p.setFont(fn)
        p.setPen(QtGui.QColor(C["text"]))
        nl = len(sc["lights"]) + (1 if sc["env"][0] == "sun" else 0)
        info = ("조명 %d" % nl) if nl else "기본 셋팅"
        iw = fms.horizontalAdvance(info)
        p.drawText(QtCore.QRect(r.left() + 8, y, r.width() - 22 - iw, fmn.height()), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter,
                   fmn.elidedText(sc["name"], QtCore.Qt.ElideRight, r.width() - 22 - iw))
        p.setFont(fs)
        p.setPen(QtGui.QColor(C["muted"]))
        p.drawText(QtCore.QRect(r.right() - 8 - iw, y, iw, fmn.height()), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, info)
        p.restore()


class SceneGrid(Grid):
    def __init__(self):
        super().__init__({}, set())
        self.setItemDelegate(SceneDelegate(self))

    def relayout(self):
        w = self.viewport().width() - 2
        cw = max(170, w // self.COLS)
        fn = QtGui.QFont(self.font())
        fn.setBold(True)
        size = QtCore.QSize(cw, 5 + int((cw - GAP - 10) * 0.5) + 7 + QtGui.QFontMetrics(fn).height() + 9 + GAP)
        if size != self._last:
            self._last = size
            self.setGridSize(size)


class ScenePage(QtWidgets.QWidget):
    """씬 만들기 → (확정 전) 슬라이더로 실시간 조절 → 씬 확정하기"""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.se = SceneEngine(win.engine)
        self.cur = None
        self.live_scene = None   # 확정 전 조절 중인 씬
        h = QtWidgets.QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        h.addWidget(self._main(), 1)
        h.addWidget(self._side())
        self.liveTimer = QtCore.QTimer(self)
        self.liveTimer.setSingleShot(True)
        self.liveTimer.timeout.connect(self.push_live)
        self.set_live(None)

    def _main(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        v.setContentsMargins(14, 12, 8, 0)
        v.setSpacing(9)
        self.target = TargetBox(self.win, "1. 씬을 맞출 오브젝트나 그룹을 선택하세요.")
        self.target.changed.connect(self.refresh_target)
        v.addWidget(self.target)
        info = QtWidgets.QHBoxLayout()
        self.objChip = label("", muted=True)
        info.addWidget(self.objChip)
        info.addStretch(1)
        self.vrayChip = QtWidgets.QLabel()
        info.addWidget(self.vrayChip)
        v.addLayout(info)
        r2 = QtWidgets.QHBoxLayout()
        r2.setSpacing(6)
        r2.addWidget(label("2. 씬", muted=True))
        self.catGroup = QtWidgets.QButtonGroup(self)
        for i, name in enumerate(["전체"] + SCENE_CATS):
            n = len(SCENES) if name == "전체" else sum(1 for s in SCENES if s["cat"] == name)
            c = chip("%s %d" % (name, n))
            c.setProperty("cat", name)
            self.catGroup.addButton(c, i)
            r2.addWidget(c)
            if i == 0:
                c.setChecked(True)
        self.catGroup.idClicked.connect(self.filter)
        r2.addStretch(1)
        v.addLayout(r2)
        self.grid = SceneGrid()
        self.grid.currentItemChanged.connect(lambda cur, prev: self.pick(cur))
        self.grid.itemDoubleClicked.connect(lambda it: self.main_action())
        v.addWidget(self.grid, 1)
        return w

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
        inner.setObjectName("inner2")
        inner.setStyleSheet("QWidget#inner2{background:%s;}" % C["bg"])
        v = QtWidgets.QVBoxLayout(inner)
        v.setContentsMargins(14, 12, 14, 14)
        v.setSpacing(9)
        self.pName = label("", bold=True, size=4)
        v.addWidget(self.pName)
        self.pDesc = QtWidgets.QLabel()
        self.pDesc.setWordWrap(True)
        self.pDesc.setStyleSheet("color:#C8C8C8;")
        v.addWidget(self.pDesc)
        self.pParts = label("", muted=True)
        self.pParts.setWordWrap(True)
        v.addWidget(self.pParts)
        self.liveBox = QtWidgets.QLabel()
        self.liveBox.setWordWrap(True)
        self.liveBox.setStyleSheet("background:#4F4B22;border:1px solid %s;border-radius:10px;padding:6px 8px;color:#FFF7B0;" % C["yellow"])
        v.addWidget(self.liveBox)
        v.addSpacing(4)
        v.addWidget(label("3. 간단 조절", bold=True))
        self.kBright = Knob("밝기", "어둡게", "밝게", lambda x: "%d %%" % x, (30, 200), 100)
        self.kTemp = Knob("색온도", "따뜻하게", "차갑게", lambda x: ("%+dK" % x) if x else "그대로", (-2000, 2000), 0)
        self.kEv = Knob("노출 보정", "어둡게", "밝게", lambda x: ("%+.1f 스톱" % (x / 10.0)) if x else "그대로", (-30, 30), 0)
        self.kBlur = Knob("배경 흐림", "없음", "많이", lambda x: ("f/%.1f" % fnum_from_blur(x)) if x else "없음", (0, 100), 0)
        self.kDist = Knob("카메라 거리", "가깝게", "멀게", lambda x: "%d %%" % x, (60, 170), 100)
        self.kHeight = Knob("카메라 높이", "낮게", "높게", lambda x: ("%+d°" % x) if x else "그대로", (-15, 35), 0)
        self.kRefl = Knob("바닥 반사", "없음", "거울", lambda x: "%d %%" % x, (0, 200), 100)
        self.knobs = (self.kBright, self.kTemp, self.kEv, self.kBlur, self.kDist, self.kHeight, self.kRefl)
        for k in self.knobs:
            v.addWidget(k)
            k.s.valueChanged.connect(self.knob_moved)
        v.addSpacing(4)
        v.addWidget(label("만들 것", bold=True))
        box = QtWidgets.QFrame()
        box.setObjectName("box")
        bv = QtWidgets.QVBoxLayout(box)
        bv.setContentsMargins(10, 8, 10, 8)
        self.ckCam = QtWidgets.QCheckBox("카메라 (3ds Max Physical Camera)")
        self.ckLayout = QtWidgets.QCheckBox("만든 뒤 4분할 화면으로")
        self.ckLayout.setToolTip("왼쪽 위 Top · 오른쪽 위 만든 카메라 · 왼쪽 아래 Left · 오른쪽 아래 Perspective")
        self.ckFloor = QtWidgets.QCheckBox("바닥 · 무한 배경 (Editable Poly)")
        self.ckEnv = QtWidgets.QCheckBox("배경색 · 하늘 (환경)")
        self.ckRender = QtWidgets.QCheckBox("렌더 설정 (Bucket · Max subdivs %d · %d×%d)" % (MAX_SUBDIVS, RENDER_W, RENDER_H))
        for c in (self.ckCam, self.ckLayout, self.ckFloor, self.ckEnv, self.ckRender):
            c.setChecked(True)
            bv.addWidget(c)
        self.ckLayout.setStyleSheet("margin-left:20px;")
        self.ckCam.toggled.connect(self.ckLayout.setEnabled)
        v.addWidget(box)
        self.checks = (self.ckCam, self.ckLayout, self.ckFloor, self.ckEnv, self.ckRender)
        note = label("조절 중인 씬은 레이어 'SIMOri_씬', 확정한 씬은 'SIMOri_씬_확정 …' 에 들어갑니다. 장면의 다른 오브젝트·재질은 건드리지 않습니다.", muted=True)
        note.setWordWrap(True)
        v.addWidget(note)
        v.addStretch(1)
        sc.setWidget(inner)
        outer.addWidget(sc, 1)
        foot = QtWidgets.QFrame()
        foot.setObjectName("foot")
        fv = QtWidgets.QVBoxLayout(foot)
        fv.setContentsMargins(14, 10, 14, 8)
        fv.setSpacing(6)
        self.summary = label("", muted=True)
        self.summary.setWordWrap(True)
        fv.addWidget(self.summary)
        self.mainBtn = QtWidgets.QPushButton()
        self.mainBtn.setObjectName("apply")
        self.mainBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.mainBtn.clicked.connect(self.main_action)
        fv.addWidget(self.mainBtn)
        row = QtWidgets.QHBoxLayout()
        self.clrBtn = QtWidgets.QPushButton("씬 지우기")
        self.clrBtn.setObjectName("link")
        self.clrBtn.setCursor(QtCore.Qt.PointingHandCursor)
        self.clrBtn.setToolTip("확정 전 씬의 조명·카메라·바닥을 지우고 배경·노출·렌더 설정·출력 크기를 만들기 전으로 돌립니다.")
        self.clrBtn.clicked.connect(self.clear)
        row.addWidget(self.clrBtn)
        row.addStretch(1)
        fv.addLayout(row)
        outer.addWidget(foot)
        return fr

    # ---- 상태 -------------------------------------------------------------
    def set_live(self, sc):
        self.live_scene = sc
        on = sc is not None
        self.mainBtn.setText("4. 씬 확정하기" if on else "4. 씬 만들기")
        self.mainBtn.setStyleSheet(("QPushButton#apply{background:%s;}" % C["yellow"]) if on else "")
        self.mainBtn.setToolTip("지금 상태로 고정합니다. 확정한 뒤에는 슬라이더로 바뀌지 않고 '씬 지우기'도 되지 않습니다." if on else "")
        self.clrBtn.setEnabled(on)
        for c in self.checks:
            c.setEnabled(not on and (c is not self.ckLayout or self.ckCam.isChecked()))
        if on:
            self.liveBox.setText("<b>조절 중 · '%s'</b><br>슬라이더를 움직이면 만든 조명·카메라·바닥에 바로 반영됩니다. 다른 씬 카드를 고르면 그 씬으로 바뀝니다. 다 맞으면 <b>4. 씬 확정하기</b>." % sc["name"])
            self.liveBox.show()
        else:
            self.liveBox.hide()

    def showEvent(self, e):
        super().showEvent(e)
        self.refresh_target()
        if self.grid.count() == 0:
            self.filter()

    def select_targets(self):
        hs = self.target.handles()
        if hs:
            self.win.engine.select_handles(hs)
        elif self.win.engine.ok:
            rt.clearSelection()
        return hs

    def refresh_target(self):
        hs = self.select_targets()
        box, n = self.se.bbox()
        if box is None:
            self.objChip.setText("장면에 형상이 없어 기본 크기로 만듭니다.")
        else:
            size = max(box[3] - box[0], box[4] - box[1], box[5] - box[2])
            self.objChip.setText("%s 크기에 맞춰 만듭니다 · 오브젝트 %d개 · 크기 %.0f" % ("넣은 대상" if hs else "대상이 없어 장면 전체", n, size))
        vr = self.se.has_vray()
        isv = self.se.renderer_is_vray()
        self.vrayChip.setText("<span style='color:%s'>●</span> V-Ray %s" % (C["lime"] if vr else C["err"], ("렌더러 사용 중" if isv else "설치됨 · 렌더러는 다른 것") if vr else "없음"))
        self.mainBtn.setEnabled(vr)

    def filter(self, *a):
        b = self.catGroup.checkedButton()
        cat = b.property("cat") if b else "전체"
        keep = self.cur["id"] if self.cur else None
        self.grid.setUpdatesEnabled(False)
        self.grid.blockSignals(True)
        self.grid.clear()
        sel = 0
        rows = [s for s in SCENES if cat == "전체" or s["cat"] == cat]
        for i, s in enumerate(rows):
            it = QtWidgets.QListWidgetItem()
            it.setData(ROLE_P, s)
            it.setToolTip("%s\n%s\n두 번 누르면 바로 만들기" % (s["name"], s["desc"]))
            self.grid.addItem(it)
            if s["id"] == keep:
                sel = i
        self.grid.blockSignals(False)
        self.grid.scrollToTop()
        self.grid.setUpdatesEnabled(True)
        if rows:
            self.grid.setCurrentRow(sel)
            self.pick(self.grid.currentItem())

    def pick(self, item):
        if item is None:
            return
        s = item.data(ROLE_P)
        changed = self.cur is None or self.cur["id"] != s["id"]
        self.cur = s
        self.pName.setText("2. " + s["name"])
        self.pDesc.setText(s["desc"])
        nl = len(s["lights"]) + (1 if s["env"][0] == "sun" else 0)
        floor = {"cyc": "무한 배경", "plane": "바닥", "none": "없음"}[s["floor"][0]]
        env = {"bg": "배경색", "sun": "태양 + 하늘(VRaySky)"}.get(s["env"][0], "배경 그대로")
        lights = ", ".join(l[7] for l in s["lights"]) + (", 태양" if s["env"][0] == "sun" else "")
        extra = " · 세로선 보정" if s["tilt"] else ""
        ltxt = ("조명 %d (%s)" % (nl, lights.strip(", "))) if nl else "조명 없음 (장면 조명 그대로)"
        self.pParts.setText("%s\n카메라 %dmm · 노출 %.0f EV%s · %s · %s" % (ltxt, s["cam"][2], s["ev"], extra, floor, env))
        self.summary.setText("%s · 카메라 1 · %s · %s · 렌더 %d×%d" % (("조명 %d" % nl) if nl else "조명 없음", floor, env, RENDER_W, RENDER_H))
        if changed:
            self.kBlur.set(s["dof"])
            if self.live_scene is not None and self.live_scene["id"] != s["id"]:
                self.build(replace_live=True)

    def opts(self):
        return dict(bright=self.kBright.value() / 100.0, kelvin=self.kTemp.value(), ev=-self.kEv.value() / 10.0, blur=self.kBlur.value(),
                    dist=self.kDist.value() / 100.0, height=self.kHeight.value(), refl=self.kRefl.value() / 100.0,
                    cam=self.ckCam.isChecked(), layout=self.ckLayout.isChecked() and self.ckCam.isChecked(),
                    floor=self.ckFloor.isChecked(), env=self.ckEnv.isChecked(), render=self.ckRender.isChecked())

    # ---- 동작 -------------------------------------------------------------
    def main_action(self):
        if self.live_scene is not None:
            self.confirm()
        else:
            self.build()

    def build(self, replace_live=False):
        if not self.cur:
            return
        if not self.se.has_vray():
            self.win.say("V-Ray 가 없어 씬을 만들 수 없습니다.", "경고", "씬")
            return
        opt = self.opts()
        if opt["render"] and not replace_live and not self.se.renderer_is_vray():
            q = QtWidgets.QMessageBox.question(self, "SIMOri", "지금 렌더러가 V-Ray 가 아닙니다.\nV-Ray 로 바꾸고 렌더 설정(Bucket · Max subdivs %d · %d×%d)을 맞출까요?\n\n'아니오' 를 누르면 렌더 설정은 그대로 두고 씬만 만듭니다." % (MAX_SUBDIVS, RENDER_W, RENDER_H))
            if q == QtWidgets.QMessageBox.Yes:
                if not self.se.switch_vray():
                    self.win.say("V-Ray 렌더러로 바꾸지 못했습니다. 렌더 설정은 건너뜁니다.", "경고", "씬")
                    opt["render"] = False
            else:
                opt["render"] = False
        t0 = datetime.datetime.now()
        self.select_targets()
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            # 조절 중인 씬은 바꿔 끼운다 (배경·렌더 설정 되돌릴 값은 처음 것을 그대로 둔다)
            removed = self.se.clear(restore=False) if self.live_scene is not None else 0
            made = self.se.build(self.cur, opt)
        except Exception as e:
            QtWidgets.QApplication.restoreOverrideCursor()
            self.win.say("씬 만들기 중 오류: %s" % e, "오류", "씬")
            return
        QtWidgets.QApplication.restoreOverrideCursor()
        parts = ["조명 %d" % made["light"]] if made["light"] else ["조명 없음"]
        if made["cam"]:
            parts.append("피지컬 카메라")
        if made["floor"]:
            parts.append("바닥(Poly)")
        if made["env"]:
            parts.append(made["env"])
        if made["render"]:
            parts.append("렌더 " + made["render"])
        self.set_live(self.cur)
        self.win.say("씬 '%s' %s · %s (%.1fs) · 슬라이더로 맞춘 뒤 '씬 확정하기'" % (self.cur["name"], "로 바꿈" if removed else "만들기", ", ".join(parts),
                                                                          (datetime.datetime.now() - t0).total_seconds()), "정보", "씬")

    def knob_moved(self, *a):
        if self.live_scene is not None:
            self.liveTimer.start(40)   # 끄는 동안 짧게 모아서 반영

    def push_live(self):
        if self.live_scene is None:
            return
        try:
            self.se.live(self.live_scene, self.opts())
        except Exception as e:
            self.win.say("실시간 조절 중 오류: %s" % e, "오류", "씬")

    def confirm(self):
        sc = self.live_scene
        if sc is None:
            return
        n, layer = self.se.confirm(sc["name"])
        self.set_live(None)
        o = self.opts()
        self.win.say("씬 '%s' 확정 · %d개를 레이어 '%s' 에 고정했습니다 (밝기 %d%%, 노출 보정 %+.1f, 흐림 %s)" % (
            sc["name"], n, layer, o["bright"] * 100, self.kEv.value() / 10.0, ("f/%.1f" % fnum_from_blur(o["blur"])) if o["blur"] else "없음"), "정보", "씬")

    def clear(self):
        if self.live_scene is None:
            return
        n = self.se.clear(restore=True)
        self.set_live(None)
        self.win.say("조절 중인 씬을 지웠습니다 (%d개) · 배경·노출·렌더 설정·출력 크기를 만들기 전으로 돌렸습니다. Ctrl+Z 로 되살릴 수 있습니다." % n, "정보", "씬")


# --------------------------------------------------------------------------
# 4) 로그 창
# --------------------------------------------------------------------------
class LogWindow(QtWidgets.QWidget):
    def __init__(self, win):
        super().__init__(win, QtCore.Qt.Window)
        self.win = win
        self.rows, self.shown, self.sel = [], [], None
        self.setObjectName("SIMOri")
        self.setWindowTitle("SIMOri 시모리 - 로그  v" + VERSION)
        self.setFont(win.font())
        self.setStyleSheet(QSS)
        self.resize(980, 640)
        v = QtWidgets.QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        top = QtWidgets.QFrame()
        top.setObjectName("ltop")
        top.setStyleSheet("QFrame#ltop{border-bottom:1px solid %s;}" % C["line"])
        h = QtWidgets.QHBoxLayout(top)
        h.setContentsMargins(12, 10, 12, 10)
        h.setSpacing(6)
        self.lv = QtWidgets.QButtonGroup(self)
        self.lvBtns = []
        for i, (t, col) in enumerate((("전체", "#DDDDDD"), ("정보", C["lime"]), ("경고", C["warn"]), ("오류", C["err"]))):
            b = chip(t)
            b.setProperty("lv", t)
            self.lv.addButton(b, i)
            self.lvBtns.append((b, t, col))
            h.addWidget(b)
            if i == 0:
                b.setChecked(True)
        self.lv.idClicked.connect(self.fill)
        h.addSpacing(4)
        h.addWidget(vline())
        h.addSpacing(4)
        self.day = QtWidgets.QComboBox()
        self.day.currentIndexChanged.connect(self.reload)
        h.addWidget(self.day)
        h.addStretch(1)
        self.find = QtWidgets.QLineEdit()
        self.find.setPlaceholderText("로그 찾기")
        self.find.setClearButtonEnabled(True)
        self.find.setFixedWidth(200)
        self.find.textChanged.connect(self.fill)
        h.addWidget(self.find)
        v.addWidget(top)

        self.table = QtWidgets.QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["시각", "종류", "분류", "내용"])
        self.table.verticalHeader().hide()
        self.table.setShowGrid(False)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setWordWrap(False)
        hh = self.table.horizontalHeader()
        hh.setDefaultAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        hh.setSectionResizeMode(3, QtWidgets.QHeaderView.Stretch)
        for i, w in enumerate((84, 64, 84)):
            self.table.setColumnWidth(i, w)
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.itemSelectionChanged.connect(self.show_detail)
        v.addWidget(self.table, 1)

        self.detail = QtWidgets.QFrame()
        self.detail.setObjectName("det")
        self.detail.setStyleSheet("QFrame#det{background:#4A3434;border:1px solid %s;border-radius:10px;}" % C["err"])
        dv = QtWidgets.QHBoxLayout(self.detail)
        dv.setContentsMargins(12, 8, 8, 8)
        self.detailLbl = QtWidgets.QLabel()
        self.detailLbl.setWordWrap(True)
        self.detailLbl.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        dv.addWidget(self.detailLbl, 1)
        cp = QtWidgets.QPushButton("오류 보고용 복사")
        cp.setCursor(QtCore.Qt.PointingHandCursor)
        cp.clicked.connect(self.copy_report)
        dv.addWidget(cp)
        wrap = QtWidgets.QWidget()
        wl = QtWidgets.QVBoxLayout(wrap)
        wl.setContentsMargins(12, 6, 12, 6)
        wl.addWidget(self.detail)
        self.detailWrap = wrap
        wrap.hide()
        v.addWidget(wrap)

        foot = QtWidgets.QFrame()
        foot.setObjectName("status")
        fh = QtWidgets.QHBoxLayout(foot)
        fh.setContentsMargins(12, 6, 12, 6)
        self.pathLbl = label("", muted=True)
        fh.addWidget(self.pathLbl, 1)
        for t, fn in (("로그 폴더 열기", self.open_dir), ("전체 복사", self.copy_all), ("지우기", self.clear)):
            b = QtWidgets.QPushButton(t)
            b.setCursor(QtCore.Qt.PointingHandCursor)
            b.clicked.connect(fn)
            fh.addWidget(b)
        v.addWidget(foot)
        Bus.inst().logged.connect(self.on_logged)

    def fill_days(self):
        self.day.blockSignals(True)
        self.day.clear()
        days = []
        try:
            for fn in sorted(os.listdir(log_dir()), reverse=True):
                if fn.startswith("simori_") and fn.endswith(".log"):
                    days.append(datetime.datetime.strptime(fn[7:15], "%Y%m%d").date())
        except Exception:
            pass
        today = datetime.date.today()
        if today not in days:
            days.insert(0, today)
        for d in days:
            self.day.addItem("오늘" if d == today else d.strftime("%m월 %d일"), d)
        self.day.blockSignals(False)
        self.reload()

    def cur_day(self):
        return self.day.currentData() or datetime.date.today()

    def reload(self, *a):
        self.rows = read_log(self.cur_day())
        self.pathLbl.setText("%s · 30일 보관" % log_path(self.cur_day()))
        self.fill()

    def on_logged(self):
        if self.isVisible() and self.cur_day() == datetime.date.today():
            self.reload()

    def fill(self, *a):
        b = self.lv.checkedButton()
        lv = b.property("lv") if b else "전체"
        q = self.find.text().strip()
        counts = {t: sum(1 for r in self.rows if r[1] == t) for t in LEVELS}
        for btn, t, col in self.lvBtns:
            n = len(self.rows) if t == "전체" else counts[t]
            btn.setText("●  %s %d" % (t, n))
            btn.setStyleSheet("QPushButton#chip{color:%s;}" % col)
        self.shown = [r for r in self.rows if (lv == "전체" or r[1] == lv) and (not q or q in r[3] or q in r[2])]
        self.table.setRowCount(len(self.shown))
        for i, r in enumerate(self.shown):
            for j, val in enumerate(r):
                it = QtWidgets.QTableWidgetItem(val)
                if j == 1:
                    it.setForeground(QtGui.QBrush(QtGui.QColor({"정보": C["lime"], "경고": C["warn"], "오류": C["err"]}.get(val, C["text"]))))
                    f = it.font()
                    f.setBold(True)
                    it.setFont(f)
                elif j != 3:
                    it.setForeground(QtGui.QBrush(QtGui.QColor(C["muted"])))
                if r[1] == "오류":
                    it.setBackground(QtGui.QBrush(QtGui.QColor("#4A3434")))
                it.setToolTip(r[3])
                self.table.setItem(i, j, it)
        self.table.scrollToBottom()

    def show_detail(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows or rows[0].row() >= len(self.shown):
            self.detailWrap.hide()
            return
        r = self.shown[rows[0].row()]
        if r[1] == "오류":
            self.sel = r
            self.detailLbl.setText("<b style='color:%s'>오류 · %s</b> &nbsp; %s<br>%s" % (C["err"], r[2], r[0], r[3]))
            self.detailWrap.show()
        else:
            self.detailWrap.hide()

    def report_text(self, rows):
        head = "SIMOri v%s · %s · %s" % (VERSION, self.win.engine.env(), self.cur_day().isoformat())
        return head + "\n" + "\n".join("%s\t%s\t%s\t%s" % r for r in rows)

    def copy_report(self):
        if not self.sel:
            return
        i = self.rows.index(self.sel) if self.sel in self.rows else len(self.rows)
        QtWidgets.QApplication.clipboard().setText(self.report_text(self.rows[max(0, i - 6):i + 1]))
        self.win.say("오류 보고용 내용을 복사했습니다. 그대로 붙여 넣어 알려 주세요.", log=False)

    def copy_all(self):
        QtWidgets.QApplication.clipboard().setText(self.report_text(self.rows))
        self.win.say("로그 %d줄을 복사했습니다." % len(self.rows), log=False)

    def open_dir(self):
        if not open_folder(log_dir()):
            self.win.say("로그 폴더: " + log_dir(), log=False)

    def clear(self):
        d = self.cur_day()
        q = QtWidgets.QMessageBox.question(self, "SIMOri", "%s 로그를 지울까요?" % ("오늘" if d == datetime.date.today() else d.strftime("%m월 %d일")))
        if q == QtWidgets.QMessageBox.Yes:
            try:
                os.remove(log_path(d))
            except Exception:
                pass
            self.fill_days()
            self.win.update_counts()


# --------------------------------------------------------------------------
# 메인 창
# --------------------------------------------------------------------------
class SIMOriWindow(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, QtCore.Qt.Window)
        self.setObjectName("SIMOri")
        # 글꼴: 함께 설치한 Pretendard (없으면 맑은 고딕)
        fam = []
        for fn in ("Pretendard-Regular.otf", "Pretendard-Bold.otf"):
            fid = QtGui.QFontDatabase.addApplicationFont(os.path.join(HERE, "ui", fn))
            if fid >= 0:
                fam += QtGui.QFontDatabase.applicationFontFamilies(fid)
        f = QtGui.QFont(self.font())
        try:
            f.setFamilies(list(dict.fromkeys(fam + ["Malgun Gothic", "맑은 고딕"])))
        except AttributeError:
            f.setFamily(fam[0] if fam else "Malgun Gothic")
        f.setStyleStrategy(QtGui.QFont.PreferAntialias)
        f.setPointSizeF(max(9.5, f.pointSizeF()))
        self.setFont(f)
        logo = os.path.join(HERE, "ui", "logo.png")
        if os.path.isfile(logo):
            self.setWindowIcon(QtGui.QIcon(logo))
        self.setStyleSheet(QSS)
        self.resize(1300, 820)
        self.setMinimumSize(1180, 680)
        clean_logs()
        self.engine = Engine()
        self.rig = None
        self.update_ver = None
        self.logWin = None
        self.session_start = datetime.datetime.now().strftime("%H:%M:%S")

        data = json.load(open(os.path.join(HERE, "presets.json"), encoding="utf-8"))
        self.presets = data["presets"]
        self.pix = {pr["id"]: QtGui.QPixmap(os.path.join(HERE, pr["thumb"])) for pr in self.presets}

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._header())
        body = QtWidgets.QHBoxLayout()
        body.setSpacing(0)
        root.addLayout(body, 1)
        body.addWidget(self._rail())
        self.stack = QtWidgets.QStackedWidget()
        body.addWidget(self.stack, 1)
        root.addWidget(self._notice())
        root.addWidget(self._status())

        write_log("정보", "시작", "시모리 v%s · %s" % (VERSION, self.engine.env()))
        if IN_MAX and not self.engine.ok:
            self.say("엔진을 불러오지 못했습니다: " + self.engine.error, "오류", "시작")
        self.home = HomePage(self)
        self.editor = EditorPage(self)
        self.stack.addWidget(self.home)
        self.stack.addWidget(self.editor)
        self.scene = ScenePage(self)
        self.stack.addWidget(self.scene)
        self.home.refresh_target()
        self.home.filter()
        self.go(0)
        self.update_counts()
        Bus.inst().logged.connect(self.update_counts)
        QtCore.QTimer.singleShot(1500, self.auto_update_check)
        self.updTimer = QtCore.QTimer(self)
        self.updTimer.timeout.connect(self.auto_update_check)
        self.updTimer.start(30 * 60 * 1000)  # 창을 켜 둔 동안 30분마다 확인

    # ---- 맨 위 얇은 머리줄 (로고 · 이름) ---------------------------------------
    def _header(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("header")
        fr.setFixedHeight(30)
        h = QtWidgets.QHBoxLayout(fr)
        h.setContentsMargins(12, 0, 12, 0)
        h.setSpacing(8)
        logo = QtWidgets.QLabel()
        pm = QtGui.QPixmap(os.path.join(HERE, "ui", "logo.png"))
        if not pm.isNull():
            dpr = self.devicePixelRatioF() if hasattr(self, "devicePixelRatioF") else 1.0
            pm = pm.scaledToHeight(int(17 * dpr), QtCore.Qt.SmoothTransformation)
            pm.setDevicePixelRatio(dpr)
            logo.setPixmap(pm)
        h.addWidget(logo)
        h.addWidget(label("SIMOri", bold=True, size=1))
        h.addWidget(label("시모리", muted=True))
        h.addStretch(1)
        self.headerPage = label("", muted=True)
        h.addWidget(self.headerPage)
        return fr

    # ---- 왼쪽 메뉴 ------------------------------------------------------
    def _rail(self):
        fr = QtWidgets.QFrame()
        fr.setObjectName("rail")
        fr.setFixedWidth(78)
        v = QtWidgets.QVBoxLayout(fr)
        v.setContentsMargins(6, 10, 6, 10)
        v.setSpacing(4)
        st = self.style()
        self.railGroup = QtWidgets.QButtonGroup(self)
        items = [
            ("프리셋", "grid", 0),
            ("상세 편집", "sliders", 1),
            ("씬스틸러", "scene", 2),
            ("내 프리셋", "star", None),
            ("설정", "gear", None),
        ]
        for t, icon, page in items:
            b = QtWidgets.QToolButton()
            b.setObjectName("railBtn")
            b.setText(t)
            b.setIcon(line_icon(icon))
            b.setIconSize(QtCore.QSize(20, 20))
            b.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
            b.setFixedSize(66, 58)
            b.setCursor(QtCore.Qt.PointingHandCursor)
            b.setCheckable(True)
            if page is None:
                b.setEnabled(False)
                b.setToolTip(NEXT + (" 업데이트는 아래쪽 '업데이트' 버튼을 누르세요." if t == "설정" else ""))
            else:
                self.railGroup.addButton(b, page)
            v.addWidget(b, 0, QtCore.Qt.AlignHCenter)
        self.railGroup.idClicked.connect(self.go)
        v.addStretch(1)
        return fr

    def go(self, i):
        self.stack.setCurrentIndex(i)
        b = self.railGroup.button(i)
        if b:
            b.setChecked(True)
        name = ["프리셋", "상세 편집", "씬스틸러"][i]
        self.setWindowTitle("SIMOri 시모리 - %s  v%s" % (name, VERSION))
        if hasattr(self, "headerPage"):
            self.headerPage.setText(name)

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
        fr.setFixedHeight(30)
        h = QtWidgets.QHBoxLayout(fr)
        h.setContentsMargins(12, 0, 8, 0)
        h.setSpacing(10)
        self.dotLbl = dot(C["lime"])
        h.addWidget(self.dotLbl)
        self.statusLbl = label("프리셋을 고르고 4. 적용을 누르세요.", muted=True)
        h.addWidget(self.statusLbl, 1)
        self.warnBtn = QtWidgets.QPushButton()
        self.errBtn = QtWidgets.QPushButton()
        for b, col in ((self.warnBtn, C["warn"]), (self.errBtn, C["err"])):
            b.setObjectName("link")
            b.setStyleSheet("QPushButton#link{color:%s;}" % col)
            b.setCursor(QtCore.Qt.PointingHandCursor)
            b.setToolTip("이번에 창을 연 뒤 생긴 경고·오류입니다. 누르면 로그가 열립니다.")
            b.clicked.connect(self.open_log)
            h.addWidget(b)
        h.addWidget(vline(14))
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
        return fr

    def say(self, msg, level="정보", cat="화면", log=True):
        col = {"정보": C["lime"], "경고": C["warn"], "오류": C["err"]}.get(level, C["lime"])
        self.dotLbl.setStyleSheet("background:%s;border-radius:4px;" % col)
        self.statusLbl.setText(msg)
        self.statusLbl.setToolTip(msg)
        if log:
            write_log(level, cat, msg)

    def update_counts(self):
        rows = [r for r in read_log() if r[0] >= self.session_start]
        w = sum(1 for r in rows if r[1] == "경고")
        e = sum(1 for r in rows if r[1] == "오류")
        self.warnBtn.setText("▲ 경고 %d" % w)
        self.errBtn.setText("✕ 오류 %d" % e)
        self.warnBtn.setVisible(w > 0)
        self.errBtn.setVisible(e > 0)

    def open_log(self):
        if self.logWin is None:
            self.logWin = LogWindow(self)
        self.logWin.fill_days()
        self.logWin.show()
        self.logWin.raise_()
        self.logWin.activateWindow()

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
                write_log("정보", "업데이트", "새 버전 v%s 있음" % r[0])

    def manual_update(self):
        r = self.update_ver
        if not r:
            try:
                r = self.engine.check_update()
            except Exception:
                r = None
            if r is None:
                self.say("업데이트 서버에 연결하지 못했습니다. 인터넷 연결을 확인하세요.", "경고", "업데이트")
                return
            if not r[0]:
                self.say("최신 버전입니다. (v%s)" % VERSION, "정보", "업데이트")
                return
        ver, note = r
        q = QtWidgets.QMessageBox.question(self, "SIMOri", "시모리 v%s 을 설치할까요?\n\n%s\n장면에 적용한 키는 그대로 남습니다." % (ver, note))
        if q != QtWidgets.QMessageBox.Yes:
            return
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        ok = self.engine.install_update(ver)
        QtWidgets.QApplication.restoreOverrideCursor()
        if ok:
            write_log("정보", "업데이트", "v%s 설치 완료" % ver)
            QtWidgets.QMessageBox.information(self, "SIMOri", "v%s 을 설치했습니다.\n창을 닫았다가 툴바의 SIMOri 를 다시 누르세요." % ver)
            self.close()
        else:
            self.say("설치하지 못했습니다. 잠시 후 다시 시도하거나 .mzp 로 설치하세요.", "오류", "업데이트")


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
    app.setFont(QtGui.QFont("Noto Sans CJK KR", int(os.environ.get("FS", "9"))))  # 창에서 Pretendard 로 바뀜
    win = show()
    if len(sys.argv) > 1:  # 화면 캡처: simori_ui.py out.png [0|1|log]
        page = sys.argv[2] if len(sys.argv) > 2 else "0"

        def grab():
            target = win.logWin if page == "log" else win
            target.grab().save(sys.argv[1])
            app.quit()

        def prep():
            win.home.target.add_current()
            win.scene.target.add_current()
            if page in ("1", "log"):
                win.home.apply()
            if page == "m":
                win.home.kind.group.button(1).click()
            if page == "2":
                win.go(2)
                win.scene.build()
            if page == "1":
                win.go(1)
                win.editor.ctrl["dist"].setValue(180)
            if page == "log":
                win.say("[키 만들기] Part_017 처리 실패 · 이 부품만 건너뜀", "오류", "적용")
                win.say("V-Ray IPR 이 켜져 있음: 값을 조절할 때 느려질 수 있음", "경고", "렌더")
                win.open_log()
                win.logWin.table.selectRow(win.logWin.table.rowCount() - 2)
            QtCore.QTimer.singleShot(1200, grab)
        QtCore.QTimer.singleShot(600, prep)
    sys.exit(app.exec())
