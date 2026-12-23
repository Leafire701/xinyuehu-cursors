"""Registry of the seventeen standard Windows pointer roles in this theme."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import art


@dataclass(frozen=True)
class Role:
    registry: str           # value name under HKCU\\Control Panel\\Cursors
    zh: str
    en: str
    filename: str
    hotspot: tuple[int, int]
    draw: Callable[[int], "object"]
    frames: int = 1
    jiffies: int = 0         # 1/60 second units; 0 for a static .cur
    note: str = ""

    @property
    def animated(self) -> bool:
        return self.frames > 1

    @property
    def extension(self) -> str:
        return ".ani" if self.animated else ".cur"


def _static(fn):
    return lambda _frame: fn()


ROLES: list[Role] = [
    Role("Arrow", "正常选择", "Normal Select", "normal-select.ani", (4, 3),
         art.normal_frame, 16, 7, "朱金箭头 + 眨眼的心月狐头像，附带一点星芒"),
    Role("Help", "帮助选择", "Help Select", "help-select.ani", (4, 3),
         art.help_frame, 8, 8, "狐耳问号气泡轻轻浮动"),
    Role("AppStarting", "后台运行", "Working in Background", "working-in-background.ani", (4, 3),
         art.appstarting_frame, 8, 6, "箭头旁的金星环绕月牙旋转"),
    Role("Wait", "忙", "Busy", "busy.ani", (32, 32),
         art.wait_frame, 12, 5, "三条银白狐尾追逐赤色月轮，星点闪烁"),
    Role("Crosshair", "精确选择", "Precision Select", "precision-select.cur", (32, 32),
         _static(art.crosshair_frame), note="金线罗盘准星与红宝石中心"),
    Role("IBeam", "文本选择", "Text Select", "text-select.cur", (32, 32),
         _static(art.ibeam_frame), note="朱漆杖身、鎏金端帽与月牙徽记"),
    Role("NWPen", "手写", "Handwriting", "handwriting.cur", (6, 58),
         _static(art.nwpen_frame), note="蘸了朱砂的银毫狐尾笔"),
    Role("No", "不可用", "Unavailable", "unavailable.cur", (32, 32),
         _static(art.no_frame), note="狐耳禁制印章，斜杠下藏着一弯金月"),
    Role("SizeNS", "垂直调整大小", "Vertical Resize", "vertical-resize.cur", (32, 32),
         _static(lambda: art.resize_frame(90)), note="鎏金双头箭与红宝石轴心"),
    Role("SizeWE", "水平调整大小", "Horizontal Resize", "horizontal-resize.cur", (32, 32),
         _static(lambda: art.resize_frame(0)), note="鎏金双头箭与红宝石轴心"),
    Role("SizeNWSE", "沿对角线调整大小 1", "Diagonal Resize 1", "diagonal-resize-nwse.cur", (32, 32),
         _static(lambda: art.resize_frame(45)), note="左上至右下的鎏金双头箭"),
    Role("SizeNESW", "沿对角线调整大小 2", "Diagonal Resize 2", "diagonal-resize-nesw.cur", (32, 32),
         _static(lambda: art.resize_frame(-45)), note="左下至右上的鎏金双头箭"),
    Role("SizeAll", "移动", "Move", "move.cur", (32, 32),
         _static(art.sizeall_frame), note="四向罗盘星与金边赤玉徽章"),
    Role("UpArrow", "候选", "Alternate Select", "alternate-select.cur", (32, 4),
         _static(art.uparrow_frame), note="向上的朱金单箭头，箭杆上嵌着月牙"),
    Role("Hand", "链接选择", "Link Select", "link-select.ani", (27, 5),
         art.hand_frame, 8, 8, "带金月的白色狐爪手套，掌心星芒明灭"),
    Role("Pin", "位置选择", "Location Select", "location-select.cur", (32, 61),
         _static(art.pin_frame), note="朱漆狐耳定位伞与金月星徽"),
    Role("Person", "个人选择", "Person Select", "person-select.cur", (32, 32),
         _static(art.person_frame), note="酒红鎏金圆形像章中的心月狐"),
]

# Windows' own English resource names for documentation/readme tables.
ROLES_BY_REGISTRY = {role.registry: role for role in ROLES}

if __name__ == "__main__":
    for r in ROLES:
        print(f"{r.registry:12} {r.zh:12} {r.filename:32} {r.frames:2} x {r.jiffies or '-':>2}  hotspot={r.hotspot}")
    assert len(ROLES) == 17
    assert len({r.registry for r in ROLES}) == 17
    assert len({r.filename for r in ROLES}) == 17
