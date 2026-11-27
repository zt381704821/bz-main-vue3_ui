# -*- coding: utf-8 -*-
"""IOE 小程序 minium 自动化测试入口。

职责：
1. 按运行端（模拟器 / Android / iOS）自动生成 minium 配置；
2. 调用 minitest 执行用例并生成 HTML 测试报告；
3. 可选启动本地静态服务器，直接预览报告。

示例：
    python run.py --platform ide
    python run.py --platform ide --module cases.test_03_staff_login_form
    python run.py --platform android --serial 1a2b3c4d
    python run.py --platform ide --prepare-only
    python run.py --platform ide --serve
"""
from __future__ import print_function

import argparse
import functools
import glob
import http.server
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))
CONFIG_DIR = os.path.join(BASE_DIR, "configs")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

PLATFORM_MAP = {"ide": "ide", "android": "Android", "ios": "iOS"}

DEVTOOL_CANDIDATES = [
    r"C:\Program Files (x86)\Tencent\微信web开发者工具\cli.bat",
    r"C:\Program Files\Tencent\微信web开发者工具\cli.bat",
    r"D:\Program Files (x86)\Tencent\微信web开发者工具\cli.bat",
    r"D:\Program Files\Tencent\微信web开发者工具\cli.bat",
    r"D:\weixin\微信web开发者工具\cli.bat",
    r"E:\weixin\微信web开发者工具\cli.bat",
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Tencent", "微信web开发者工具", "cli.bat"),
    "/Applications/wechatwebdevtools.app/Contents/MacOS/cli",
]


def log(message):
    print("[minium] %s" % message)


def detect_project_path(explicit):
    """默认使用 uni-app 编译产物目录，存在多份时取最新的一份。"""
    if explicit:
        return os.path.abspath(explicit)
    candidates = []
    for relative in ("dist/dev/mp-weixin", "dist/build/mp-weixin"):
        candidate = os.path.join(REPO_ROOT, relative.replace("/", os.sep))
        app_json = os.path.join(candidate, "app.json")
        if os.path.isfile(app_json):
            candidates.append((os.path.getmtime(app_json), candidate))
    if candidates:
        candidates.sort(reverse=True)
        if len(candidates) > 1:
            log("检测到多份编译产物，使用最新的一份：%s" % candidates[0][1])
        return candidates[0][1]
    return os.path.join(REPO_ROOT, "dist", "dev", "mp-weixin")


def check_build_freshness(project_path):
    """对比源码 pages.json 与产物 app.json，提示产物是否过期。"""
    src_pages = os.path.join(REPO_ROOT, "src", "pages.json")
    built_pages = os.path.join(project_path, "app.json")
    try:
        with open(src_pages, "r", encoding="utf-8") as handle:
            expected = [item.get("path") for item in json.load(handle).get("pages", []) if item.get("path")]
        with open(built_pages, "r", encoding="utf-8") as handle:
            actual = set(json.load(handle).get("pages", []))
    except Exception:
        return
    missing = [path for path in expected if path not in actual]
    if missing:
        log("警告：编译产物缺少 %d 个页面，可能没有重新编译：%s" % (len(missing), ", ".join(missing[:5])))
        log("      请先执行 npm run build:mp-weixin 或 npm run dev:mp-weixin")


def detect_dev_tool_from_process():
    """开发者工具已运行时，从其进程路径推断 cli.bat 位置。"""
    if os.name != "nt":
        return ""
    script = (
        "Get-Process -ErrorAction SilentlyContinue | "
        "Where-Object { $_.ProcessName -like '*开发者工具*' -or $_.ProcessName -like '*wechatwebdevtools*' } | "
        "Select-Object -First 1 -ExpandProperty Path"
    )
    try:
        output = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=15,
        ).stdout
        exe_path = output.decode("utf-8", "ignore").strip()
    except Exception:
        return ""
    if not exe_path or not os.path.isfile(exe_path):
        return ""
    cli = os.path.join(os.path.dirname(exe_path), "cli.bat")
    return cli if os.path.isfile(cli) else ""


