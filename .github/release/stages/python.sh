#!/bin/sh
# Python (PyPI) stages, in python:<recommended>-slim. Env: VERSION.
. /tools/stages/lib.sh
CYCLONEDX_PY=${CYCLONEDX_PY:-cyclonedx-bom==9.0.2}
PIP_AUDIT=${PIP_AUDIT:-pip-audit==2.10.1}
BUILD_TOOLS=${BUILD_TOOLS:-build==1.6.1 twine==7.0.0}
export PYTHONDONTWRITEBYTECODE=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_INPUT=1
echo "RUNTIME $(python --version)"
prepare_workdir
python -m venv /tmp/test && /tmp/test/bin/pip install -q -e ".[test]" >/tmp/pip.log 2>&1 \
  || { tail -30 /tmp/pip.log; echo "pip install failed"; exit 1; }
python -m venv /tmp/tool && /tmp/tool/bin/pip install -q $BUILD_TOOLS "$CYCLONEDX_PY" "$PIP_AUDIT" >/tmp/tool.log 2>&1 \
  || { tail -30 /tmp/tool.log; echo "tool install failed"; exit 1; }

selftest() { /tmp/test/bin/python -m pytest -q -p no:cacheprovider; }

build() {
  /tmp/tool/bin/python -m build --outdir /out/dist . && /tmp/tool/bin/twine check --strict /out/dist/*
}

# What an integrator installs: the wheel WITH its optional `jwt` extra (private_key_jwt), into an environment that holds
# nothing else (no pip, no setuptools) — that environment is both the SBOM's and the runtime audit's subject.
runtime_env() {
  [ -x /tmp/rt/bin/python ] && return 0
  wheel=$(ls /out/dist/*.whl 2>/dev/null | head -1)
  [ -n "$wheel" ] || { echo "no wheel in /out/dist (build failed?)"; return 1; }
  python -m venv --without-pip /tmp/rt && /tmp/tool/bin/pip --python /tmp/rt/bin/python install -q "$wheel[jwt]"
}

sbom() {
  runtime_env && /tmp/tool/bin/cyclonedx-py environment --spec-version 1.6 --output-reproducible --output-format JSON \
    --output-file "/out/sbom/evva_partner-$VERSION.cdx.json" /tmp/rt/bin/python
}

# pip-audit reports no severity, so ANY known vulnerability fails — stricter than "high/critical".
audit() {
  runtime_env || return 1
  /tmp/tool/bin/pip --python /tmp/rt/bin/python freeze --exclude evva-partner > /tmp/runtime.txt
  /tmp/test/bin/pip freeze --exclude evva-partner > /tmp/all.txt
  /tmp/tool/bin/pip-audit -r /tmp/runtime.txt --no-deps --disable-pip --format json -o /out/reports/audit-runtime.json; r1=$?
  /tmp/tool/bin/pip-audit -r /tmp/all.txt --no-deps --disable-pip --format json -o /out/reports/audit-all.json; r2=$?
  /tmp/tool/bin/python - "$r1" "$r2" <<'PY'
import json, sys
def read(f):
    try:
        j = json.load(open(f))
    except Exception as e:
        return {"error": str(e), "findings": ["report unreadable"]}
    deps = j.get("dependencies", [])
    findings = [f"{d['name']} {d['version']} {v['id']} fix={','.join(v.get('fix_versions', []))}" for d in deps for v in d.get("vulns", [])]
    return {"packages": len(deps), "vulnerabilities": len(findings), "findings": findings}
runtime, everything = read("/out/reports/audit-runtime.json"), read("/out/reports/audit-all.json")
ok = sys.argv[1] == "0" and sys.argv[2] == "0" and not runtime["findings"] and not everything["findings"]
summary = {"tool": "pip-audit (PyPI advisory database / OSV)", "gate": "any known vulnerability in the runtime or the test environment fails (pip-audit reports no severity)",
           "runtime": runtime, "all": everything, "verdict": "PASS" if ok else "FAIL"}
json.dump(summary, open("/out/reports/audit-summary.json", "w"), indent=2)
print(f"audit runtime {runtime.get('packages')} packages / {runtime.get('vulnerabilities')} vulns; test env {everything.get('packages')} / {everything.get('vulnerabilities')} -> {summary['verdict']}")
sys.exit(0 if ok else 1)
PY
}

stage selftest selftest
stage build build
stage sbom sbom
stage audit audit
