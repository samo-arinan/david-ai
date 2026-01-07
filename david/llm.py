"""Ollama連携モジュール - ローカルLLMとの通信"""

import json
import requests
from typing import List, Dict, Optional


class OllamaClient:
    """Ollama APIとの通信を管理するクラス"""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "okamototk/llama-swallow:70b"
    ):
        """
        初期化

        Args:
            base_url: Ollama APIのベースURL
            model: 使用するモデル名
        """
        self.base_url = base_url
        self.model = model
        self.api_url = f"{base_url}/api/generate"

    def _build_prompt(self, phrases: List[Dict], user_query: str) -> str:
        """
        プロンプトを構築

        Args:
            phrases: フレーズのリスト
            user_query: ユーザーの質問

        Returns:
            構築されたプロンプト
        """
        prompt_parts = [
            "あなたは創作や文章表現のアドバイザーです。",
            "以下は、ユーザーが蓄積した小説のフレーズ集です：",
            ""
        ]

        if not phrases:
            prompt_parts.append("（まだフレーズが登録されていません）")
        else:
            for i, phrase in enumerate(phrases, 1):
                phrase_text = f"{i}. {phrase['content']}"
                if phrase.get('source'):
                    phrase_text += f" （出典: {phrase['source']}）"
                if phrase.get('notes'):
                    phrase_text += f" [メモ: {phrase['notes']}]"
                prompt_parts.append(phrase_text)

        prompt_parts.extend([
            "",
            f"ユーザーの質問：{user_query}",
            "",
            "関連するフレーズを引用しながら、的確なアドバイスをしてください。"
        ])

        return "\n".join(prompt_parts)

    def ask(self, phrases: List[Dict], user_query: str, stream: bool = True) -> str:
        """
        質問をOllamaに送信して回答を取得

        Args:
            phrases: フレーズのリスト
            user_query: ユーザーの質問
            stream: ストリーミング出力するかどうか

        Returns:
            AIの回答
        """
        prompt = self._build_prompt(phrases, user_query)

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream
        }

        try:
            if stream:
                return self._stream_response(payload)
            else:
                return self._get_response(payload)
        except requests.exceptions.ConnectionError:
            return "エラー: Ollamaに接続できませんでした。Ollamaが起動していることを確認してください。"
        except Exception as e:
            return f"エラー: {str(e)}"

    def _stream_response(self, payload: Dict) -> str:
        """
        ストリーミングレスポンスを処理

        Args:
            payload: リクエストペイロード

        Returns:
            AIの回答
        """
        response_text = ""

        with requests.post(self.api_url, json=payload, stream=True) as response:
            response.raise_for_status()

            for line in response.iter_lines():
                if line:
                    try:
                        json_response = json.loads(line)
                        if "response" in json_response:
                            chunk = json_response["response"]
                            response_text += chunk
                            print(chunk, end="", flush=True)

                        if json_response.get("done", False):
                            print()
                            break
                    except json.JSONDecodeError:
                        continue

        return response_text

    def _get_response(self, payload: Dict) -> str:
        """
        非ストリーミングレスポンスを取得

        Args:
            payload: リクエストペイロード

        Returns:
            AIの回答
        """
        response = requests.post(self.api_url, json=payload)
        response.raise_for_status()

        result = response.json()
        return result.get("response", "")

    def check_connection(self) -> bool:
        """
        Ollamaへの接続をチェック

        Returns:
            接続可能かどうか
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except requests.exceptions.ConnectionError:
            return False
