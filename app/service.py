from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Any, Dict


def load_config(path_str: str = "config/env.json") -> Dict[str, Any]:
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(f"Missing config file: {path_str}")
    return json.loads(path.read_text(encoding="utf-8"))


def build_output(branch: str, build_number: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    env = cfg["environment"]
    service = cfg["service_name"]
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "branch": branch,
        "environment": env,
        "build_number": build_number,
        "service": service,
        "log_level": cfg["log_level"],
        "replicas": cfg["replicas"],
        "url": f"https://{env}.example.internal/{service}",
    }


def main() -> None:
    branch = os.getenv("BRANCH_NAME", os.getenv("GIT_BRANCH", "local"))
    build_number = os.getenv("BUILD_NUMBER", "0")
    cfg = load_config(os.getenv("ENV_CONFIG_FILE", "config/env.json"))
    output = build_output(branch, build_number, cfg)

    print(f"[BRANCH: {output['branch']} | ENV: {output['environment']}]")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
