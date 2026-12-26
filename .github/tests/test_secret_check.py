"""Offline fixture. Run with Python, PyYAML and a verified Trivy 0.77.0 executable path."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import yaml


def check(scanner):
    workflow = Path(__file__).parents[1] / "workflows/secret-check.yml"
    config = yaml.safe_load(workflow.read_text())
    assert config["permissions"] == {"contents": "read"}
    script = config["jobs"]["check"]["steps"][1]["run"]
    assert "secrets." not in script
    # Substitute a local binary for the release download only.
    script = (
        script[:script.index("curl -fsSL")] + 'ln -s "$SCANNER" trivy\n'
        + script[script.index("printf 'disable-allow-rules:"):]
    )
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        repo = root / "fixture"
        repo.mkdir()
        env = {
            "PATH": os.environ["PATH"], "HOME": directory, "RUNNER_TEMP": directory,
            "SCANNER": str(scanner.resolve()), "GITHUB_WORKSPACE": str(repo),
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        subprocess.run(["git", "init", "--quiet"], cwd=repo, env=env, check=True)

        def run():
            subprocess.run(["git", "add", "."], cwd=repo, env=env, check=True)
            result = subprocess.run(
                ["bash", "-c", script], cwd=repo, env=env, capture_output=True, text=True,
            )
            assert not list(root.glob("secret-check.*"))
            assert dummy not in result.stdout + result.stderr
            return result

        dummy = "ghp_" + "0123456789abcdef" * 2 + "1234"
        (root / "outside").write_text(dummy)
        (repo / "link").symlink_to(root / "outside")
        (repo / "yarn.lock").write_text("resolved: https://registry.example.test/demo.tgz")
        assert run().returncode == 0
        files = [
            "README.md", "secret.yaml", "nested dir/package-lock.json", "package-lock.json",
            "pnpm-lock.yaml", "go.sum", "go.mod", "yarn.lock", "Gemfile.lock", "Pipfile.lock",
        ]
        for name in files:
            file = repo / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(json.dumps({"token": dummy}))
        result = run()
        assert result.returncode == 1
        hits = [json.loads(line) for line in result.stdout.splitlines() if line.startswith('["')]
        assert sorted(hits) == sorted([name, 1, "github-pat"] for name in files), hits


if __name__ == "__main__":
    check(Path(sys.argv[1]))
    print("Tracked text, symlink, redaction and location fixtures passed.")
