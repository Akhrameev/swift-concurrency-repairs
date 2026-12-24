#!/usr/bin/env python3
"""Paired replay runner for swift-concurrency-repairs v1.2, scouting batch 1.

Python 3 standard library only. Needs git, tar, patch and a Swift toolchain
that can build each package (Xcode 27.x / Swift 6.4 for the supabase cases).

    python3 replay.py --root ~/replay-batch1-run

--root must be a new or empty scratch folder outside any project. Upstream
clones, exported trees and raw logs go there; nothing else is touched. Each
revision is exported with `git archive`, so no checkout is modified.

Outcomes are recorded as found. Nothing is retried until green. A timeout, a
crash or a run in which no test executed is its own outcome, never a pass.
"""
import argparse, datetime, hashlib, json, os, re, shutil, signal, subprocess, sys, time, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD_TIMEOUT_S = 3600


def sh(cmd, cwd=None, log=None, timeout=None, stdin=None):
    """Run cmd; return (exit_code, timed_out, seconds, output). Kills the whole process group on timeout."""
    start = time.monotonic()
    proc = subprocess.Popen(cmd, cwd=cwd, stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            start_new_session=True)
    timed_out = False
    try:
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, _ = proc.communicate()
    secs = round(time.monotonic() - start, 2)
    text = out.decode("utf-8", "replace")
    if log:
        with open(log, "a") as f:
            f.write("$ " + " ".join(cmd) + "\n" + text)
            f.write("\n[exit=%s timed_out=%s seconds=%s]\n\n" % (proc.returncode, timed_out, secs))
    return proc.returncode, timed_out, secs, text


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def environment():
    lines = ["date_utc: " + datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")]
    for label, cmd in [("sw_vers", ["sw_vers"]), ("xcodebuild", ["xcodebuild", "-version"]),
                       ("swift", ["swift", "--version"]), ("uname", ["uname", "-mrs"]),
                       ("hw.model", ["sysctl", "-n", "hw.model"]), ("cpu", ["sysctl", "-n", "machdep.cpu.brand_string"]),
                       ("hw.memsize", ["sysctl", "-n", "hw.memsize"]), ("git", ["git", "--version"])]:
        try:
            code, _, _, out = sh(cmd, timeout=60)
            lines.append("%s: %s" % (label, " | ".join(l.strip() for l in out.strip().splitlines())))
        except FileNotFoundError:
            lines.append("%s: not available" % label)
    return "\n".join(lines) + "\n"


def ensure_clone(root, url, shas):
    name = url.rstrip("/").split("/")[-1].replace(".git", "")
    path = os.path.join(root, "src", name)
    if not os.path.isdir(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        code, _, _, out = sh(["git", "clone", "--filter=blob:none", "--no-checkout", url, path], timeout=1800)
        if code != 0:
            sys.exit("clone failed for %s:\n%s" % (url, out))
    for s in shas:
        if sh(["git", "cat-file", "-e", s + "^{commit}"], cwd=path)[0] != 0:
            sh(["git", "fetch", "origin", s], cwd=path, timeout=1800)
        if sh(["git", "cat-file", "-e", s + "^{commit}"], cwd=path)[0] != 0:
            sys.exit("commit %s not available in %s" % (s, url))
    return path


def export_tree(clone, sha, dest):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    git = subprocess.Popen(["git", "archive", sha], cwd=clone, stdout=subprocess.PIPE)
    tar = subprocess.run(["tar", "-x", "-C", dest], stdin=git.stdout)
    git.stdout.close()
    if git.wait() != 0 or tar.returncode != 0:
        sys.exit("export of %s failed" % sha)


def prepare(case, rev, clone, tree, logdir):
    """Export the revision, then apply the overlays and observational patches the case lists."""
    export_tree(clone, rev["sha"], tree)
    record = {"overlays": [], "patches": []}
    for p in rev.get("overlay_paths", []):
        code, _, _, content = sh(["git", "show", "%s:%s" % (rev["overlay_from_sha"], p)], cwd=clone)
        if code != 0:
            sys.exit("overlay %s missing at %s" % (p, rev["overlay_from_sha"]))
        dest = os.path.join(tree, p)
        with open(dest, "w") as f:
            f.write(content)
        record["overlays"].append({"path": p, "from_sha": rev["overlay_from_sha"], "sha256": sha256(dest)})
    for patch in rev.get("patches", []):
        ppath = os.path.join(HERE, patch)
        code, _, _, out = sh(["patch", "-p1", "--forward", "--batch", "-i", ppath], cwd=tree,
                             log=os.path.join(logdir, "%s-setup.log" % rev["name"]))
        if code != 0:
            sys.exit("patch %s did not apply cleanly:\n%s" % (patch, out))
        record["patches"].append({"patch": patch, "sha256": sha256(ppath)})
    return record


def build(tree, log):
    flags = ["--build-tests"]
    if os.path.exists(os.path.join(tree, "Package.resolved")):
        code, to, secs, out = sh(["swift", "build", "--force-resolved-versions"] + flags, cwd=tree, log=log,
                                 timeout=BUILD_TIMEOUT_S)
        if code == 0:
            return {"ok": True, "seconds": secs, "resolved": "forced from Package.resolved"}
        if "out-of-date resolved file" not in out:
            return {"ok": False, "seconds": secs, "timed_out": to, "resolved": "forced"}
        why = "automatic (upstream Package.resolved out of date at this revision; pinned build refused)"
    else:
        why = "automatic (no Package.resolved)"
    code, to, secs, out = sh(["swift", "build"] + flags, cwd=tree, log=log, timeout=BUILD_TIMEOUT_S)
    return {"ok": code == 0, "seconds": secs, "timed_out": to, "resolved": why}


SWIFT_TESTING_COUNT = re.compile(r"Test run with (\d+) tests?")
XCTEST_COUNT = re.compile(r"Executed (\d+) tests?")
ISSUE = re.compile(r"(Expectation failed|error: .*XCT|XCTAssert\w* failed|failed after .* with \d+ issue|"
                   r"Fatal error|fatal error|Test Case .* failed|issue recorded|Time limit was exceeded|"
                   r"signal code|Exited with unexpected signal|crashed)", re.I)


def classify(code, timed_out, out):
    counts = [int(n) for n in SWIFT_TESTING_COUNT.findall(out) + XCTEST_COUNT.findall(out)]
    ran = max(counts) if counts else 0
    issues = [l.strip() for l in out.splitlines() if ISSUE.search(l)][:25]
    if timed_out:
        status = "timeout"
    elif code is not None and code < 0:
        status = "crashed (signal %d)" % -code
    elif re.search(r"Fatal error|fatal error:|Exited with unexpected signal|signal code", out):
        status = "crashed"
    elif ran == 0:
        status = "no test ran"
    elif code == 0:
        status = "passed"
    else:
        status = "failed"
    return status, ran, issues


def sanitize(text, root):
    home = os.path.expanduser("~")
    text = text.replace(os.path.realpath(root), "/RESEARCH_ROOT").replace(root, "/RESEARCH_ROOT")
    text = text.replace(home, "/HOME")
    text = re.sub(r"/(private/)?var/folders/[^/\s]+/[^/\s]+", "/VAR_FOLDERS", text)
    return text


def run_case(case, root, runs, force):
    out_dir = os.path.join(root, "out", case["id"])
    if os.path.exists(os.path.join(out_dir, "results.json")) and not force:
        print("[%s] results exist, skipping (use --force to redo)" % case["id"])
        return json.load(open(os.path.join(out_dir, "results.json")))
    raw_dir = os.path.join(root, "raw", case["id"])
    for d in (out_dir, raw_dir):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d)
    shas = [r["sha"] for r in case["revisions"]] + [r["overlay_from_sha"] for r in case["revisions"] if r.get("overlay_from_sha")]
    clone = ensure_clone(root, case["repo_url"], shas)
    env_text = environment()
    with open(os.path.join(raw_dir, "environment.txt"), "w") as f:
        f.write(env_text)
    result = {"case": case["id"], "pr_url": case["pr_url"], "executor": "PENDING_EXECUTOR",
              "runs_per_revision": runs, "test_timeout_s": case["test_timeout_s"], "revisions": []}
    for rev in case["revisions"]:
        print("[%s] %s %s: preparing" % (case["id"], rev["name"], rev["sha"][:8]), flush=True)
        tree = os.path.join(root, "trees", case["id"], rev["name"])
        prep = prepare(case, rev, clone, tree, raw_dir)
        print("[%s] %s: building (can take several minutes)" % (case["id"], rev["name"]), flush=True)
        b = build(tree, os.path.join(raw_dir, "%s-build.log" % rev["name"]))
        rrec = {"name": rev["name"], "sha": rev["sha"], "note": rev.get("note", ""), "setup": prep,
                "build": b, "runs": []}
        if b["ok"]:
            for i in range(1, runs + 1):
                for t in case["tests"]:
                    log = os.path.join(raw_dir, "%s-%s-run%d.log" % (rev["name"], t["label"], i))
                    code, to, secs, out = sh(["swift", "test", "--skip-build", "--filter", t["filter"]],
                                             cwd=tree, log=log, timeout=case["test_timeout_s"])
                    status, ran, issues = classify(code, to, out)
                    issues = [sanitize(l, root) for l in issues]
                    rrec["runs"].append({"run": i, "test": t["label"], "filter": t["filter"], "status": status,
                                         "exit_code": code, "timed_out": to, "wall_seconds": secs,
                                         "tests_executed": ran, "issue_lines": issues})
                    print("[%s] %s run %d %s: %s (%.1fs)" % (case["id"], rev["name"], i, t["label"], status, secs),
                          flush=True)
        else:
            print("[%s] %s: BUILD FAILED, see raw/%s/%s-build.log" % (case["id"], rev["name"], case["id"], rev["name"]),
                  flush=True)
        result["revisions"].append(rrec)
    if case.get("main_note"):
        result["main_note"] = case["main_note"]
    # Sanitized copies of every log, with raw and sanitized hashes.
    logs_out = os.path.join(out_dir, "logs")
    os.makedirs(logs_out)
    hashes = {}
    for name in sorted(os.listdir(raw_dir)):
        raw = os.path.join(raw_dir, name)
        clean = sanitize(open(raw, encoding="utf-8", errors="replace").read(), root)
        dst = os.path.join(logs_out, name)
        with open(dst, "w") as f:
            f.write(clean)
        hashes[name] = {"raw_sha256": sha256(raw), "sanitized_sha256": sha256(dst)}
    json.dump(hashes, open(os.path.join(logs_out, "hashes.json"), "w"), indent=2)
    json.dump(result, open(os.path.join(out_dir, "results.json"), "w"), indent=2)
    lines = []
    for r in result["revisions"]:
        if not r["build"]["ok"]:
            lines.append("%s %s: build failed" % (r["name"], r["sha"][:8]))
        for x in r["runs"]:
            lines.append("%s %s run %d: %s exit=%s %.1fs tests=%d" % (r["name"], x["test"], x["run"], x["status"],
                                                                        x["exit_code"], x["wall_seconds"], x["tests_executed"]))
    open(os.path.join(out_dir, "summary.txt"), "w").write("\n".join(lines) + "\n")
    return result


def tally(result):
    rows = []
    for r in result["revisions"]:
        by_test = {}
        for x in r["runs"]:
            by_test.setdefault(x["test"], []).append(x["status"])
        if not r["build"]["ok"]:
            rows.append((result["case"], r["name"], "-", "build failed"))
        for t, st in by_test.items():
            counts = {}
            for s in st:
                counts[s] = counts.get(s, 0) + 1
            rows.append((result["case"], r["name"], t, ", ".join("%s %d/%d" % (k, v, len(st)) for k, v in counts.items())))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="new or empty scratch folder outside any project")
    ap.add_argument("--cases", default="all", help="comma-separated case ids, default all")
    ap.add_argument("--runs", type=int, default=None)
    ap.add_argument("--force", action="store_true", help="redo cases that already have results")
    ap.add_argument("--executor", default=None, help='who ran it, e.g. "Ehsan Azish, by hand"')
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    if os.path.commonpath([root, HERE]) == HERE:
        sys.exit("--root must be outside this bundle folder")
    os.makedirs(root, exist_ok=True)
    for tool in ("git", "tar", "patch", "swift"):
        if shutil.which(tool) is None:
            sys.exit("missing tool: %s" % tool)
    cfg = json.load(open(os.path.join(HERE, "cases.json")))
    runs = a.runs or cfg["runs_per_revision"]
    wanted = None if a.cases == "all" else set(a.cases.split(","))
    results = []
    for case in cfg["cases"]:
        if wanted and case["id"] not in wanted:
            continue
        res = run_case(case, root, runs, a.force)
        if a.executor:
            res["executor"] = a.executor
            json.dump(res, open(os.path.join(root, "out", case["id"], "results.json"), "w"), indent=2)
        results.append(res)
    rows = [r for res in results for r in tally(res)]
    md = ["| Case | Revision | Test | Outcome |", "| --- | --- | --- | --- |"] + ["| %s | %s | %s | %s |" % r for r in rows]
    open(os.path.join(root, "out", "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    shutil.copy(os.path.join(HERE, "cases.json"), os.path.join(root, "out", "cases.json"))
    shutil.copytree(os.path.join(HERE, "patches"), os.path.join(root, "out", "patches"), dirs_exist_ok=True)
    zpath = os.path.join(root, "replay-batch1-results.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, _, fs in os.walk(os.path.join(root, "out")):
            for f in fs:
                full = os.path.join(dp, f)
                z.write(full, os.path.relpath(full, root))
    print("\n" + "\n".join(md))
    print("\nDone. Send this file back: %s" % zpath)


if __name__ == "__main__":
    main()
