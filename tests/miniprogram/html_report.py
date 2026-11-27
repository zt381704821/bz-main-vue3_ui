# -*- coding: utf-8 -*-
"""单文件 HTML 测试报告生成器。

把 minium 的 outputs 目录汇总成一个可离线双击打开的 HTML，包含：
- 执行环境（平台、设备、基础库、minium / Python / 开发者工具版本、产物目录、执行命令）
- 汇总统计（总数 / 通过 / 失败 / 跳过 / 成功率 / 总耗时）
- 按模块统计与通过率
- 每条用例的执行顺序、耗时、断言明细、失败堆栈、截图
"""
from __future__ import print_function

import glob
import json
import os
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")


def _pretty_time(value):
    """minium 记录格式 20261025 16:42:30 -> 2026-10-25 16:42:30。"""
    text = (value or "").strip()
    if len(text) >= 15 and text[:8].isdigit():
        return "%s-%s-%s %s" % (text[:4], text[4:6], text[6:8], text[9:])
    return text


def _short_module(module):
    """把 F:.XCX...cases.test_01_app_launch 还原成 test_01_app_launch。"""
    if not module:
        return "未知模块"
    text = module.replace("\\", "/")
    if "cases." in text:
        return text.split("cases.")[-1]
    return text.split("/")[-1] or module


def _image_data_uri(path, limit=900 * 1024):
    try:
        if os.path.getsize(path) > limit:
            return ""
        with open(path, "rb") as handle:
            raw = handle.read()
    except Exception:
        return ""
    import base64

    return "data:image/png;base64,%s" % base64.b64encode(raw).decode("ascii")


def load_skip_classes():
    """找出被 @unittest.skip 标记的用例类。"""
    import importlib

    skipped = set()
    sys.path.insert(0, BASE_DIR)
    try:
        for path in sorted(glob.glob(os.path.join(BASE_DIR, "cases", "*.py"))):
            name = os.path.splitext(os.path.basename(path))[0]
            if name.startswith("__"):
                continue
            try:
                module = importlib.import_module("cases.%s" % name)
            except Exception:
                continue
            for value in vars(module).values():
                if isinstance(value, type) and getattr(value, "__unittest_skip__", False):
                    skipped.add(value.__name__)
    finally:
        if BASE_DIR in sys.path:
            sys.path.remove(BASE_DIR)
    return skipped


def collect(outputs_dir=None):
    outputs_dir = outputs_dir or OUTPUT_DIR
    skip_classes = load_skip_classes()
    latest = {}
    for result_path in glob.glob(os.path.join(outputs_dir, "20*", "*", "*", "result.json")):
        try:
            with open(result_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except Exception:
            continue
        case = data.get("case_name") or ""
        if not case:
            continue
        start = data.get("start_timestamp") or 0
        if case in latest and (latest[case].get("_start") or 0) >= start:
            continue
        stop = data.get("stop_timestamp") or 0
        try:
            cost = float(stop) - float(start)
        except (TypeError, ValueError):
            cost = 0.0
        system_info = (data.get("device") or {}).get("system_info") or {}
        cls = data.get("test_type") or ""
        # 只有真的没执行（无断言）才按类级 skip 处理：
        # skip 标记由 import 时读取 __unittest_skip__ 得到，而带 skipUnless 的类
        # 在环境变量就绪时会实际执行并通过，不能覆盖真实结果
        has_asserts = bool(data.get("assert_total") or data.get("assert_list"))
        if cls in skip_classes and not has_asserts:
            status = "skipped"
        elif data.get("is_error"):
            status = "error"
        elif data.get("is_failure") or not data.get("success"):
            status = "failed"
        else:
            status = "passed"

        asserts = []
        for item in data.get("assert_list") or []:
            if isinstance(item, dict):
                asserts.append({
                    "name": item.get("name") or "assert",
                    "ret": bool(item.get("ret")),
                    "msg": item.get("msg") or "",
                })

        shots = [_image_data_uri(png) for png in sorted(glob.glob(os.path.join(os.path.dirname(result_path), "*.png")))]
        latest[case] = {
            "case": case,
            "cls": cls,
            "module": _short_module(data.get("module") or ""),
            "doc": data.get("case_doc") or "",
            "status": status,
            "run_time": _pretty_time(data.get("run_time")),
            "cost": round(cost, 2) if cost > 0 else 0.0,
            "asserts": asserts,
            "assert_total": len(asserts),
            "assert_pass": len([item for item in asserts if item["ret"]]),
            "failures": (data.get("failures") or "").strip(),
            "errors": (data.get("errors") or "").strip(),
            "error_type": data.get("error_type") or "",
            "error_value": data.get("error_value") or "",
            "filename": os.path.basename(data.get("filename") or ""),
            "line": data.get("failed_line_num") or -1,
            "shots": [item for item in shots if item],
            "device": system_info.get("model") or "",
            "system": system_info.get("system") or "",
            "sdk": system_info.get("SDKVersion") or "",
            "screen": "%sx%s@%sx" % (
                system_info.get("screenWidth") or "-",
                system_info.get("screenHeight") or "-",
                system_info.get("pixelRatio") or "-",
            ) if system_info else "",
            "appid": data.get("appId") or "",
            "appname": data.get("appName") or "",
            "_start": start,
            "_stop": stop,
            "_run": os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(result_path)))),
        }
    cases = sorted(latest.values(), key=lambda item: (item["module"], item["case"]))
    return cases


