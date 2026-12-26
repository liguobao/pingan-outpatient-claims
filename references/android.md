# Android 设备操作

用数据线连接，手机本人开启 USB 调试并确认电脑指纹。需要时按 [Android 官方说明](https://developer.android.com/tools/adb?hl=zh-cn) 准备 Platform-Tools，Windows 检查厂商 USB 驱动。scrcpy 用于观察和交互，缺少它仍可用 ADB 截图。无需 root、开启网络端口或切换输入法。

以下命令从 Skill 目录运行。输出路径替换成私有批次目录。只有一个有线设备且无歧义时可用 adb -d。USB 和无线同时出现时选有线序列号，必要时分别查 getprop ro.serialno 确定是否同机。模拟器、IP:端口、_adb-tls-connect._tcp 不是 USB。无线只用用户指定且已授权连接。多台真机无法辨别就询问。offline 或 unauthorized 先重连和确认，不能换设备盲试。不要杀掉共享 ADB 服务。

Windows PowerShell，adb 不在 PATH 时先找到 Android SDK 的 platform-tools 并把它临时加入当前会话 PATH。可用 Get-Command adb, scrcpy 查路径。

```powershell
adb devices -l
$serial = adb -d get-serialno
if ($LASTEXITCODE -ne 0 -or -not $serial -or $serial -eq 'unknown') { throw '请先核实 USB 目标设备' }
adb -s $serial get-state
py -3 scripts/phone.py $serial snap "$env:USERPROFILE\Claims\page.png"
scrcpy -s $serial --no-audio
```

macOS zsh

```sh
adb devices -l
serial="$(adb -d get-serialno)" && [[ -n "$serial" && "$serial" != unknown ]] && (
adb -s "$serial" get-state
python3 scripts/phone.py "$serial" snap "$HOME/Claims/page.png"
scrcpy -s "$serial" --no-audio
)
```

已读到序列号就直接用该值，勿重复问。scrcpy 在独立进程启动。脚本需要 Python 3.9+，Windows 无 py 时可用 python。通过子进程直接读取 PNG，避免旧 PowerShell 的二进制重定向损坏图片。每次用新文件名，失败不读旧图。根据截图实际宽高换算点击点，窗口边框不算。可用 adb -s SERIAL shell input tap X Y、input swipe X1 Y1 X2 Y2 500、input keyevent 4。中文优先用镜像粘贴或拼音候选，核对医院全称再继续。

保存微信原图前后对比 Pictures/WeiXin 或 DCIM 的新增文件，adb -s SERIAL pull 仅取目标，核对内容，不能假定最新文件就是目标。上传用 phone.py SERIAL push 本地图片 批次名，批次名为 ASCII 字母数字下划线或短横线，写入 Pictures 下独立目录并通知媒体扫描。检查相册实际缩略图再选，不按固定序号。不要在 PowerShell 使用 $PID 或 $Host 作变量。仅关闭自己启动的镜像。

Windows 找不到 adb 时，可在 PowerShell 当前进程临时配置 SDK 常见目录，先检查实际文件存在。不要改系统全局 PATH。

```powershell
$tools = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools'
if (Test-Path (Join-Path $tools 'adb.exe')) { $env:Path = "$tools;$env:Path" }
```

无线设备或多台 USB 并存时把上面自动探测替换成 adb devices -l 中已核对的具体序列号，始终带 -s。推送示例为 `py -3 scripts/phone.py $serial push "C:\Claims\invoice.png" batch01` 或 `python3 scripts/phone.py "$serial" push "$HOME/Claims/invoice.png" batch01`。若原始处方名为 JPG、内容为 BMP，用本地工具无损导出 PNG 副本供上传。
