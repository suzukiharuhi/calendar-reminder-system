import unicodedata
from .base import Extractor


def _normalize(text: str) -> str:
    # 全角/半角・大文字小文字の揺れを吸収する
    # 例) "ＡＢＣｄｅｆ" → "abcdef"
    return unicodedata.normalize("NFKC", text or "").lower()


class KeywordExtractor(Extractor):
    """Must実装：タイトル・説明文への単純な部分一致判定"""

    def is_related(self, event: dict, keywords: list[str]) -> bool:
        if not keywords:
            return False
        text = _normalize(event.get("title", "")) + " " + _normalize(event.get("description", ""))
        return any(_normalize(k) in text for k in keywords if k.strip())