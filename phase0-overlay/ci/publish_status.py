#!/usr/bin/env python3
"""Publishes Phase 0 CI outputs to a private prerelease and writes machine-readable status to branch ci-status."""
import datetime
import glob
import json
import os
import pathlib
import shutil
import subprocess
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path.cwd()
REPO = os.environ["GITHUB_REPOSITORY"]
GH_TOKEN = os.environ["GH_TOKEN"]
RUN_NUMBER = os.environ["GITHUB_RUN_NUMBER"]
RUN_ID = os.environ["GITHUB_RUN_ID"]
SHA = os.environ["GITHUB_SHA"]
BUILD_OUTCOME = os.environ.get("BUILD_OUTCOME", "unknown")
EMULATOR_OUTCOME = os.environ.get("EMULATOR_OUTCOME", "not-run")


def run(cmd, check=True, cwd=None):
    return subprocess.run(cmd, check=check, cwd=cwd, capture_output=True, text=True)


def clean(text):
    for secret in (os.environ.get("DEVTAB_KEYSTORE_PASSWORD"), os.environ.get("DEVTAB_KEY_PASSWORD"), GH_TOKEN):
        if secret:
            text = text.replace(secret, "***")
    return text


def test_summary():
    cases = []
    totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    files = sorted(glob.glob("app/build/test-results/**/*.xml", recursive=True))
    for f in files:
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        for s in suites:
            for k in totals:
                totals[k] += int(s.attrib.get(k, 0))
            for tc in s.findall("testcase"):
                bad = [ch.tag for ch in tc if ch.tag in ("failure", "error")]
                skip = len(tc.findall("skipped")) > 0
                cases.append({
                    "name": f"{tc.attrib.get('classname', '')}.{tc.attrib.get('name', '')}",
                    "result": "FAIL" if bad else ("SKIPPED" if skip else "PASS"),
                })
    totals["passed"] = totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"]
    totals["cases"] = cases
    totals["xml_files"] = len(files)
    totals["pass_gate"] = totals["tests"] > 0 and totals["failures"] == 0 and totals["errors"] == 0 and BUILD_OUTCOME == "success"
    return totals


def build_tail():
    p = pathlib.Path("/tmp/devtab-build.log")
    if not p.is_file():
        return "build log missing"
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    return clean("\n".join(lines[-120:]))


def signed_asset_url(asset_id):
    url = f"https://api.github.com/repos/{REPO}/releases/assets/{asset_id}"

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/octet-stream",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        resp = opener.open(req, timeout=30)
        loc = resp.geturl()
        resp.close()
        return loc if loc != url else None
    except urllib.error.HTTPError as e:
        loc = e.headers.get("Location") if e.headers else None
        e.close()
        return loc


