"""``contract-manifest.json`` is the contract module, never a hand-kept copy.

The manifest states which API operations and events this SDK covers; it is compared with the API
description and with the other official SDKs' manifests. These tests make sure the file says exactly what this
SDK does: it equals :func:`evva_partner.contract.manifest`, and every operation of ``contract.OPERATIONS`` is
actually sent by the SDK.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from evva_partner import __version__, contract

SDK_ROOT = Path(__file__).resolve().parents[1]
PACKAGE = SDK_ROOT / "src" / "evva_partner"


def test_the_file_equals_the_manifest_computed_from_the_contract_module() -> None:
    on_disk = json.loads((SDK_ROOT / "contract-manifest.json").read_text(encoding="utf-8"))
    assert on_disk == contract.manifest()


def test_it_names_this_sdk_and_the_package_version() -> None:
    pyproject = (SDK_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version = "([^"]+)"', pyproject, flags=re.MULTILINE)
    assert match is not None
    manifest = contract.manifest()
    assert manifest["sdk"] == "python"
    assert manifest["version"] == __version__ == match.group(1)


def test_lists_are_in_canonical_order() -> None:
    manifest = contract.manifest()
    ids = [op["operationId"] for op in manifest["operations"]]
    assert ids == sorted(ids)
    assert len(set(ids)) == len(ids)
    names = [event["name"] for event in manifest["events"]]
    assert names == sorted(names)
    assert manifest["realtime"]["frameTypes"] == sorted(manifest["realtime"]["frameTypes"])


def test_every_table_entry_is_keyed_by_its_operation_id_and_has_a_known_status() -> None:
    for key, operation in contract.OPERATIONS.items():
        assert key == operation.operation_id
        assert operation.status in (contract.STATUS_SERVED, contract.STATUS_PROPOSED)
        assert operation.method in ("GET", "POST", "PUT", "PATCH", "DELETE")
        assert operation.path.startswith(contract.API_PREFIX + "/")


def test_paths_are_published_with_the_openapi_parameter_names() -> None:
    assert contract.openapi_path(contract.MESSAGE_STATUS_PATH) == (
        "/partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}/status"
    )
    assert contract.openapi_path(contract.MASS_MESSAGE_QUEUE_PATH).endswith("/mass-messages/{mid}/queue")
    assert contract.manifest()["realtime"]["channels"] == ["partner:application:{applicationId}"]


def test_every_operation_in_the_table_is_sent_by_the_sdk() -> None:
    """``_ops`` builds the helpers' requests through ``_op("<operationId>")``, the generated
    ``client.operations`` methods name every operation, ``auth`` reads the two OAuth entries."""
    code = "".join(
        (PACKAGE / name).read_text(encoding="utf-8")
        for name in ("_ops.py", "auth.py", "_generated/operations.py")
    )
    unused = [operation_id for operation_id in contract.OPERATIONS if f'"{operation_id}"' not in code]
    assert unused == []