def collect_environment():
    env = {
        "python": sys.version.split()[0],
        "minium": "",
        "devtool": "",
        "platform": "ide",
        "project": "",
        "appid": "",
        "command": "",
        "os": "%s %s" % (os.name, sys.platform),
    }
    try:
        import minium

        env["minium"] = getattr(minium, "__version__", "") or ""
    except Exception:
        pass
    config_path = os.path.join(BASE_DIR, "configs", "config.ide.json")
    config = {}
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as handle:
                config = json.load(handle)
        except Exception:
            config = {}
    env["platform"] = config.get("platform") or "ide"
    env["project"] = config.get("project_path") or os.path.join(REPO_ROOT, "dist", "build", "mp-weixin")
    dev_tool = config.get("dev_tool_path") or ""
    if dev_tool:
        env["devtool"] = os.path.dirname(dev_tool)
        package = os.path.join(os.path.dirname(dev_tool), "code", "package.nw", "package.json")
        try:
            with open(package, "r", encoding="utf-8") as handle:
                env["devtool"] = "%s (v%s)" % (env["devtool"], json.load(handle).get("version", ""))
        except Exception:
            pass
    project_config = os.path.join(env["project"], "project.config.json")
    try:
        with open(project_config, "r", encoding="utf-8") as handle:
            env["appid"] = json.load(handle).get("appid", "")
    except Exception:
        pass
    return env


def build_data(outputs_dir=None):
    cases = collect(outputs_dir)
    if not cases:
        return None
    env = collect_environment()

    devices = sorted({case["device"] for case in cases if case["device"]})
    systems = sorted({case["system"] for case in cases if case["system"]})
    sdks = sorted({case["sdk"] for case in cases if case["sdk"]})
    run_times = sorted(case["run_time"] for case in cases if case["run_time"])
    # 合并多次运行时，按「批次」分别计算时间线基准，总耗时取各用例耗时之和
    bases = {}
    for case in cases:
        key = case.get("_run") or ""
        start = case.get("_start") or 0
        if not start:
            continue
        if key not in bases or start < bases[key]:
            bases[key] = start
    total_cost = round(sum(c["cost"] for c in cases), 1)

    stats = {
        "total": len(cases),
        "passed": len([c for c in cases if c["status"] == "passed"]),
        "failed": len([c for c in cases if c["status"] == "failed"]),
        "error": len([c for c in cases if c["status"] == "error"]),
        "skipped": len([c for c in cases if c["status"] == "skipped"]),
        "asserts": sum(c["assert_total"] for c in cases),
    }
    executed = stats["total"] - stats["skipped"]
    stats["rate"] = round((stats["passed"] * 100.0 / executed), 1) if executed else 0.0
    stats["total_cost"] = total_cost
    stats["avg_cost"] = round(sum(c["cost"] for c in cases) / len(cases), 2) if cases else 0
    stats["max_cost"] = max([c["cost"] for c in cases] or [0])

    modules = {}
    for case in cases:
        item = modules.setdefault(case["module"], {
            "module": case["module"], "total": 0, "passed": 0, "failed": 0,
            "skipped": 0, "asserts": 0, "cost": 0.0, "cls": case["cls"],
        })
        item["total"] += 1
        item["asserts"] += case["assert_total"]
        item["cost"] = round(item["cost"] + case["cost"], 2)
        if case["status"] == "passed":
            item["passed"] += 1
        elif case["status"] == "skipped":
            item["skipped"] += 1
        else:
            item["failed"] += 1
    module_list = sorted(modules.values(), key=lambda item: item["module"])

    for case in cases:
        base = bases.get(case.get("_run") or "", 0)
        case["offset"] = round((case["_start"] - base), 2) if base and case.get("_start") else 0
        case.pop("_start", None)
        case.pop("_stop", None)
        case.pop("_run", None)

    meta = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "platform": env["platform"],
        "device": " / ".join(devices) or "-",
        "system": " / ".join(systems) or "-",
        "sdk": ", ".join(sdks) or "-",
        "screen": cases[0]["screen"] if cases else "",
        "appid": env["appid"] or (cases[0]["appid"] if cases else ""),
        "appname": cases[0]["appname"] if cases else "",
        "project": env["project"],
        "python": env["python"],
        "minium": env["minium"] or "-",
        "devtool": env["devtool"] or "-",
        "os": env["os"],
        "span": (run_times[0] + " ~ " + run_times[-1][11:]) if run_times else "-",
        "duration": total_cost,
        "runs": len(bases) or 1,
    }
    return {"meta": meta, "stats": stats, "modules": module_list, "cases": cases}


