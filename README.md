# David AI

小説フレーズ蓄積&引用AIツール

## 概要

音読した小説のフレーズや描写を蓄積し、相談時にAIが蓄積されたフレーズを引用しながら回答するCLIツールです。

## 必要環境

- Python 3.8以上
- Ollama (Llama 3.1 Swallow 70B モデル)

## インストール

### 1. 仮想環境の作成（推奨）

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. パッケージのインストール

```bash
pip install -e .
```

## 使い方

### フレーズを追加

```bash
david add
```

対話的にフレーズを入力します。書籍名やメモも追加できます。

### フレーズ一覧を表示

```bash
david list
```

詳細表示:
```bash
david list -v
```

### AIに相談

```bash
david ask "心情描写について教えて"
```

または対話モード:

```bash
david ask
```

## データ保存場所

フレーズは `data/phrases.json` に保存されます。

## Ollamaのセットアップ

1. Ollamaをインストール: https://ollama.com
2. Llama 3.1 Swallow 70Bモデルをダウンロード:
   ```bash
   ollama pull okamototk/llama-swallow:70b
   ```
3. Ollamaを起動（バックグラウンドで自動起動します）
