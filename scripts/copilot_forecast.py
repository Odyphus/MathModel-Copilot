"""Explicit local rolling forecast reports; no authority mutation or tuning."""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

from copilot_data import DataError, _unique_fields, binding, project_path

STARTER = Path(__file__).resolve().parents[1] / "templates/shared/code_starter/forecasting.py"
spec = importlib.util.spec_from_file_location("_copilot_forecasting", STARTER)
forecasting = importlib.util.module_from_spec(spec)
spec.loader.exec_module(forecasting)


def evaluate(root, reference):
    spec_binding = binding(root, reference)
    declaration = json.loads(project_path(root, reference).read_text(encoding="utf-8-sig"),
                             object_pairs_hook=_unique_fields)
    forecasting.fields(declaration, {"schema_version", "source", "columns", "unit", "policy"}, "回测声明")
    if declaration["schema_version"] != "1.0" or not isinstance(declaration["unit"], str) or not declaration["unit"].strip():
        raise DataError("回测 schema_version 必须为 1.0，并明确目标单位")
    forecasting.fields(declaration["source"], {"path", "encoding"}, "source")
    columns = declaration["columns"]
    forecasting.fields(columns, {"time", "available_at", "value"}, "columns")
    if any(not isinstance(c, str) or not c.strip() for c in columns.values()) or len(set(columns.values())) != 3:
        raise DataError("columns 须声明三个不同的源列名")
    source = project_path(root, declaration["source"]["path"])
    source_binding = binding(root, declaration["source"]["path"])
    try:
        with source.open(encoding=declaration["source"]["encoding"], newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            names = reader.fieldnames
            if (not names or any(not n.strip() for n in names) or len(set(names)) != len(names)
                    or not set(columns.values()) <= set(names)):
                raise DataError("源表列名为空、重复或缺少声明列")
            rows = []
            for number, row in enumerate(reader, 2):
                if None in row or None in row.values():
                    raise DataError(f"第 {number} 行列数与表头不一致")
                try:
                    rows.append({"time": row[columns["time"]], "available_at": row[columns["available_at"]],
                                 "value": float(row[columns["value"]])})
                except (TypeError, ValueError) as exc:
                    raise DataError(f"第 {number} 行目标值缺失或非数值") from exc
    except (LookupError, UnicodeError, csv.Error) as exc:
        raise DataError("预测源表编码或 CSV 结构无效，请检查 source.encoding 和引号") from exc
    report = forecasting.rolling_backtest(rows, declaration["policy"])
    if binding(root, declaration["source"]["path"]) != source_binding or binding(root, reference) != spec_binding:
        raise DataError("回测期间源数据或策略已变化，请重新运行")
    report["unit"] = declaration["unit"]
    report["bindings"] = {"source": source_binding, "spec": spec_binding,
                          "implementation_sha256": hashlib.sha256(STARTER.read_bytes()).hexdigest().upper()}
    return report


def overview(report):
    """Describe matched forecasts only. Keep the stored v1.0 report unchanged."""
    windows = report["forecasts"]
    unique = len({r["target_time"] for r in windows})
    horizons = []
    for horizon, scores in report["by_horizon"].items():
        group = [r for r in windows if r["horizon"] == int(horizon)]
        better = sum(abs(r["error"]) < abs(r["baseline_error"]) for r in group)
        tied = sum(abs(r["error"]) == abs(r["baseline_error"]) for r in group)
        horizons.append({"steps": int(horizon), "minutes": int(horizon) * report["policy"]["frequency_minutes"],
                         "MAE": scores["MAE"], "baseline_MAE": scores["baseline_MAE"],
                         "better": better, "tied": tied, "worse": len(group) - better - tied})
    worst = max(windows, key=lambda window: abs(window["error"]))
    repeated = len(windows) - unique
    return {"forecast_instances": len(windows), "distinct_target_times": unique,
            "repeated_target_instances": repeated, "by_horizon": horizons,
            "largest_absolute_error": {"origin": worst["origin"], "target_time": worst["target_time"],
                                       "steps": worst["horizon"], "absolute_error": abs(worst["error"]),
                                       "baseline_absolute_error": abs(worst["baseline_error"])},
            "scope": ("同一目标时点有多次预测，误差按预测实例统计。" if repeated else "")
                     + "逐次比较绝对误差。目标时点数不能当作独立样本数。"}


def run(root, reference, output):
    target = project_path(root, output, exists=False)
    if target.exists():
        raise DataError("回测报告已存在；请使用新路径保留旧证据")
    report = evaluate(root, reference)
    content = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8") as handle:
        handle.write(content)
    return {"report": output, "metrics": report["metrics"], "unit": report["unit"],
            "overview": overview(report), "verified": False,
            "scope": "本地回测产物；尚未登记并通过独立检查"}


def verify(root, reference, output):
    saved = json.loads(project_path(root, output).read_text(encoding="utf-8"), object_pairs_hook=_unique_fields)
    current = evaluate(root, reference)
    # Python considers True == 1. A changed JSON type must not pass replay.
    if json.dumps(saved, sort_keys=True, allow_nan=False) != json.dumps(current, sort_keys=True, allow_nan=False):
        raise DataError("回测报告与当前源数据、策略或实现不一致")
    return {"report": output, "replayed": True, "verified": False,
            "overview": overview(current), "unit": current["unit"],
            "scope": "同实现重放一致；不能代替独立校验或模型有效性判断"}


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    for name in ("run", "replay"):
        command = commands.add_parser(name)
        command.add_argument("--project-root", required=True, type=Path)
        command.add_argument("--spec", required=True, help="项目相对 JSON：source/columns/unit/policy；示例 templates/copilot/forecast_spec.json")
        command.add_argument("--output", required=True, help="项目相对报告 JSON；run 不覆盖旧文件")
    return p


def execute(args):
    function = run if args.command == "run" else verify
    return function(args.project_root, args.spec, args.output)


if __name__ == "__main__":
    print(json.dumps(execute(parser().parse_args()), ensure_ascii=False, indent=2, allow_nan=False))
