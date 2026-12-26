"""Targeted ADB screenshots and image transfer, Python 3.9+."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("serial")
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("snap").add_argument("file", type=Path)
    up = sub.add_parser("push")
    up.add_argument("file", type=Path)
    up.add_argument("batch")
    a = p.parse_args()
    def adb(*args):
        return subprocess.check_output([os.environ.get("ADB", "adb"), "-s", a.serial, *args],
                                       timeout=45)
    if not a.serial.strip() or adb("get-state").strip() != b"device":
        p.error("设备未就绪")
    if a.action == "snap":
        buf = adb("exec-out", "screencap", "-p")
        if not (buf.startswith(b"\x89PNG\r\n\x1a\n") and buf.endswith(b"IEND\xaeB`\x82")):
            p.error("截图不完整，请重新连接并取图")
        a.file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with a.file.open("xb") as f:
            f.write(buf)
        print(a.file)
        return
    if not re.fullmatch("[A-Za-z0-9_-]{1,48}", a.batch):
        p.error("批次名无效")
    data = a.file.read_bytes()
    ext = "png" if data.startswith(b"\x89PNG\r\n\x1a\n") else "jpg" if data.startswith(b"\xff\xd8\xff") else None
    if not ext:
        p.error("请先导出完整 PNG/JPEG，不能只改后缀")
    folder = "/sdcard/Pictures/Claims_" + a.batch
    dest = folder + "/" + hashlib.sha256(data).hexdigest()[:24] + "." + ext
    adb("shell", "mkdir", "-p", folder)
    adb("push", str(a.file.resolve()), dest)
    adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
        "-d", "file://" + dest)
    print(dest)

if __name__ == "__main__":
    main()