def main():
    env = dict(os.environ, GH_TOKEN=GH_TOKEN)
    stage = pathlib.Path("/tmp/devtab-stage")
    stage.mkdir(parents=True, exist_ok=True)
    tests = test_summary()

    log_tail = build_tail()
    (stage / "build-log-tail.txt").write_text(log_tail, encoding="utf-8")

    apk_src = ROOT / "app/build/outputs/apk/debug/app-debug.apk"
    release_url = None
    apk_info = {"available": False}
    screenshots = {}
    signed_urls = {}

    if apk_src.is_file():
        apk_dst = stage / "devtab-phase0-debug.apk"
        shutil.copy2(apk_src, apk_dst)
        import hashlib
        digest = hashlib.sha256(apk_dst.read_bytes()).hexdigest()
        (stage / "SHA256SUMS.txt").write_text(f"{digest}  devtab-phase0-debug.apk\n", encoding="utf-8")

        cert_sha = None
        sdk = os.environ.get("ANDROID_HOME", "")
        signers = sorted(glob.glob(f"{sdk}/build-tools/*/apksigner")) if sdk else []
        signer_txt = ""
        if signers:
            r = run([signers[-1], "verify", "--verbose", "--print-certs", str(apk_dst)], check=False)
            signer_txt = r.stdout + r.stderr
            for line in r.stdout.splitlines():
                if "SHA-256 digest" in line:
                    cert_sha = line.split(":")[-1].strip()
                    break
        (stage / "apksigner-verify.txt").write_text(signer_txt, encoding="utf-8")
        apk_info = {
            "available": True,
            "file_name": "devtab-phase0-debug.apk",
            "size_bytes": apk_dst.stat().st_size,
            "sha256": digest,
            "signer_cert_sha256": cert_sha,
            "kind": "debug APK signed with CI test-only key (not production)",
        }

        tag = f"phase-0-build-{RUN_NUMBER}"
        view = run(["gh", "release", "view", tag], check=False)
        if view.returncode != 0:
            notes = (
                f"Phase 0 build (debug, test-only CI signature).\n\n"
                f"Commit: `{SHA}`\nUnit tests: {tests['passed']}/{tests['tests']} passed "
                f"(failures {tests['failures']}, errors {tests['errors']}).\n"
                f"APK SHA-256: `{digest}`\n"
            )
            r = run(["gh", "release", "create", tag, "--prerelease", "--target", SHA,
                     "--title", f"DevTab Phase 0 build {RUN_NUMBER}", "--notes", notes], check=False)
            if r.returncode != 0:
                log_tail += "\nRelease create error:\n" + clean(r.stderr[-2000:])
        upload_files = [str(stage / "devtab-phase0-debug.apk"), str(stage / "SHA256SUMS.txt"), str(stage / "apksigner-verify.txt"), str(stage / "build-log-tail.txt")]
        up = run(["gh", "release", "upload", tag] + upload_files + ["--clobber"], check=False)
        if up.returncode != 0:
            log_tail += "\nRelease upload error:\n" + clean(up.stderr[-2000:])
        release_url = f"https://github.com/{REPO}/releases/tag/{tag}"
        apk_info["release_url"] = release_url
        apk_info["direct_apk_url"] = f"https://github.com/{REPO}/releases/download/{tag}/devtab-phase0-debug.apk"

        meta = run(["gh", "api", f"repos/{REPO}/releases/tags/{tag}"], check=False)
        if meta.returncode == 0:
            assets = json.loads(meta.stdout).get("assets", [])
            for a in assets:
                if a.get("name") == "devtab-phase0-debug.apk":
                    signed_urls["apk"] = signed_asset_url(a["id"])

    for png in sorted(glob.glob("artifacts/screenshots/*.png")):
        p = pathlib.Path(png)
        screenshots[p.stem] = str(p)
        if release_url:
            shutil.copy2(p, stage / p.name)
            run(["gh", "release", "upload", tag, str(stage / p.name), "--clobber"], check=False)
            meta = run(["gh", "api", f"repos/{REPO}/releases/tags/{tag}"], check=False)
            if meta.returncode == 0:
                for a in json.loads(meta.stdout).get("assets", []):
                    if a.get("name") == p.name:
                        loc = signed_asset_url(a["id"])
                        if loc:
                            signed_urls[p.stem] = loc
    status = {
        "phase": 0,
        "run_number": int(RUN_NUMBER),
        "run_id": RUN_ID,
        "commit_sha": SHA,
        "source_commit_sha": os.environ.get("SOURCE_COMMIT_SHA", SHA),
        "workflow_url": f"https://github.com/{REPO}/actions/runs/{RUN_ID}",
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "build_outcome": BUILD_OUTCOME,
        "emulator_outcome": EMULATOR_OUTCOME,
        "unit_tests": tests,
        "apk": apk_info,
        "screenshots": sorted(screenshots.keys()),
        "build_log_tail": log_tail[-12000:],
        "_signed_urls": signed_urls,
        "_screenshot_paths": screenshots,
    }

    run(["git", "config", "user.name", "devtab-ci"], check=False)
    run(["git", "config", "user.email", "devtab-ci@users.noreply.github.com"], check=False)
    run(["git", "fetch", "origin", "ci-status"], check=False)
    has_remote = run(["git", "rev-parse", "--verify", "refs/remotes/origin/ci-status"], check=False).returncode == 0
    if has_remote:
        run(["git", "checkout", "-B", "ci-status", "origin/ci-status"], check=False)
    else:
        run(["git", "checkout", "--orphan", "ci-status"], check=False)
        run(["git", "rm", "-rf", "."], check=False)

    out_dir = ROOT / "runs" / RUN_NUMBER
    (out_dir / "tests").mkdir(parents=True, exist_ok=True)
    for xml in glob.glob("app/build/test-results/**/*.xml", recursive=True):
        shutil.copy2(xml, out_dir / "tests" / pathlib.Path(xml).name)

    durable = {k: v for k, v in status.items() if not k.startswith("_")}
    (out_dir / "status.json").write_text(json.dumps(durable, indent=2), encoding="utf-8")
    (ROOT / "latest.json").write_text(json.dumps(status, indent=2), encoding="utf-8")

    paths = ["latest.json", f"runs/{RUN_NUMBER}"]
    run(["git", "add", "--"] + paths, check=True)
    run(["git", "commit", "-m", f"ci: phase 0 run {RUN_NUMBER} status [skip ci]"], check=False)
    pushed = run(["git", "push", "origin", "HEAD:ci-status"], check=False)
    if pushed.returncode != 0:
        run(["git", "pull", "--rebase", "origin", "ci-status"], check=False)
        run(["git", "push", "origin", "HEAD:ci-status"], check=False)
    print(f"Published status for run {RUN_NUMBER}: build={BUILD_OUTCOME}, emulator={EMULATOR_OUTCOME}, tests={tests['passed']}/{tests['tests']}")


if __name__ == "__main__":
    main()
