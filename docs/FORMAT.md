# Windows 光标文件格式备忘

本项目的 `src/cursor.py` 不依赖 Windows SDK 或 `winres`，直接写入标准文
件。这份笔记方便想改指针或移植编码器的人对照。

## 1. `.cur`（静态光标）

`.cur` 与 `.ico` 共享容器结构，只是 `idType` 从 1 变为 2；目录项里原本的
planes/bitcount 两个 WORD 在光标中改存热点 `x, y`。

```text
ICONDIR
  WORD  idReserved   = 0
  WORD  idType       = 2        ; 2 = cursor
  WORD  idCount      = 1
ICONDIRENTRY (16 bytes)
  BYTE  bWidth       = 64       ; 256 写 0
  BYTE  bHeight      = 64
  BYTE  bColorCount  = 0
  BYTE  bReserved    = 0
  WORD  wHotspotX
  WORD  wHotspotY
  DWORD dwBytesInRes
  DWORD dwImageOffset = 22
Image
  BITMAPINFOHEADER (40 bytes)
  XOR bitmap + AND mask
```

本项目使用 32 位未压缩 DIB（`biBitCount=32`, `biCompression=BI_RGB`）：

- `biHeight = 高度 × 2`，因为位图区含 XOR 彩图和 AND 掩码两层。
- XOR 像素是 **自底向上** 的 BGRA 每像素 4 字节。
- AND 掩码每像素 1 bit，行按 DWORD 对齐，**自底向上**；alpha 为 0 的像素
  对应 bit 置 1。32 位光标的主要透明信息来自 alpha 通道，AND 掩码保留用于
  旧接口/平面回退。
- 热点是最终光标图像上的逻辑坐标，必须在 64×64 画布内且落在可见图案上。

`src/check.py` 的 `decode_cur()` 是一个不依赖编码函数的最小独立解码器，会核
对头字段、字节数、尺寸、像素与热点。

## 2. `.ani`（动画光标）

`.ani` 是 RIFF 容器，表单类型 `ACON`：

```text
RIFF <size> ACON
  LIST <size> INFO
    INAM <size> "title\0"      ; 名称、作者、版权等元数据，可省略
    IART ...
    ICOP ...
  anih <36>
  rate <4 × n>                  ; 每帧停留时间，单位 1/60 秒（jiffies）
  seq  <4 × n>                  ; 播放顺序；0,1,2,…,n−1
  LIST <size> fram
    icon <len> <完整 .cur 字节>  ; 每帧一个 CUR，逐帧可带热点
    icon ...
```

`anih`（ANIHEADER）恰好 9 个 DWORD，共 36 字节：

| 字段 | 本项目的值 | 说明 |
| --- | --- | --- |
| `cbSizeOf` | 36 | 结构本身体积 |
| `cFrames` | n | 内嵌 icon 帧数量 |
| `cSteps` | n | 播放步数（这里每帧一步） |
| `cx`, `cy` | 0 | 图标式动画从每个 CUR 读尺寸 |
| `cBitCount`, `cPlanes` | 0 | 同上 |
| `JifRate` | 例如 7 | 默认每步 1/60 秒单位的时长 |
| `flags` | 1 | `AF_ICON`：frames 为完整 icon/cursor 文件 |

本项目还写入与 `cFrames` 相同长度的 `rate` 和 `seq`，便于播放器精确控制
节奏。每个 `icon` 块必须是完整的 `.cur`（含自己的 ICONDIR 与 DIB），而不是
裸像素。

| 动画 | 帧数 | 每帧 jiffies | 约合毫秒 | 循环时长 |
| --- | ---: | ---: | ---: | ---: |
| `normal-select.ani` | 16 | 7 | 116.7 | 1.87 s |
| `help-select.ani` | 8 | 8 | 133.3 | 1.07 s |
| `working-in-background.ani` | 8 | 6 | 100 | 0.80 s |
| `busy.ani` | 12 | 5 | 83.3 | 1.00 s |
| `link-select.ani` | 8 | 8 | 133.3 | 1.07 s |

`busy.ani` 的三条尾巴在视觉上每 120° 重合一次，因此源码让它在 12 帧里扫
过 120°（每帧 10°），从而得到 12 个真正不同的朝向，而不是四个朝向循环三
次。`src/check.py` 会统计去重后的实际帧数，防止「看起来在动、其实只是重复
同一张图」的假动画。

## 3. 踩坑记录

- **CUR 的目录项**：别照抄 ICO 的 planes/bitCount；光标这里放的是 x/y 热点。
- **高度翻倍**：`biHeight = h * 2`，否则 Windows 会把 AND 掩码误当成图像。
- **行序**：DIB 像素与掩码都必须倒序写，否则上下颠倒。
- **BGR 还是 RGB**：32 位 DIB 的字节顺序是 B,G,R,A。
- **奇数字节补位**：RIFF 子块长度必须为偶数，奇数长度后补一个零字节，但
  `size` 字段不包含这个补字节。
- **大小写与空格**：`seq ` 是四个字符，末尾有空格；`anih`/`rate`/`icon`/
  `LIST` 的标签区分大小写。
- **热点的更新一致性**：重定位热点时 `cursors.json`、`roles.py`、内置每帧
  `.cur` 的热点应一致；安装脚本只按清单复制文件，不重写二进制。

## 4. 兼容性验证

```python
import ctypes
h = ctypes.windll.user32.LoadCursorFromFileW(r"...\normal-select.ani")
assert h
```

`src/check.py` 在 Windows 上会对全部 17 个文件执行 `LoadCursorFromFileW`，
并验证 GIF 预览为无限循环。最终发布前还应在 Windows 10/11 的
「控制面板 → 鼠标 → 指针」中人工检视一遍，尤其是 125% / 150% 显示缩放与
不同指针尺寸下的观感。
