# 心月狐鼠标指针 v1.0.0 · 使用说明

《鸣潮》心月狐主题的**原创像素风 Windows 鼠标指针**。17 个状态，其中 5 个是原生动态 `.ani`。

> 非官方、非营利同人作品。角色「心月狐」及《鸣潮》相关权利归库洛游戏所有；本包不包含官方美术素材。

## 安装（10 秒）

1. 把整个压缩包完整解压到一个普通文件夹（不要只拖出 `.bat`）。
2. 双击 **`Install.bat`**。
3. 看到「心月狐鼠标指针 v1.0.0 已安装」即可。新开的窗口会使用新指针；少数已打开的程序或 Explorer 缓存了旧指针时，注销或重启 Windows 就会刷新。

无需管理员权限，不联网，不装常驻软件。安装器先校验 17 个文件的 SHA-256，再复制到当前用户目录并应用到你的账户。

**如果双击后被 Windows SmartScreen 或组织策略拦住**：确认 ZIP 来自可信来源后，右键 ZIP → 属性 → 勾选「解除锁定」→ 重新解压；也可在 PowerShell 中进入本目录执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

想先看脚本会做什么，可运行 `powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -DryRun`。

## 恢复原指针

双击本目录的 **`Uninstall.bat`**，或安装目录里的同名文件：

```text
%LOCALAPPDATA%\Microsoft\Windows\Cursors\Xinyuehu\Uninstall.bat
```

它会重新导入安装前的 `HKCU\Control Panel\Cursors` 备份并刷新指针。恢复后，`%LOCALAPPDATA%\Microsoft\Windows\Cursors\Xinyuehu` 中的像素文件仍保留，可手动删除，不影响系统。

## 文件说明

| 路径 | 内容 |
| --- | --- |
| `Install.bat` / `Uninstall.bat` | 双击入口 |
| `install.ps1` / `uninstall.ps1` | 可审计的安装、恢复逻辑（只改当前用户设置） |
| `cursors/` | 12 个 `.cur` + 5 个 `.ani`，全部 64×64、32 位 |
| `cursors.json` | 角色清单、热点、帧数、SHA-256 |
| `preview/all.png` | 17 种状态联系表 |
| `preview/xinyuehu.gif` | 正常选择动画的放大预览 |
| `LICENSE` / `LICENSE-ARTWORK.md` | 代码 MIT / 原创像素素材 CC BY-NC-SA 4.0 |
| `ARTWORK.md` | 配色与各状态设计说明 |

## 包含的指针

- **动态 · 5 个**：正常选择（16 帧眨眼+星芒）、帮助选择（8 帧）、后台运行（8 帧）、忙（12 帧狐尾逐月）、链接选择（8 帧爪爪星芒）。
- **静态 · 12 个**：精确选择、文本选择、手写、不可用、垂直缩放、水平缩放、两个斜向缩放、移动、候选、位置选择、个人选择。

完整预览请打开 `preview/all.png`。

## 常见问题

- **指针没有变化？** 先注销/重启；仍无效时，打开「控制面板 → 鼠标 → 指针」，应当能看到已经映射的自定义方案。也可重新运行 `Install.bat`。
- **指针太大或太小？** 「设置 → 辅助功能 → 鼠标指针和触控」或经典鼠标设置里的指针大小可调；本包是 64×64 源图，Windows 会按设置缩放。
- **恢复时提示找不到备份？** 备份位于 `%LOCALAPPDATA%\XinyuehuCursors\previous-cursors.reg`，请不要卸载前用清理软件删除它。没有备份时可手动在鼠标设置里选回「Windows 默认」方案。
- **能在多台电脑用吗？** 可以，每个用户分别运行安装即可；不需要管理员权限。
- **可以把它放进自己的项目/视频里吗？** 代码 MIT；原创像素画 CC BY-NC-SA 4.0（须署名、非商业、相同方式共享）。角色 IP 仍属库洛游戏。详见许可证。

完整源码、构建脚本、设计说明与贡献指南见项目仓库。
