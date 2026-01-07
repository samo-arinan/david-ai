"""データストレージモジュール - フレーズの保存・読み込み"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class PhraseStorage:
    """フレーズデータの永続化を管理するクラス"""

    def __init__(self, data_file: str = "data/phrases.json"):
        """
        初期化

        Args:
            data_file: データファイルのパス
        """
        self.data_file = Path(data_file)
        self._ensure_data_file()

    def _ensure_data_file(self):
        """データファイルとディレクトリが存在することを確認"""
        self.data_file.parent.mkdir(parents=True, exist_ok=True)

        if not self.data_file.exists():
            self._save_data({"phrases": []})

    def _load_data(self) -> Dict:
        """データファイルを読み込む"""
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"警告: データファイルの読み込みに失敗しました: {e}")
            return {"phrases": []}

    def _save_data(self, data: Dict):
        """データファイルに保存"""
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_phrase(
        self,
        content: str,
        source: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Dict:
        """
        新しいフレーズを追加

        Args:
            content: フレーズの内容
            source: 書籍名・作品名（オプション）
            notes: メモ（オプション）

        Returns:
            追加されたフレーズデータ
        """
        data = self._load_data()

        phrase = {
            "id": str(uuid.uuid4()),
            "content": content,
            "source": source,
            "notes": notes,
            "added_at": datetime.now().isoformat()
        }

        data["phrases"].append(phrase)
        self._save_data(data)

        return phrase

    def get_all_phrases(self) -> List[Dict]:
        """
        すべてのフレーズを取得

        Returns:
            フレーズのリスト
        """
        data = self._load_data()
        return data.get("phrases", [])

    def get_phrase_count(self) -> int:
        """
        フレーズの総数を取得

        Returns:
            フレーズの総数
        """
        return len(self.get_all_phrases())

    def search_phrases(self, keyword: str) -> List[Dict]:
        """
        キーワードでフレーズを検索

        Args:
            keyword: 検索キーワード

        Returns:
            マッチしたフレーズのリスト
        """
        all_phrases = self.get_all_phrases()
        keyword_lower = keyword.lower()

        return [
            phrase for phrase in all_phrases
            if keyword_lower in phrase.get("content", "").lower()
            or keyword_lower in phrase.get("source", "").lower()
            or keyword_lower in phrase.get("notes", "").lower()
        ]
