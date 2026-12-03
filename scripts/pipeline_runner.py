import json
import subprocess
import sys
from app.service import build_output, load_config


def validate_config(cfg: dict, expected_env: str, min_replicas: int, disallowed_levels: set[str]) -> None:
    assert cfg.get("environment") == expected_env, (
        f"Expected environment '{expected_env}', got '{cfg.get('environment')}'"
    )
    assert cfg.get("replicas", 0) >= min_replicas, (
        f"Environment '{expected_env}' requires at least {min_replicas} replicas"
    )
    assert cfg.get("log_level") not in disallowed_levels, (
        f"Log level '{cfg.get('log_level')}' is not allowed in '{expected_env}'"
    )


def run_cmd(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    if proc.stdout:
        print(proc.stdout.strip())
    return proc.stdout


def main() -> None:
    if len(sys.argv) != 6:
        raise SystemExit(
            "Usage: pipeline_runner.py <branch> <expected_env> <build_number> <min_replicas> <disallowed_levels_csv>"
        )

    branch, expected_env, build_number, min_replicas_str, disallowed_csv = sys.argv[1:]
    min_replicas = int(min_replicas_str)
    disallowed_levels = {x.strip() for x in disallowed_csv.split(",") if x.strip()}

    print(f"=== START | BRANCH: {branch} | ENV: {expected_env} | BUILD: #{build_number} ===")

    cfg = load_config("config/env.json")
    validate_config(cfg, expected_env, min_replicas, disallowed_levels)
    run_cmd([sys.executable, "-m", "unittest", "discover", "-s", "tests"])

    payload = build_output(branch, build_number, cfg)
    report_path = f"report-{branch}-{build_number}.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"[DEPLOY SIM] BRANCH: {branch} -> ENV: {expected_env} | REPLICAS: {cfg['replicas']}")
    print(json.dumps(payload, indent=2))
    print(f"=== DONE  | BRANCH: {branch} | ENV: {expected_env} | REPORT: {report_path} ===")


if __name__ == "__main__":
    main()
