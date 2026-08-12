from abc import ABC, abstractmethod


class Extractor(ABC):
    """予定が「自分に関係する」かを判定する抽象インターフェース。
    実装を差し替えれば、呼び出し側を変えずに判定方式を変更できる。"""

    @abstractmethod
    def is_related(self, event: dict, keywords: list[str]) -> bool:
        ...

    def annotate(self, events: list[dict], keywords: list[str]) -> list[dict]:
        """全予定に is_related フラグを付けて返す（共通処理）"""
        return [{**e, "is_related": self.is_related(e, keywords)} for e in events]