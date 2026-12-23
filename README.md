# 心月狐鼠标指针 · Xinyuehu Cursors

> 给《鸣潮》心月狐做的一套**原创像素风 Windows 鼠标指针**：17 种状态、5 组动态动画，双击安装，一键恢复。

<p align="center">
  <img src="preview/xinyuehu.gif" width="720" alt="心月狐正常选择鼠标指针动画预览">
  <br>
  <sub>正常选择 · 银发眨眼、星芒轻闪（16 帧 ANI）</sub>
</p>

![心月狐鼠标指针 17 种状态总览](preview/all.png)

**开源同人作品** · 不包含任何官方美术素材 · 角色「心月狐」及《鸣潮》相关权利归库洛游戏所有。

---

## 亮点

- **17 个标准 Windows 指针角色**：完整的注册表映射，覆盖箭头、帮助、后台工作、忙、文本、手写、缩放、移动、链接、位置、个人选择等状态。
- **5 组原生动态光标**：`normal-select.ani`、`help-select.ani`、`working-in-background.ani`、`busy.ani`、`link-select.ani`。不是外挂程序或视频覆盖，而是标准 Windows `.ani` 文件；没有常驻进程，不占后台资源。
- **原创像素绘制**：银白长发、近黑狐耳尖、绯红眼瞳、赤色额印、鎏金月牙发饰；朱漆、赤金、月白与深紫的统一配色。每个像素都由本仓库的 Python 代码从零绘制，**没有导入官方立绘、模型、截图或第三方图标**。
- **清晰可辨**：64×64、32 位 RGBA；深梅色描边 + 月白外晕，在浅色和深色背景上都能看清。热点经过像素级校验。
- **安装轻量且可逆**：只写当前用户注册表，不需要管理员权限，不装驱动、不联网；首次安装前备份原指针，运行 `Uninstall.bat` 恢复。
- **真正可复现、可修改**：纯 Python 构建 `.cur` / `.ani`（RIFF 结构自己实现），无需 Photoshop、菜单栏资源编辑器或 Windows SDK；一套命令即可重建全部文件。

## 立即使用

### 方式一：下载发布包（推荐）

1. 下载 [`release/Xinyuehu-Cursors-v1.0.0-win.zip`](release/Xinyuehu-Cursors-v1.0.0-win.zip) 并完整解压到一个普通文件夹。
2. 双击 **`Install.bat`**。窗口会校验 17 个文件，复制到当前用户目录并立即应用指针。
3. 如果个别已打开的窗口没有立刻变化，注销或重启 Windows 即可。

恢复原鼠标指针：运行解压目录里的 **`Uninstall.bat`**，或运行安装目录中的 `Uninstall.bat`：

```text
%LOCALAPPDATA%\Microsoft\Windows\Cursors\Xinyuehu\Uninstall.bat
```

> 下载的压缩包若被 Windows 标记：右键 ZIP → 属性 → 勾选「解除锁定」后再解压。脚本只使用 `HKCU\Control Panel\Cursors`，**无需管理员权限**。请从本仓库 Releases 或完整源码自行构建，不要从不信任的转载站下载被改过的脚本。

不想下载发布包？仓库里已经带有组装好的 `dist\Xinyuehu-Cursors-v1.0.0\Install.bat`，直接运行即可；改过源码后运行 `python src/package.py` 会同步重建它。

### 方式二：PowerShell 命令行

```powershell
# 在解压后的发布包目录（有 install.ps1 的那层）
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1

# 仅查看会做什么，不写入注册表
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -DryRun

# 恢复
powershell -NoProfile -ExecutionPolicy Bypass -File .\uninstall.ps1
```

### 安装器到底做了什么