def detect_dev_tool(explicit):
    if explicit:
        return explicit
    env_path = os.environ.get("MINIUM_DEV_TOOL_PATH", "")
    if env_path:
        return env_path
    for path in DEVTOOL_CANDIDATES:
        if path and os.path.isfile(path):
            return path
    for root in (
        r"C:\Program Files (x86)\Tencent",
        r"C:\Program Files\Tencent",
        r"D:\Program Files (x86)\Tencent",
        r"D:\Program Files\Tencent",
        r"D:\weixin",
        r"E:\weixin",
    ):
        if not os.path.isdir(root):
            continue
        for current, dirs, files in os.walk(root):
            dirs[:] = [item for item in dirs if item != "node_modules"]
            if "cli.bat" in files:
                return os.path.join(current, "cli.bat")
    return detect_dev_tool_from_process()


def free_port(port):
    """结束占用自动化端口的残留 wechatdevtools 进程，保证能新建会话。"""
    if os.name != "nt":
        return
    try:
        output = subprocess.check_output(["netstat", "-ano"], stderr=subprocess.DEVNULL)
        text = output.decode("gbk", "ignore")
    except Exception:
        return
    pids = set()
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[1].endswith(":%d" % port) and parts[3].upper() == "LISTENING":
            pids.add(parts[4])
    for pid in pids:
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            info = subprocess.check_output(
                ["tasklist", "/FI", "PID eq %s" % pid, "/FO", "CSV", "/NH"],
                stderr=subprocess.DEVNULL,
            ).decode("gbk", "ignore").lower()
        except Exception:
            continue
        # 进程可执行文件名在不同安装包下为 wechatdevtools.exe 或 微信开发者工具.exe
        if not any(token in info for token in ("wechatdevtools", "微信开发者工具", "wechatwebdevtools")):
            continue
        subprocess.call(["taskkill", "/F", "/PID", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log("已清理占用端口 %d 的残留自动化进程（PID %s）" % (port, pid))
        time.sleep(2)


def ensure_port(port, clean=True):
    """保证端口可用：先清理残留会话，再确认端口状态。

    clean=False 时保留已有会话（配合 --no-warmup 手动预热后连接）。
    """
    if clean:
        free_port(port)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("127.0.0.1", port))
    except OSError:
        log("提示：端口 %d 仍被占用，将复用已运行的自动化会话" % port)
    finally:
        sock.close()
    return port


def restart_ide():
    """彻底重启开发者工具，清掉“小程序已被 stop、端口仍在”的脏会话。"""
    if os.name != "nt":
        return
    for name in ("微信开发者工具.exe", "wechatdevtools.exe"):
        subprocess.call(
            ["taskkill", "/F", "/IM", name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    log("已关闭开发者工具，等待 6 秒后重新拉起 ...")
    time.sleep(6)


def port_listening(port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    try:
        return sock.connect_ex(("127.0.0.1", port)) == 0
    finally:
        sock.close()


def warmup(dev_tool, project_path, port, boot_wait=30):
    """先手动拉起自动化会话并等小程序启动完成。

    新版开发者工具下，minium 连上后立刻注入 hookNavigation，
    若小程序还没启动完成会报 `undefined (reading 'navigateTo')`；
    预热后再让 minitest 复用会话即可避开。
    """
    free_port(port)
    command = [dev_tool, "auto", "--project", project_path, "--auto-port", str(port)]
    log("预热自动化会话：%s" % " ".join(command))
    try:
        subprocess.Popen(
            command,
            cwd=os.path.dirname(dev_tool),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as exc:
        log("预热失败：%s" % exc)
        return False

    deadline = time.time() + 90
    while time.time() < deadline:
        if port_listening(port):
            break
        time.sleep(1)
    else:
        log("警告：自动化端口 %d 未在 90 秒内就绪" % port)
        return False

    log("自动化端口已就绪，等待小程序启动 %d 秒 ..." % boot_wait)
    time.sleep(boot_wait)
    return True


def detect_serial(explicit):
    """真机模式下尽量自动识别唯一的 adb 设备。"""
    if explicit:
        return explicit
    env_serial = os.environ.get("MINIUM_DEVICE_SERIAL", "")
    if env_serial:
        return env_serial
    adb = shutil.which("adb")
    if not adb:
        return ""
    try:
        output = subprocess.check_output([adb, "devices"], stderr=subprocess.STDOUT)
        text = output.decode("utf-8", "ignore")
    except Exception:
        return ""
    devices = []
    for line in text.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            devices.append(parts[0])
    return devices[0] if len(devices) == 1 else ""


def build_config(args):
    """生成 minium 配置文件并返回路径。"""
    platform = PLATFORM_MAP[args.platform]
    project_path = detect_project_path(args.project_path)
    dev_tool_path = detect_dev_tool(args.dev_tool)
    dev_tool_path = os.path.abspath(dev_tool_path) if dev_tool_path else ""
    serial = detect_serial(args.serial)

    errors = []
    if not os.path.isdir(project_path):
        errors.append("小程序编译产物目录不存在：%s" % project_path)
    elif not os.path.isfile(os.path.join(project_path, "app.json")):
        errors.append("目录中没有 app.json：%s" % project_path)
    if not dev_tool_path:
        errors.append("未找到微信开发者工具 cli.bat，请用 --dev-tool 指定")
    elif not os.path.isfile(dev_tool_path):
        errors.append("微信开发者工具 CLI 不存在：%s" % dev_tool_path)
    if errors:
        for item in errors:
            log("错误：%s" % item)
        log("提示：先执行 npm run dev:mp-weixin（或 npm run build:mp-weixin）生成小程序编译产物")
        sys.exit(2)

    if not os.path.isfile(os.path.join(project_path, "project.config.json")):
        log("警告：%s 下缺少 project.config.json，开发者工具可能无法直接打开该项目" % project_path)
    check_build_freshness(project_path)

    config = {
        "project_path": project_path,
        "dev_tool_path": dev_tool_path,
        "platform": platform,
        "app": "wx",
        "debug_mode": "info",
        "test_port": ensure_port(args.auto_port, clean=not args.no_warmup),
        "close_ide": bool(args.close_ide),
        # 新版开发者工具下，minium 在 case 开始时自动 relaunch 会撞上
        # "getPageMetaByWebviewId(...) is null" 竞态；用例内部自己控制页面跳转
        "auto_relaunch": False,
        "check_mp_foreground": False,
        # 截图策略：只在用例报错时截一张（auto=每条断言都截图，产物极多且拖慢执行）
        "auto_capture": "error",
        "request_timeout": 180,
        "remote_connect_timeout": 600,
        "enable_app_log": True,
    }
    if platform != "ide":
        if serial:
            if platform == "iOS":
                config["device_desire"] = {"device_info": {"udid": serial}}
            else:
                config["device_desire"] = {"serial": serial}
        else:
            log("警告：未识别到唯一设备，请用 --serial 指定真机序列号")

    if args.connect_only:
        # 只连接已预热的自动化会话，避免 minium 内部再执行 cli open/auto 干扰窗口
        config["project_path"] = ""

    if not os.path.isdir(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)
    config_path = os.path.join(CONFIG_DIR, "config.%s.json" % args.platform)
    with open(config_path, "w", encoding="utf-8") as handle:
        json.dump(config, handle, ensure_ascii=False, indent=2)

    log("运行端：%s" % platform)
    log("小程序目录：%s" % project_path)
    log("开发者工具：%s" % dev_tool_path)
    if serial:
        log("真机序列号：%s" % serial)
    log("配置文件：%s" % config_path)
    return config_path, project_path


def patch_appid(project_path, appid):
    """临时替换编译产物的 appid，返回原始 appid 用于还原。"""
    path = os.path.join(project_path, "project.config.json")
    if not appid or not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except ValueError:
        log("警告：project.config.json 不是合法 JSON，跳过 appid 替换")
        return None
    original = data.get("appid")
    if original == appid:
        return None
    data["appid"] = appid
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=4)
    # 备份原始 appid：进程被强杀时下次启动可据此还原，避免产物长期停留在测试 appid
    try:
        if not os.path.isdir(CONFIG_DIR):
            os.makedirs(CONFIG_DIR)
        with open(os.path.join(CONFIG_DIR, ".appid.original"), "w", encoding="utf-8") as handle:
            handle.write(original or "")
    except Exception:
        pass
    log("已临时替换 appid 为 %s（执行结束后还原）" % appid)
    return original


def recover_appid(project_path):
    """上次进程异常退出时，用备份把编译产物的 appid 还原回原值。"""
    backup = os.path.join(CONFIG_DIR, ".appid.original")
    if not os.path.isfile(backup):
        return
    try:
        with open(backup, "r", encoding="utf-8") as handle:
            original = handle.read().strip()
    except Exception:
        return
    if not original:
        return
    restore_appid(project_path, original)
    log("检测到上次运行的 appid 备份，已还原为 %s" % original)


def restore_appid(project_path, original_appid):
    if not original_appid:
        return
    path = os.path.join(project_path, "project.config.json")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except Exception:
        return
    if data.get("appid") == original_appid:
        return
    data["appid"] = original_appid
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=4)
    log("已还原 project.config.json 的 appid 为 %s" % original_appid)
    backup = os.path.join(CONFIG_DIR, ".appid.original")
    if os.path.isfile(backup):
        try:
            os.remove(backup)
        except Exception:
            pass


def find_script(name):
    """查找 pip 安装的控制台脚本（兼容 Scripts 不在 PATH 的情况）。"""
    found = shutil.which(name)
    if found:
        return found
    base = os.path.dirname(sys.executable)
    for directory in (base, os.path.join(base, "Scripts")):
        for suffix in (".exe", ".bat", ".cmd", ""):
            candidate = os.path.join(directory, name + suffix)
            if os.path.isfile(candidate):
                return candidate
    return ""


def find_minitest(explicit):
    return explicit or find_script("minitest")


def find_minireport():
    return find_script("minireport")


def find_report():
    if not os.path.isdir(OUTPUT_DIR):
        return ""
    reports = glob.glob(os.path.join(OUTPUT_DIR, "**", "index.html"), recursive=True)
    if not reports:
        return ""
    return max(reports, key=os.path.getmtime)


# ----------------------------------------------------------------------
# 单文件 HTML 报告（实现见 html_report.py，可离线双击打开）
# ----------------------------------------------------------------------
def build_html_report(outputs_dir=None, target=None):
    """把 outputs 里的结果汇总成一个可离线打开的 HTML 文件。"""
    import html_report

    path = html_report.build(outputs_dir or OUTPUT_DIR, target)
    if path:
        log("单文件测试报告（可直接双击打开）：%s" % path)
    else:
        log("未找到可用的测试结果（outputs 为空），跳过单文件报告生成")
    return path


def run_minitest(minitest, args, config_path):
    if args.module:
        # 指定模块：只执行该模块下的用例
        command = [minitest, "-m", args.module, "-c", config_path]
        if args.case:
            command.extend(["--case", args.case])
    else:
        # 默认按 suite.json 执行全部用例（minitest 的 -m cases 不会递归子模块）
        suite_path = args.suite
        if not os.path.isabs(suite_path):
            suite_path = os.path.join(BASE_DIR, suite_path)
        if not os.path.isfile(suite_path):
            log("错误：用例集不存在：%s" % suite_path)
            return 2, ""
        command = [minitest, "-s", suite_path, "-c", config_path]
    if not args.no_report:
        command.append("-g")

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["MINIUM_TIMEOUT"] = str(args.element_timeout)

    log("执行命令：%s" % " ".join(command))
    log_path = os.path.join(OUTPUT_DIR, "run-%s.log" % time.strftime("%Y%m%d-%H%M%S"))
    if not os.path.isdir(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    chunks = []
    process = subprocess.Popen(
        command,
        cwd=BASE_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=1,
        universal_newlines=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        with open(log_path, "w", encoding="utf-8") as log_file:
            for line in process.stdout:
                chunks.append(line)
                log_file.write(line)
                log_file.flush()
                try:
                    sys.stdout.write(line)
                    sys.stdout.flush()
                except UnicodeEncodeError:
                    pass
        code = process.wait()
    except BaseException:
        process.kill()
        raise
    log("minitest 输出已保存：%s" % log_path)
    return code, "".join(chunks)


FAIL_RE = re.compile(r"(\w+):(test_\w+) has (?:error|failure)")


def parse_case_packages():
    """解析 测试类名 -> 包名 映射。

    直接扫描 cases 目录下的测试文件，不解析 minitest 日志中的树形输出
    （日志带 ANSI 颜色码，落盘后中文前缀还会变成替换字符，不可靠）。
    """
    mapping = {}
    cases_dir = os.path.join(BASE_DIR, "cases")
    if not os.path.isdir(cases_dir):
        return mapping
    for name in sorted(os.listdir(cases_dir)):
        if not name.endswith(".py") or name.startswith("_") or name == "base_case.py":
            continue
        try:
            with open(os.path.join(cases_dir, name), "r", encoding="utf-8") as handle:
                text = handle.read()
        except Exception:
            continue
        for cls in re.findall(r"^class\s+(\w+)\s*\(", text, re.M):
            mapping[cls] = "cases." + name[:-3]
    return mapping


def parse_failures(output, pkg_map):
    """解析失败/错误用例，返回 [(包名, 用例方法名), ...]。"""
    failures = []
    for cls, case in FAIL_RE.findall(output):
        pkg = pkg_map.get(cls)
        if not pkg:
            continue
        if (pkg, case) not in failures:
            failures.append((pkg, case))
    return failures


RETRY_SUITE = os.path.join(BASE_DIR, ".suite.retry.json")


def build_retry_suite(pending):
    """把待重试用例按模块聚合，生成一份临时用例集。

    一次性跑完所有失败用例，只需付一次冷启动成本；同时避免
    「单个模块里只剩一条失败用例」时因首类竞态再次全组失败。
    """
    groups = {}
    for pkg, case in pending:
        groups.setdefault(pkg, []).append(case)
    units = [{"pkg": pkg, "case_list": cases} for pkg, cases in groups.items()]
    with open(RETRY_SUITE, "w", encoding="utf-8") as handle:
        json.dump({"pkg_list": units}, handle, ensure_ascii=False, indent=2)
    return RETRY_SUITE


def retry_failed_cases(minitest, args, config_path, output, attempts):
    """批量重跑失败的用例，返回 (合并输出, 仍未通过的用例列表)。

    开发者工具冷启动时，minium 在首帧渲染完成前注入 native hook 会抛
    `Cannot read properties of undefined (reading 'showToast')` 等错误，
    导致整个测试类的 setup 失败；此类失败重跑一次基本都能通过。
    """
    merged = output
    pkg_map = parse_case_packages()
    pending = parse_failures(output, pkg_map)
    try:
        for attempt in range(1, attempts + 1):
            if not pending:
                break
            log("第 %d/%d 轮重试：%d 条用例 %s" % (
                attempt, attempts, len(pending), ", ".join("%s.%s" % item for item in pending)))
            retry_args = argparse.Namespace(**vars(args))
            retry_args.module = ""
            retry_args.case = ""
            retry_args.suite = build_retry_suite(pending)
            _, retry_output = run_minitest(minitest, retry_args, config_path)
            merged += retry_output
            failed_now = set(parse_failures(retry_output, pkg_map))
            still = [item for item in pending if item in failed_now]
            for item in still:
                log("重试仍失败：%s.%s" % item)
            pending = still
    finally:
        if os.path.isfile(RETRY_SUITE):
            try:
                os.remove(RETRY_SUITE)
            except Exception:
                pass
    if pending:
        log("重试后仍有 %d 条失败：%s" % (len(pending),
                                     ", ".join("%s.%s" % item for item in pending)))
    else:
        log("重试后全部用例通过")
    return merged, pending


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):  # noqa: A003
        pass


def serve_report(port):
    report = find_report()
    if not report:
        log("未找到测试报告 index.html，无法启动预览服务")
        return
    relative = os.path.relpath(report, OUTPUT_DIR).replace(os.sep, "/")
    handler = functools.partial(QuietHandler, directory=OUTPUT_DIR)
    httpd = None
    for offset in range(10):
        try:
            httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port + offset), handler)
            break
        except OSError:
            continue
    if httpd is None:
        log("端口 %d 及后续端口均被占用，请用 --report-port 指定" % port)
        return

    url = "http://127.0.0.1:%d/%s" % (httpd.server_address[1], relative)
    log("报告预览地址：%s（Ctrl+C 退出）" % url)
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log("已停止报告预览服务")
    finally:
        httpd.server_close()


def parse_args():
    parser = argparse.ArgumentParser(description="IOE 小程序 minium 自动化测试入口")
    parser.add_argument("--platform", choices=["ide", "android", "ios"], default="ide", help="运行端：ide 模拟器 / android / ios 真机")
    parser.add_argument("--project-path", default="", help="小程序编译产物目录，默认 dist/dev/mp-weixin")
    parser.add_argument("--dev-tool", default="", help="微信开发者工具 CLI 路径")
    parser.add_argument("--serial", default="", help="真机序列号（adb devices）")
    parser.add_argument("--appid", default="", help="临时替换编译产物 appid（例如 touristappid 或自己的测试号），执行后还原")
    parser.add_argument("--auto-port", type=int, default=9420, help="minium 自动化端口，默认 9420")
    parser.add_argument("--close-ide", action="store_true", help="用例执行结束后关闭开发者工具（CI 场景）")
    parser.add_argument("--module", default="", help="只执行指定用例模块，例如 cases.test_03_staff_login_form；不填则按 suite.json 执行全部")
    parser.add_argument("--case", default="", help="配合 --module 只执行指定用例方法名")
    parser.add_argument("--suite", default="suite.json", help="用例集配置，默认 suite.json")
    parser.add_argument("--no-report", action="store_true", help="不生成 HTML 测试报告")
    parser.add_argument("--no-html-report", action="store_true", help="不生成可离线打开的单文件 report.html")
    parser.add_argument("--html-only", action="store_true", help="不执行用例，只根据 outputs 里的结果重新生成单文件 report.html")
    parser.add_argument("--no-retry", action="store_true", help="自动化通道异常时不自动重试")
    parser.add_argument("--no-warmup", action="store_true", help="不预先拉起自动化会话（小程序启动较慢时不建议）")
    parser.add_argument("--clean", action="store_true", help="运行前清空 outputs 目录（删除历史报告与截图）")
    parser.add_argument("--connect-only", action="store_true", help="只连接 run.py 预热的自动化会话（不执行 cli open/auto）")
    parser.add_argument("--restart-ide", action="store_true", help="运行前彻底重启开发者工具（推荐，避免脏会话）")
    parser.add_argument("--serve", action="store_true", help="执行完成后启动本地报告预览服务")
    parser.add_argument("--report-port", type=int, default=12345, help="报告预览端口，默认 12345")
    parser.add_argument("--element-timeout", type=int, default=15, help="元素等待超时（秒），默认 15")
    parser.add_argument("--boot-wait", type=int, default=45, help="预热后等待小程序首帧渲染的秒数，默认 45（旧版为 30，冷启动易失败）")
    parser.add_argument("--retry-failed", type=int, default=1, help="整轮结束后对失败用例自动重跑的轮数，默认 1，0 表示关闭")
    parser.add_argument("--prepare-only", action="store_true", help="只生成配置，不执行用例")
    parser.add_argument("--minitest", default="", help="自定义 minitest 可执行文件路径")
    return parser.parse_args()


def main():
    # Windows 控制台默认 GBK，minium 日志含 emoji/符号，避免打印时抛 UnicodeEncodeError
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(errors="replace")
            except Exception:
                pass
    args = parse_args()
    if args.case and not args.module:
        log("错误：--case 需要配合 --module 一起使用")
        return 2
    if sys.version_info < (3, 8):
        log("警告：minium 官方要求 Python 3.8+，当前版本为 %s" % sys.version.split()[0])

    if args.clean and os.path.isdir(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR, ignore_errors=True)
        log("已清空历史测试报告：%s" % OUTPUT_DIR)

    if args.html_only:
        return 0 if build_html_report() else 2

    config_path, project_path = build_config(args)
    if args.prepare_only:
        if args.module:
            log("配置已生成，可直接执行：minitest -m %s -c \"%s\" -g" % (args.module, config_path))
        else:
            log("配置已生成，可直接执行：minitest -s \"%s\" -c \"%s\" -g" % (os.path.join(BASE_DIR, args.suite), config_path))
        return 0


    minitest = find_minitest(args.minitest)
    if not minitest:
        log("未找到 minitest 命令，请先安装 minium：")
        log("  python -m pip install https://minitest.weixin.qq.com/minium/Python/dist/minium-latest.zip")
        return 2

    started_at = time.time()
    original_appid = None
    recover_appid(project_path)
    try:
        original_appid = patch_appid(project_path, args.appid)
        if args.restart_ide:
            restart_ide()
        if not args.no_warmup:
            try:
                with open(config_path, "r", encoding="utf-8") as handle:
                    cfg = json.load(handle)
                warmup(cfg["dev_tool_path"], project_path, cfg["test_port"], boot_wait=args.boot_wait)
            except Exception as exc:
                log("预热流程异常（忽略）：%s" % exc)

        code, output = run_minitest(minitest, args, config_path)
        if not args.no_retry and ("MiniTimeoutError" in output or "MiniConnectError" in output):
            log("检测到自动化通道异常（App.callWxMethod 超时），清理会话后重试一次 ...")
            free_port(args.auto_port)
            time.sleep(5)
            code, output = run_minitest(minitest, args, config_path)
        # 失败用例重试（可选），并用重试结果反推退出码：
        # minitest 本身在用例报错时也会返回 0，直接透传会让 CI 误判为通过
        pending = parse_failures(output, parse_case_packages())
        if args.retry_failed > 0 and pending:
            output, pending = retry_failed_cases(minitest, args, config_path, output, args.retry_failed)
        if pending:
            code = 1
        elif code:
            # 用例没能跑起来（用例集缺失、minitest 不可用等），保留原始退出码
            pass
        else:
            code = 0
    finally:
        restore_appid(project_path, original_appid)

    report = find_report()
    if not args.no_report and (not report or os.path.getmtime(report) < started_at):
        minireport = find_minireport()
        if minireport:
            log("未发现本次运行的报告，使用 minireport 重新生成 ...")
            subprocess.call([minireport, OUTPUT_DIR, OUTPUT_DIR], cwd=BASE_DIR)

    report = find_report()
    log("测试执行结束，退出码：%d" % code)
    if report:
        log("测试报告：%s" % report)
        log("查看报告：python -m http.server 12345 -d \"%s\"" % OUTPUT_DIR)
    elif not args.no_report:
        log("未生成测试报告，请检查 minitest 的 -g 参数是否生效")

    if not args.no_html_report:
        build_html_report()

    if args.serve:
        serve_report(args.report_port)
    return code


if __name__ == "__main__":
    sys.exit(main())
