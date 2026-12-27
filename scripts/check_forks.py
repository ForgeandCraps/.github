"""Read-only comparison of project branches. Requires Python 3.10+ and Git."""
import argparse
import os
import subprocess
import sys

PROJECTS = {
    "nimWorld": ("NimAgentLibrary", "nimML", "nimfactory", "Omnitest", "nimgraph"),
    "Game-generation": ("Le-vaisseau", "nimGen_pyGen", "noyau-universel", "LeGerme", "Talevyr"),
    "ForgeandCraps": ("Double-Miroir", "Sylve"),
}
FULL = {"Le-vaisseau", "nimGen_pyGen", "noyau-universel"}
EXTRA = {"LeGerme": "lh-germes-playtest-01", "Omnitest": "results"}


def heads(owner, repo):
    data = subprocess.run(
        ["git", "ls-remote", "--heads", f"https://github.com/{owner}/{repo}.git"],
        check=True, capture_output=True, text=True, timeout=60,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    ).stdout
    refs = {}
    for line in data.splitlines():
        sha, ref = line.split("\t")
        if not ref.startswith("refs/heads/"):
            raise ValueError("unexpected ref")
        refs[ref.removeprefix("refs/heads/")] = sha
    if not refs:
        raise ValueError("no branches returned")
    return refs


def compare(repo, source, fork, everything=False):
    wanted = {"main"}
    if repo in FULL or everything:
        wanted.update(source)
        wanted.update(fork)
    if repo in EXTRA:
        wanted.add(EXTRA[repo])
    for name in sorted(wanted):
        left, right = source.get(name), fork.get(name)
        if left is None or left != right:
            yield name, left or "-", right or "-"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="compare every branch in every pair")
    parser.add_argument("--repo", choices=sorted(n for group in PROJECTS.values() for n in group))
    args = parser.parse_args()
    status = 0
    for org, names in PROJECTS.items():
        for name in names:
            if args.repo and name != args.repo:
                continue
            try:
                source, fork = heads("ThomasValbret", name), heads(org, name)
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                print(f"{org}/{name}  ERROR  {type(error).__name__}", file=sys.stderr)
                status = 2
                continue
            rows = list(compare(name, source, fork, args.all))
            print(f"{org}/{name}  {'DIFF' if rows else 'OK'}")
            for branch, left, right in rows:
                print(f"  {branch!a}  source={left}  fork={right}")
                status = max(status, 1)
    return status


if __name__ == "__main__":
    sys.exit(main())
