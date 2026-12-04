from __future__ import annotations

from evva_partner import Secret, redact_headers, redact_text
from evva_partner.redaction import REDACTED, redact_url


def test_redact_text_covers_every_credential_shape() -> None:
    text = (
        "token evpa_live_AbC123._-xyz and evpa_test_q9 / whsec_c2VjcmV0 / Authorization: Bearer abc.def "
        "basic dXNlcjpwdw== client_secret=s3cr3t&client_assertion=eyJhbGciOi.eyJpc3Mi.c2ln&access_token=zz "
        "-----BEGIN PRIVATE KEY-----\nMIIE\n-----END PRIVATE KEY-----"
    )
    out = redact_text(text)
    for leaked in (
        "AbC123",
        "evpa_test_q9",
        "c2VjcmV0",
        "abc.def",
        "dXNlcjpwdw==",
        "s3cr3t",
        "eyJhbGciOi",
        "zz ",
        "MIIE",
    ):
        assert leaked not in out, leaked
    assert "client_secret=[REDACTED]" in out
    assert "Bearer [REDACTED]" in out


def test_redact_text_extra_secrets() -> None:
    assert redact_text("pw is hunter2!", extra_secrets=["hunter2"]) == f"pw is {REDACTED}!"


def test_redact_headers() -> None:
    out = redact_headers(
        {
            "Authorization": "Bearer x",
            "Cookie": "a=b",
            "webhook-signature": "v1,abc",
            "X-Request-Id": "r1",
            "X-Note": "evpa_live_zzz",
        }
    )
    assert out == {
        "Authorization": REDACTED,
        "Cookie": REDACTED,
        "webhook-signature": REDACTED,
        "X-Request-Id": "r1",
        "X-Note": REDACTED,
    }


def test_redact_url_drops_presigned_query() -> None:
    assert (
        redact_url("https://bucket.example/obj?X-Amz-Signature=abc&x=1")
        == f"https://bucket.example/obj?{REDACTED}"
    )
    assert redact_url("https://api.example/partner/v1/app/me") == "https://api.example/partner/v1/app/me"


def test_secret_wrapper_hides_its_value() -> None:
    secret = Secret("super-secret-value")
    assert "super-secret-value" not in repr(secret)
    assert "super-secret-value" not in str(secret)
    assert "super-secret-value" not in f"{secret}"
    assert secret.reveal() == "super-secret-value"
    assert secret == Secret("super-secret-value")
    assert secret != Secret("other")
