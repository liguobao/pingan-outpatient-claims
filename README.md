# 平安乐健康 · 多医院门诊理赔

一个用于 Codex 的中文 Skill。它指导助手按医院和院区整理门诊材料，核对历史报案，按用户授权范围准备或提交理赔，并保存回执。

## 安装

有仓库访问权限的用户可在装有 Git 的电脑上运行以下命令。若已安装同名 Skill，请先检查本地修改，避免覆盖。

**macOS**

```sh
git clone https://github.com/liguobao/pingan-outpatient-claims.git "${CODEX_HOME:-$HOME/.codex}/skills/pingan-outpatient-claims"
```

**Windows PowerShell**

```powershell
$base = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
git clone https://github.com/liguobao/pingan-outpatient-claims.git (Join-Path $base 'skills/pingan-outpatient-claims')
```

重新打开 Codex，在新会话里试用只读查询。

> 用 $pingan-outpatient-claims 查一下当前保期内各医院还有哪些门诊发票没申请过。按医院和院区列出日期、科室、金额、缺件和未核实项。只查询，不上传、不报案。

[更多提示词](references/prompts.md) · [完整流程](SKILL.md)

## 设备与工具

- [Android 操作](references/android.md)适用于 Windows 和 macOS，优先使用有线 ADB，可选 scrcpy。辅助脚本需要 Python 3.9 或以上。
- [iPhone 操作](references/iphone.md)使用 Mac 上的 iPhone 镜像。共享画面仅可观看时，由本人按提示操作。
- [本地核账](references/ledger.md)按票据代码和号码排查重复项，按医院和院区计算小计。脚本只读取本地 CSV。不同医院的菜单以实际页面为准，[中山医院](references/zhongshan.md)是一个操作示例。

## 隐私与提交

请将病历、票据、台账、截图和回执保存在仓库外的私有目录。不要把真实材料贴到 Issue 或提交到 Git。登录验证和手写签名由本人完成。提交超时先查案件状态，避免重复报案。票面合计仅供核对，实际赔付以保险公司审核结果为准。

本项目由个人维护，与医院及保险公司无官方关联。
