# Security policy

This policy covers the EVVA Partner SDK for Python (`evva-partner`), published from
https://github.com/evvahub/partner-sdk-python. Documentation: https://developers.evvahub.com/sdks/python.

## Reporting a vulnerability

Report suspected vulnerabilities privately. Do not open a public issue, pull request or discussion for them.

- **GitHub:** use "Report a vulnerability" on the
  [Security tab](https://github.com/evvahub/partner-sdk-python/security/advisories/new) of this repository
  (GitHub private vulnerability reporting).
- **E-mail:** [security@evvahub.com](mailto:security@evvahub.com).

Please include the affected version(s), what an attacker could achieve, the steps or a minimal proof of concept to
reproduce it, and a suggested fix if you have one. Use test values only: never send real credentials, access tokens,
webhook secrets or personal data.

The same address takes reports about the EVVA Partner API itself.

## What happens next

1. We confirm that we received the report and start an assessment.
2. We agree the details and a disclosure date with you, and keep you informed until a fix is released.
3. The fix ships as a new release. A GitHub Security Advisory describes the issue, the affected and the fixed
   versions, and credits you unless you prefer otherwise. A CVE identifier is requested where one applies.

Please give us a reasonable time to release a fix before you disclose the issue publicly.

## Supported versions

The SDK follows [Semantic Versioning](https://semver.org/). Security fixes are released for the latest minor version
of the current major version. During initial development (`0.y.z`) only the latest `0.y` release line receives
fixes: upgrade to it to get them.

The runtime versions each release supports are listed in its README; a runtime that is out of support upstream is not
supported by the SDK.

## Verifying a release

From 0.1.1 on, every release is built, tested and published by the release workflow of this repository
([`.github/workflows/release.yml`](.github/workflows/release.yml)) on GitHub-hosted runners, from the version tag
`vX.Y.Z`, without a long-lived registry token. Each
[GitHub release](https://github.com/evvahub/partner-sdk-python/releases) holds the release files and
their CycloneDX SBOM, each with a build-provenance attestation signed through Sigstore.

**PyPI attestations.** `evva-partner` is uploaded through PyPI Trusted Publishing with PEP 740 attestations: each file
on PyPI carries a Sigstore-signed attestation that names this repository and the workflow that published it. PyPI shows
it on the project's page and serves it at `https://pypi.org/integrity/evva-partner/X.Y.Z/<file name>/provenance`.

**Build attestations.** With the [GitHub CLI](https://cli.github.com), check that a file PyPI serves was built by this
workflow from a tag of this repository:

```sh
pip download evva-partner==X.Y.Z --no-deps -d evva-dist
gh attestation verify evva-dist/evva_partner-X.Y.Z-py3-none-any.whl --repo evvahub/partner-sdk-python \
  --signer-workflow evvahub/partner-sdk-python/.github/workflows/release.yml
```

Install with hashes (`pip install --require-hashes`, or a lock file) to get exactly the files you verified. The SBOM on
the release (`evva_partner-X.Y.Z.cdx.json`, CycloneDX 1.6) lists the runtime dependencies, `jwt` extra included.

0.1.0 was published before this workflow existed: it has no attestation or SBOM; its tag `v0.1.0` and the SHA-256
digests PyPI shows identify it.