| 项目 | 位置 / 行为 |
| --- | --- |
| 指针文件 | 复制到 `%LOCALAPPDATA%\Microsoft\Windows\Cursors\Xinyuehu\cursors\` |
| 备份 | 首次安装前用 `reg.exe export` 导出 `HKCU\Control Panel\Cursors` 到 `%LOCALAPPDATA%\XinyuehuCursors\previous-cursors.reg` |
| 应用 | 设置 17 个 `HKCU\Control Panel\Cursors` 值，再调用 `SystemParametersInfo(SPI_SETCURSORS)` 刷新 |
| 卸载 | 导入备份、移除原本不存在的附加值，再次刷新指针设置 |
| 权限 | 全程只需当前用户权限；不修改 `HKLM`，不写系统目录 |

想手动在「控制面板 → 鼠标 → 指针」里挑选？也可以直接浏览 `cursors\` 目录导入对应文件；此时没有安装器的备份，建议先截图或记下原方案。

## 17 种状态

| 注册表值 | 中文名称 | 英文名称 | 文件 | 形式 | 设计 |
| --- | --- | --- | --- | --- | --- |
| `Arrow` | 正常选择 | Normal Select | [`normal-select.ani`](dist/Xinyuehu-Cursors-v1.0.0/cursors/normal-select.ani) | 动态 · 16 帧 | 朱金渐变箭头 + 眨眼的心月狐小头像，星芒与发饰轻闪 |
| `Help` | 帮助选择 | Help Select | [`help-select.ani`](dist/Xinyuehu-Cursors-v1.0.0/cursors/help-select.ani) | 动态 · 8 帧 | 狐耳奶油色问号气泡，上下轻浮 |
| `AppStarting` | 后台运行 | Working in Background | [`working-in-background.ani`](dist/Xinyuehu-Cursors-v1.0.0/cursors/working-in-background.ani) | 动态 · 8 帧 | 箭头旁的小徽章里，金星环绕月牙旋转 |
| `Wait` | 忙 | Busy | [`busy.ani`](dist/Xinyuehu-Cursors-v1.0.0/cursors/busy.ani) | 动态 · 12 帧 | 三条银白狐尾追逐赤月轮，尾尖染绯、星点闪烁 |
| `Crosshair` | 精确选择 | Precision Select | [`precision-select.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/precision-select.cur) | 静态 | 金线罗盘准星、绯红细环与红宝石中心 |
| `IBeam` | 文本选择 | Text Select | [`text-select.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/text-select.cur) | 静态 | 朱漆杖身、鎏金端帽，交汇处嵌月牙封印 |
| `NWPen` | 手写 | Handwriting | [`handwriting.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/handwriting.cur) | 静态 | 蘸了朱砂的银毫狐尾笔，朱漆描金笔杆 |
| `No` | 不可用 | Unavailable | [`unavailable.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/unavailable.cur) | 静态 | 白狐耳禁制印章，酒红圆环与斜杠压在金月上 |
| `SizeNS` | 垂直调整大小 | Vertical Resize | [`vertical-resize.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/vertical-resize.cur) | 静态 | 90° 的鎏金双头箭 + 赤玉轴心 |
| `SizeWE` | 水平调整大小 | Horizontal Resize | [`horizontal-resize.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/horizontal-resize.cur) | 静态 | 水平鎏金双头箭 + 赤玉轴心 |
| `SizeNWSE` | 沿对角线调整大小 1 | Diagonal Resize 1 | [`diagonal-resize-nwse.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/diagonal-resize-nwse.cur) | 静态 | 左上—右下鎏金双头箭 |
| `SizeNESW` | 沿对角线调整大小 2 | Diagonal Resize 2 | [`diagonal-resize-nesw.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/diagonal-resize-nesw.cur) | 静态 | 左下—右上鎏金双头箭 |
| `SizeAll` | 移动 | Move | [`move.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/move.cur) | 静态 | 四向罗盘星，中央酒红鎏金圆形徽章 |
| `UpArrow` | 候选 | Alternate Select | [`alternate-select.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/alternate-select.cur) | 静态 | 向上的朱金单箭头，箭杆嵌金月 |
| `Hand` | 链接选择 | Link Select | [`link-select.ani`](dist/Xinyuehu-Cursors-v1.0.0/cursors/link-select.ani) | 动态 · 8 帧 | 指向上的白色狐爪手套、朱红袖口，掌心星芒明灭 |
| `Pin` | 位置选择 | Location Select | [`location-select.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/location-select.cur) | 静态 | 朱漆狐耳定位伞，金月星徽 |
| `Person` | 个人选择 | Person Select | [`person-select.cur`](dist/Xinyuehu-Cursors-v1.0.0/cursors/person-select.cur) | 静态 | 酒红鎏金圆形像章里，心月狐正面头像 |

所有文件均为 64×64，32 位抗锯齿 RGBA；静态 `.cur` 与动画逐帧 `.cur` 都写入各自正确的热点。点击预览总图可放大查看每一款。

## 从源码重建

需要 Python 3.10+（开发环境 Python 3.12）与 Pillow、NumPy；仅在 Windows 上做最终 Win32 加载测试。

