"""로고 탐지 통합 모듈 (OpenCV 템플릿 매칭)."""

from pathlib import Path

from models import DetectionError, DetectionResult
from opencv_detector import OpenCVDetectionError, detect_logos_from_refs

REFS_DIR = Path(__file__).resolve().parent / "refs"


def resolve_ref_paths(company_hint: str, ref_path: str | None) -> list[tuple[str, str]]:
    """참조 로고 경로 목록을 결정한다."""
    if ref_path:
        return [("참조 로고", ref_path)]

    slug = _hint_to_slug(company_hint)
    top_ref = REFS_DIR / f"{slug}_top.png"
    pedestal_ref = REFS_DIR / f"{slug}_pedestal.png"

    if top_ref.is_file() and pedestal_ref.is_file():
        return [
            ("상단 좌측 브랜딩", str(top_ref.resolve())),
            ("우측 받침대 로고", str(pedestal_ref.resolve())),
        ]

    single_candidates = [
        ("참조 로고", REFS_DIR / f"{slug}.png"),
        ("참조 로고", REFS_DIR / "ibk.png"),
    ]
    for label, candidate in single_candidates:
        if candidate.is_file():
            return [(label, str(candidate.resolve()))]

    raise DetectionError(
        "참조 로고 이미지가 없습니다. "
        f"refs/{slug}_top.png, refs/{slug}_pedestal.png 를 추가하거나 "
        "--ref 옵션으로 지정하세요. crop-ref 명령으로 원본에서 잘라 만들 수 있습니다."
    )


def detect_logos(
    image_path: str,
    company_hint: str,
    method: str = "opencv",
    ref_path: str | None = None,
    threshold: float = 0.75,
    max_logos: int = 10,
) -> DetectionResult:
    """로컬 OpenCV 템플릿 매칭으로 기존 로고 위치를 탐지한다 (API 불필요)."""
    if method != "opencv":
        raise DetectionError(
            f"지원하지 않는 탐지 방식입니다: {method} (사용 가능: opencv)"
        )

    try:
        refs = resolve_ref_paths(company_hint, ref_path)
        return detect_logos_from_refs(
            image_path,
            refs,
            company_hint=company_hint,
            threshold=threshold,
            max_logos=max_logos,
        )
    except OpenCVDetectionError as error:
        raise DetectionError(error.message) from error


def _hint_to_slug(company_hint: str) -> str:
    lowered = company_hint.lower().strip()
    if "ibk" in lowered or "기업" in company_hint:
        return "ibk"
    compact = "".join(ch for ch in company_hint.lower() if ch.isalnum())
    return compact or "logo"
