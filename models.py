"""공유 데이터 구조 — 로고 박스/탐지 결과/오류 타입.

여러 모듈(image_processor, opencv_detector, logo_detector, main)이 공통으로
사용하는 타입을 한곳에 모은다.
"""

from dataclasses import dataclass
from typing import TypedDict


class BoundingBox(TypedDict):
    x: int
    y: int
    width: int
    height: int


@dataclass
class LogoDetection:
    """탐지된 로고 1건."""

    logo_box: BoundingBox
    location: str
    confidence: float


@dataclass
class DetectionResult:
    """로고 탐지 결과 (복수 로고 지원)."""

    logos: list[LogoDetection]
    company_hint: str
    confidence: float

    @property
    def logo_boxes(self) -> list[BoundingBox]:
        return [item.logo_box for item in self.logos]


class DetectionError(Exception):
    """로고 영역 탐지 실패."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