HTML_TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>小程序 UI 自动化测试报告</title>
<style>
:root{--bg:#f5f6fa;--card:#fff;--text:#1e2430;--muted:#6b7280;--line:#e5e8f0;
--ok:#0f9d58;--bad:#e5484d;--warn:#d97706;--primary:#2563eb;--skip:#8b93a7}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
font:14px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding:26px 20px 70px}
header{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;justify-content:space-between;margin-bottom:18px}
h1{font-size:23px;margin:0}
.badge{display:inline-block;padding:3px 10px;border-radius:20px;font-size:12px;
background:#e8efff;color:var(--primary);margin-left:8px;vertical-align:middle}
.env{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px 18px;
background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin-bottom:18px}
.env div{font-size:12.5px;color:var(--muted);word-break:break-all}
.env b{color:var(--text);font-weight:600;margin-right:6px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin-bottom:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.card .num{font-size:25px;font-weight:650;line-height:1.15}
.card .lbl{color:var(--muted);font-size:12px;margin-top:3px}
.card.ok .num{color:var(--ok)} .card.bad .num{color:var(--bad)}
.card.warn .num{color:var(--warn)} .card.all .num{color:var(--primary)}
h2{font-size:15px;margin:24px 0 10px;color:var(--text)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);
border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:10px 13px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#fafbfe;font-size:12px;color:var(--muted);font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:none}
.tag{display:inline-block;padding:2px 9px;border-radius:20px;font-size:12px;font-weight:600;white-space:nowrap}
.tag.passed{background:#e7f7ef;color:var(--ok)}
.tag.failed,.tag.error{background:#fdeaea;color:var(--bad)}
.tag.skipped{background:#fff3e0;color:var(--warn)}
.mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:12.5px}
.muted{color:var(--muted);font-size:12.5px}
.bar{height:7px;border-radius:6px;background:#eef0f6;overflow:hidden;min-width:80px}
.bar i{display:block;height:100%;background:var(--ok)}
.bar i.part{background:var(--warn)}
.bar i.none{background:var(--bad)}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:10px 0 12px}
.toolbar input,.toolbar select{padding:8px 12px;border:1px solid var(--line);border-radius:9px;
background:#fff;font-size:13px;outline:none;min-width:170px}
.toolbar input:focus,.toolbar select:focus{border-color:var(--primary)}
.btn{padding:7px 13px;border:1px solid var(--line);background:#fff;border-radius:9px;
cursor:pointer;font-size:13px;color:var(--text)}
.btn.active{background:var(--primary);border-color:var(--primary);color:#fff}
tr.case-row{cursor:pointer}
tr.case-row:hover{background:#fafbff}
tr.case-row.open{background:#f2f6ff}
.detail{background:#fbfbfd}
.detail .inner{padding:12px 16px}
.detail pre{white-space:pre-wrap;word-break:break-word;background:#fff;border:1px solid var(--line);
border-radius:8px;padding:12px;max-height:360px;overflow:auto;margin:6px 0 0;font-size:12.5px}
.detail img{max-width:100%;border:1px solid var(--line);border-radius:8px;margin-top:10px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.chip{font-size:12px;padding:2px 8px;border-radius:14px;background:#eef7f1;color:var(--ok)}
.chip.bad{background:#fdeaea;color:var(--bad)}
.gantt{position:relative;height:8px;background:#eef0f6;border-radius:6px;overflow:hidden;min-width:120px}
.gantt i{position:absolute;top:0;height:100%;background:var(--primary);border-radius:6px;opacity:.85}
.gantt i.skipped{background:var(--skip)}
.gantt i.bad{background:var(--bad)}
.foot{margin-top:22px;color:var(--muted);font-size:12px;line-height:1.9}
@media print{body{background:#fff}.toolbar{display:none}.wrap{max-width:none}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>小程序 UI 自动化测试报告<span class="badge" id="platform"></span></h1>
      <div class="muted" id="span"></div>
    </div>
    <div class="muted" id="generated"></div>
  </header>

  <div class="env" id="env"></div>

  <div class="cards">
    <div class="card all"><div class="num" id="s-total">0</div><div class="lbl">用例总数</div></div>
    <div class="card ok"><div class="num" id="s-pass">0</div><div class="lbl">通过</div></div>
    <div class="card bad"><div class="num" id="s-fail">0</div><div class="lbl">失败 / 错误</div></div>
    <div class="card warn"><div class="num" id="s-skip">0</div><div class="lbl">跳过</div></div>
    <div class="card all"><div class="num" id="s-rate">0%</div><div class="lbl">执行通过率</div></div>
    <div class="card all"><div class="num" id="s-time">0s</div><div class="lbl">执行总耗时</div></div>
  </div>

  <h2>按模块统计</h2>
  <table>
    <thead><tr><th>模块</th><th>用例类</th><th>用例数</th><th>通过</th><th>跳过</th><th>失败</th>
    <th>断言数</th><th>耗时</th><th>通过率</th></tr></thead>
    <tbody id="modules"></tbody>
  </table>

  <h2>用例执行明细</h2>
  <div class="toolbar">
    <input id="q" placeholder="搜索用例 / 说明 / 模块">
    <select id="m"><option value="">全部模块</option></select>
    <button class="btn active" data-f="all">全部</button>
    <button class="btn" data-f="passed">通过</button>
    <button class="btn" data-f="failed">失败</button>
    <button class="btn" data-f="skipped">跳过</button>
  </div>
  <table>
    <thead><tr><th>结果</th><th>模块</th><th>用例</th><th>说明</th><th>断言</th><th>耗时</th><th>执行时间</th><th>时间线</th></tr></thead>
    <tbody id="rows"></tbody>
  </table>

  <div class="foot" id="foot"></div>
</div>
<script id="data" type="application/json">__DATA__</script>
<script>
(function(){
  var data = JSON.parse(document.getElementById('data').textContent);
  var cases = data.cases, meta = data.meta, stats = data.stats, modules = data.modules;
  var filter = 'all', keyword = '', moduleFilter = '';
  var label = {passed:'通过', failed:'失败', error:'错误', skipped:'跳过'};

  function el(tag, cls, txt){var e=document.createElement(tag); if(cls)e.className=cls; if(txt!=null)e.textContent=txt; return e;}
  function statusOf(c){ return c.status === 'error' ? 'failed' : c.status; }

  document.getElementById('platform').textContent = (meta.platform || '').toUpperCase();
  document.getElementById('span').textContent = '执行区间：' + meta.span + '　|　总耗时：' + meta.duration + 's';
  document.getElementById('generated').textContent = '报告生成时间：' + meta.generated;
  document.getElementById('s-total').textContent = stats.total;
  document.getElementById('s-pass').textContent = stats.passed;
  document.getElementById('s-fail').textContent = stats.failed + stats.error;
  document.getElementById('s-skip').textContent = stats.skipped;
  document.getElementById('s-rate').textContent = stats.rate + '%';
  document.getElementById('s-time').textContent = stats.total_cost + 's';

  var envItems = [
    ['运行平台', meta.platform + '（' + meta.device + '）'],
    ['运行批次', meta.runs + ' 次（多次运行结果已按用例合并，取最新一次）'],
    ['系统版本', meta.system + '　基础库 ' + meta.sdk],
    ['屏幕', meta.screen],
    ['小程序 AppID', meta.appid || '未识别'],
    ['编译产物', meta.project],
    ['minium / Python', meta.minium + ' / ' + meta.python],
    ['开发者工具', meta.devtool],
    ['用例统计', stats.total + ' 条（通过 ' + stats.passed + '，失败 ' + (stats.failed + stats.error) + '，跳过 ' + stats.skipped + '），断言 ' + stats.asserts + ' 个'],
    ['耗时', '总 ' + stats.total_cost + 's，平均 ' + stats.avg_cost + 's/条，最长 ' + stats.max_cost + 's']
  ];
  envItems.forEach(function(pair){
    var box = el('div');
    box.appendChild(el('b', '', pair[0] + '：'));
    box.appendChild(document.createTextNode(pair[1]));
    document.getElementById('env').appendChild(box);
  });

  var mBody = document.getElementById('modules');
  modules.forEach(function(m){
    var tr = el('tr');
    tr.appendChild(el('td','mono',m.module));
    tr.appendChild(el('td','muted',m.cls));
    tr.appendChild(el('td','',m.total));
    tr.appendChild(el('td','',m.passed));
    tr.appendChild(el('td','muted',m.skipped));
    tr.appendChild(el('td','',m.failed || ''));
    tr.appendChild(el('td','muted',m.asserts));
    tr.appendChild(el('td','muted',m.cost + 's'));
    var td = el('td');
    var rate = Math.round(m.passed * 100 / m.total);
    var bar = el('div','bar');
    var fill = el('i', rate >= 100 ? '' : (m.failed ? 'none' : 'part'));
    fill.style.width = rate + '%';
    bar.appendChild(fill);
    td.appendChild(bar);
    td.appendChild(el('div','muted',rate + '%'));
    tr.appendChild(td);
    mBody.appendChild(tr);

    var opt = el('option', '', m.module + '（' + m.total + '）');
    opt.value = m.module;
    document.getElementById('m').appendChild(opt);
  });

  var maxCost = Math.max.apply(null, cases.map(function(c){return c.cost || 0;}).concat([1]));

  function render(){
    var body = document.getElementById('rows');
    body.innerHTML = '';
    var list = cases.filter(function(c){
      if(filter === 'failed') return c.status === 'failed' || c.status === 'error';
      if(filter !== 'all') return c.status === filter;
      return true;
    }).filter(function(c){
      if(moduleFilter && c.module !== moduleFilter) return false;
      if(!keyword) return true;
      var s = (c.case + ' ' + c.cls + ' ' + c.doc + ' ' + c.module).toLowerCase();
      return s.indexOf(keyword) >= 0;
    });

    list.forEach(function(c){
      var tr = el('tr','case-row');
      var td1 = el('td');
      td1.appendChild(el('span','tag ' + statusOf(c), label[c.status] || c.status));
      tr.appendChild(td1);
      tr.appendChild(el('td','muted',c.module));
      tr.appendChild(el('td','mono',c.case));
      tr.appendChild(el('td','',c.doc));
      tr.appendChild(el('td','muted',c.assert_total ? (c.assert_pass + '/' + c.assert_total) : '-'));
      tr.appendChild(el('td','muted',c.cost + 's'));
      tr.appendChild(el('td','muted',c.run_time));

      var tdT = el('td');
      var gantt = el('div','gantt');
      var bar = el('i', c.status === 'skipped' ? 'skipped' : ((c.status === 'failed' || c.status === 'error') ? 'bad' : ''));
      bar.style.left = (100 * (c.offset || 0) / Math.max(meta.duration, 0.1)) + '%';
      bar.style.width = Math.max(1.5, 100 * (c.cost || 0) / Math.max(meta.duration, 0.1)) + '%';
      gantt.appendChild(bar);
      tdT.appendChild(gantt);
      tdT.appendChild(el('div','muted','+' + (c.offset || 0) + 's'));
      tr.appendChild(tdT);

      body.appendChild(tr);

      tr.addEventListener('click', function(){
        var next = tr.nextElementSibling;
        if(next && next.classList.contains('detail-row')){ next.remove(); tr.classList.remove('open'); return; }
        tr.classList.add('open');
        var dt = el('tr','detail-row');
        var td = el('td','detail');
        var inner = el('div','inner');
        if(c.asserts && c.asserts.length){
          inner.appendChild(el('div','muted','断言明细（' + c.assert_pass + '/' + c.assert_total + ' 通过）'));
          var chips = el('div','chips');
          c.asserts.forEach(function(a){
            var tip = a.name + (a.ret ? '' : ('：' + (a.msg || '失败')));
            chips.appendChild(el('span','chip' + (a.ret ? '' : ' bad'), tip));
          });
          inner.appendChild(chips);
        }
        if(c.failures){ inner.appendChild(el('div','muted','失败信息')); inner.appendChild(el('pre','',c.failures)); }
        if(c.errors){ inner.appendChild(el('div','muted','错误信息')); inner.appendChild(el('pre','',c.errors)); }
        if(!c.failures && !c.errors){
          var info = [];
          if(c.filename) info.push('用例文件：' + c.filename + (c.line > 0 ? (' 第 ' + c.line + ' 行') : ''));
          info.push('执行时间：' + c.run_time + '　耗时：' + c.cost + 's　相对开始：+' + (c.offset || 0) + 's');
          if(c.error_type) info.push('异常类型：' + c.error_type);
          inner.appendChild(el('div','muted', info.join('　|　')));
        }
        if(c.shots && c.shots.length){
          inner.appendChild(el('div','muted','截图'));
          c.shots.forEach(function(src){ var img = el('img'); img.src = src; inner.appendChild(img); });
        }
        td.appendChild(inner);
        dt.appendChild(td);
        tr.after(dt);
      });
    });
    document.getElementById('foot').innerHTML = '';
    document.getElementById('foot').appendChild(el('div','', '共 ' + list.length + ' 条（筛选后）／全部 ' + stats.total + ' 条'));
    document.getElementById('foot').appendChild(el('div','', '提示：点击任意用例行可展开断言明细、异常堆栈与截图；本文件已内联全部数据，可离线查看。'));
  }

  document.getElementById('q').addEventListener('input', function(e){ keyword = e.target.value.trim().toLowerCase(); render(); });
  document.getElementById('m').addEventListener('change', function(e){ moduleFilter = e.target.value; render(); });
  Array.prototype.forEach.call(document.querySelectorAll('.btn'), function(btn){
    btn.addEventListener('click', function(){
      Array.prototype.forEach.call(document.querySelectorAll('.btn'), function(b){ b.classList.remove('active'); });
      btn.classList.add('active'); filter = btn.dataset.f; render();
    });
  });
  render();
})();
</script>
</body>
</html>
"""


def build(outputs_dir=None, target=None):
    outputs_dir = outputs_dir or OUTPUT_DIR
    data = build_data(outputs_dir)
    if not data:
        return ""
    payload = json.dumps(data, ensure_ascii=False)
    html = HTML_TPL.replace("__DATA__", payload.replace("</", "<\\/"))
    target = target or os.path.join(outputs_dir, "report.html")
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(html)
    return target


def _main():
    import argparse

    parser = argparse.ArgumentParser(description="根据 minium outputs 生成单文件 HTML 报告")
    parser.add_argument("outputs", nargs="?", default=OUTPUT_DIR, help="minium outputs 目录，默认 tests/miniprogram/outputs")
    parser.add_argument("-o", "--output", default="", help="输出的 html 路径，默认 <outputs>/report.html")
    args = parser.parse_args()

    data = build_data(args.outputs)
    if not data:
        print("没有可用的测试结果：%s" % args.outputs)
        return 1
    path = build(args.outputs, args.output or None)
    stats = data["stats"]
    print("报告已生成：%s" % path)
    print(
        "用例 %d 条：通过 %d，失败 %d，跳过 %d，断言 %d 个，耗时 %.1fs"
        % (stats["total"], stats["passed"], stats["failed"] + stats["error"], stats["skipped"], stats["asserts"], stats["total_cost"])
    )
    return 0


if __name__ == "__main__":
    sys.exit(_main())
