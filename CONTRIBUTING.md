# 参与贡献 · Contributing

感谢愿意一起把心月狐的桌面小物做得更好！这是一个规模很小、以可读源码和原创像素为乐的 fan project。

## 开发环境

- Windows 10 / 11（仅 `.cur`/`.ani` 的 Win32 载入测试需要）
- Python 3.10+，`Pillow>=10.0`，`numpy>=1.26`

```powershell
python -m pip install -r requirements.txt
python src/preview.py
python src/package.py
python src/check.py
```

## 提交前请跑一遍

```powershell
python src/check.py
git status --short
```

`check.py` 会核对：

- 17 个注册表角色、文件名与 SHA-256 是否和 `cursors.json` 一致；
- 每个 `.cur` 的字段、尺寸、透明度和热点是否合法；
- 每个 `.ani` 的 RIFF 结构、`anih` 参数、`rate`/`seq` 与内嵌 CUR 是否合法，以及去重后的帧数；
- 在 Windows 上，所有文件都能被 `user32.LoadCursorFromFileW` 接受。

## 修改风格

1. **先改源码，再生成二进制。** 不要手工编辑 `dist/` 下的 `.cur`/`.ani`；它们由 `src/build.py` 覆盖。
2. **保持 64×64。** 所有成品统一为 64×64、32 位上采样绘制→缩小成 RGBA。热点写在 `src/roles.py`。
3. **画风对齐。** 使用 `src/art.py` 顶部的调色板；描边、外晕、金色月牙、绯红点缀是统一语言。新作用原语拼，不要引入外部图片。
4. **保证功能可辨。** 指针不是壁纸：热点必须精确、主体不能贴边到被裁切、小尺寸下仍可读出方向。动画的一轮循环尽量不超过 2 秒，避免高频闪烁。
5. **改动画记得检查实际去重帧数。** 浏览器 GIF 会合并完全相同的帧是正常现象；Windows ANI 应保持完整步数。
6. **可复现。** 不要依赖字体、系统时间、随机无种子或网络。预览排版若使用系统字体，应只影响 `preview/`，不能影响光标二进制。

## 新增或调整角色

`src/roles.py` 是注册表与元数据的唯一来源。一个 `Role` 包含：

| 字段 | 说明 |
| --- | --- |
| `registry` | `HKCU\Control Panel\Cursors` 的值名，必须是 Windows 标准角色之一 |
| `zh` / `en` | 预览和文档里的中英文名 |
| `filename` | `cursors/` 下的 ASCII 文件名 |
| `hotspot` | 0..63 的整数像素坐标，必须在可见像素上 |
| `draw(frame)` | 返回 256×256 RGBA 的上采样原画；构建器自动加描边和外晕 |
| `frames` | 1 为静态 `.cur`，>1 为动态 `.ani` |
| `jiffies` | 每帧 1/60 秒单位；静态为 0 |

修改后：

```powershell
python src/build.py
python src/preview.py
python src/check.py
```

若改动涉及文档截图或配色，记得同步更新 `ARTWORK.md` 与 `README.md`。

## 提交信息与 PR

- 提交信息用简短祈使句，如 `art: brighten busy moon crescent` 或 `fix: keep Pin halo inside canvas`。
- PR 描述写清「改了什么 / 为什么 / 如何验证」；动图或预览前后对比最受欢迎。
- 一次 PR 尽量只做一件事；不要顺手重排与主题无关的代码或改许可协议。
- 提交即表示你同意以 MIT（代码）与 CC BY-NC-SA 4.0（原创像素素材）授权你的贡献，并确认没有加入不属于你的官方素材或第三方素材。
- 请保持友善、就事论事。角色与游戏属于库洛游戏；本仓库是非官方非营利同人项目。

## 报告问题

优先在 GitHub Issues 中附上：

- Windows 版本、DPI 缩放、指针大小设置；
- 是哪一个角色/文件、第几帧；
- 是「无法加载」「显示异常」「动画卡帧」还是安装/恢复问题；如有条件附截图。

不要公开安全敏感信息或个人注册表转储中的路径用户名。安装器的备份仅在本地 `%LOCALAPPDATA%\XinyuehuCursors\`，不需要上传。
