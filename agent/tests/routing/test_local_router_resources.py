import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

import graph.router
from routing import RouteLabel, load_route_descriptions, load_route_examples
from routing.hybrid import ROUTE_ORDER

RESOURCE_ROOT = Path(__file__).resolve().parents[2] / "resources" / "routing"

# routing head는 아래 설명 문구로 학습했다. 둘 중 하나를 바꾸면 재학습 또는 재평가한 뒤 함께 갱신한다.
TRAINED_HEAD_SHA256 = "fc1240c7e5472a80a2adedc4644b96cf439955dc2b2f9024ceb89d4923feefe9"
TRAINED_ROUTE_LANES_SHA256 = "5d4cbcf95b416cf319cbb62ad321185b8fd810d1f7a6c9e5d3586865eab541a8"


def _lanes_sha256(descriptions: Mapping[RouteLabel, str]) -> str:
    lanes = "\n".join(f"{route.value}: {descriptions[route]}" for route in ROUTE_ORDER)
    return hashlib.sha256(lanes.encode()).hexdigest()


def test_local_router_snapshot_is_self_contained() -> None:
    examples = load_route_examples(RESOURCE_ROOT / "examples.jsonl")

    assert len(examples) == 2500
    assert {example.route for example in examples} == set(RouteLabel)
    assert (RESOURCE_ROOT / "head.safetensors").stat().st_size > 0


def test_route_descriptions_stay_paired_with_the_trained_head() -> None:
    descriptions = load_route_descriptions(RESOURCE_ROOT / "route_descriptions.json")

    assert hashlib.sha256((RESOURCE_ROOT / "head.safetensors").read_bytes()).hexdigest() == TRAINED_HEAD_SHA256
    assert _lanes_sha256(descriptions) == TRAINED_ROUTE_LANES_SHA256


def test_local_router_feeds_the_trained_descriptions_to_the_encoder(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, Any] = {}

    class CapturingEncoder:
        def __init__(self, **kwargs: Any) -> None:
            captured.update(kwargs)

    monkeypatch.setattr(graph.router, "LiquidEncoderRouteScorer", CapturingEncoder)

    graph.router.build_local_route_model.__wrapped__()

    assert captured["head_path"] == RESOURCE_ROOT / "head.safetensors"
    assert _lanes_sha256(captured["route_descriptions"]) == TRAINED_ROUTE_LANES_SHA256


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"DIRECT_TOOL": "only one route"},
        {**{route.value: "text" for route in RouteLabel}, "UNKNOWN": "text"},
        {**{route.value: "text" for route in RouteLabel}, "SUPERVISOR": " "},
    ],
)
def test_invalid_route_descriptions_are_rejected(tmp_path: Path, payload: object) -> None:
    path = tmp_path / "route_descriptions.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ValueError):
        load_route_descriptions(path)