```powershell
python -m pip install -r requirements.txt
python src/preview.py     # 重新生成 preview\all.png 与 preview\xinyuehu.gif
python src/package.py     # 重建 17 个光标、组装 dist、生成两份发布 ZIP
python src/check.py       # 结构、像素、哈希、ANI 帧与 LoadCursorFromFileW 校验
```

只想快速重建光标本身：`python src/build.py`（只更新 `dist\...\cursors\` 与 `cursors.json`，不重新打包）。发布版 ZIP 由 `src/package.py` 生成到 `release/`。

`src` 目录里的中文注释只用于说明算法；绘制不读取任何外部图片或字体（预览图排版会使用系统自带中文字体）。输出是确定性的：固定像素坐标与固定随机种子。

### 代码地图

| 文件 | 作用 |
| --- | --- |
| `src/art.py` | 全部程序化像素绘制：Q 版头像、箭头、狐尾旋转、武器、手爪、徽章等 |
| `src/roles.py` | 17 个 Windows 角色的单一事实来源：注册表值、中文名、热点、帧数、节奏、渲染函数 |
| `src/cursor.py` | 纯 Python 的 `.cur`（ICO type 2）与 `.ani`（RIFF ACON）编码器和最小解析器 |
| `src/build.py` | 生成全部光标文件与 `cursors.json` 清单（含 SHA-256） |
| `src/preview.py` | 生成联系表预览与主指针 GIF 展示图 |
| `src/package.py` | 规范化脚本编码、复制安装器/文档、生成可发布的确定性 ZIP |
| `src/check.py` | 独立解码校验、哈希核对、Windows `LoadCursorFromFileW` 冒烟测试 |
| `installer/` | 安装/恢复脚本与批处理入口（构建发布包时复制到 `dist` 根目录） |
| `docs/FORMAT.md` | CUR/ANI 文件格式与编码要点，方便二次开发 |

### 如何修改一款指针

1. 在 `src/art.py` 里改绘制函数（或新增一个 `my_frame(frame)`）。
2. 在 `src/roles.py` 里修改对应 `Role` 的 `draw`、`frames`、`jiffies` 或 `hotspot`。
3. 依次运行 `python src/preview.py`、`python src/package.py`、`python src/check.py`。
4. 提交时不要只改 `dist` 里的二进制；先改源码，再重新生成。

更完整的贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 授权与声明

本仓库采用**分层授权**，请在再分发时保留 `LICENSE`、`LICENSE-ARTWORK.md` 与版权声明：

| 内容 | 授权 | SPDX |
| --- | --- | --- |
| `src/`、`installer/`、`build` 等源代码与脚本 | [MIT](LICENSE) | `MIT` |
| `preview/`、`dist/` 中的原创像素美术与由其生成的 `.cur` / `.ani` 文件 | [CC BY-NC-SA 4.0](LICENSE-ARTWORK.md) | `CC-BY-NC-SA-4.0` |

**重要声明**

- 这是非官方、非营利的同人作品，与库洛游戏（Kuro Games）及其关联公司**没有隶属、赞助或认可关系**。
- 「鸣潮」「心月狐」及相关角色名称、设定和一切知识产权归其权利人所有。本仓库的授权**仅及于作者可授权的代码表达与原创像素绘制**，不授予任何角色 IP、商标或官方素材的使用权。
- 本仓库不包含官方立绘、游戏模型、截图、原声音频、字体文件或其他第三方素材。像素形象是依据公开角色特征（银白长发、黑尖狐耳、红瞳、赤色额印、金月发饰、红黑金配色）独立绘制的 Q 版演绎，并非官方设定图。
- 原创像素素材仅限个人、非商业桌面美化及非商业分享；不得将本素材单独或作为主要卖点用于付费商品、付费壁纸包、广告或暗示官方授权。若二次创作，请署名、注明修改并以相同方式共享。
- 软件按「现状」提供，不附带任何明示或暗示担保；修改注册表前安装器会自动备份，因自行手动修改注册表或使用非官方修改版造成的损失由使用者承担。

如果权利人认为本项目内容不妥，请通过仓库 Issue 联系，我们会及时调整或移除。

## Acknowledgements

- 感谢《鸣潮》与心月狐角色设计带来的灵感；所有角色权利属于库洛游戏。
- 感谢 Pillow、NumPy 与 Python 开源社区。
- 感谢所有提交改进、报告问题与分享这套像素指针的人。贡献者名单以 Git 历史为准。

如果喜欢，请给仓库点一个 Star；祝每次点击都有月华相伴。🌙
