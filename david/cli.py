"""CLIエントリーポイント - コマンドラインインターフェース"""

import click
from datetime import datetime
from david.storage import PhraseStorage
from david.llm import OllamaClient


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """David AI - 小説フレーズ蓄積&引用AIツール"""
    pass


@cli.command()
@click.option('--source', '-s', help='書籍名・作品名')
@click.option('--notes', '-n', help='メモ')
def add(source, notes):
    """新しいフレーズを追加"""
    storage = PhraseStorage()

    click.echo("=== フレーズを追加 ===")
    click.echo("フレーズを入力してください（複数行可、Ctrl+Dで終了）:")

    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass

    content = "\n".join(lines).strip()

    if not content:
        click.echo("エラー: フレーズが入力されていません", err=True)
        return

    if not source:
        source = click.prompt('書籍名・作品名（省略可）', default='', show_default=False)
        source = source.strip() or None

    if not notes:
        notes = click.prompt('メモ（省略可）', default='', show_default=False)
        notes = notes.strip() or None

    phrase = storage.add_phrase(content=content, source=source, notes=notes)

    click.echo()
    click.echo("✓ フレーズを追加しました")
    click.echo(f"ID: {phrase['id']}")
    if source:
        click.echo(f"出典: {source}")
    if notes:
        click.echo(f"メモ: {notes}")


@cli.command()
@click.option('--verbose', '-v', is_flag=True, help='詳細表示')
def list(verbose):
    """フレーズ一覧を表示"""
    storage = PhraseStorage()
    phrases = storage.get_all_phrases()

    if not phrases:
        click.echo("フレーズが登録されていません")
        click.echo("'david add' でフレーズを追加してください")
        return

    click.echo(f"=== フレーズ一覧 ({len(phrases)}件) ===")
    click.echo()

    for i, phrase in enumerate(phrases, 1):
        click.echo(f"[{i}] {phrase['content']}")

        if verbose or phrase.get('source') or phrase.get('notes'):
            if phrase.get('source'):
                click.echo(f"    出典: {phrase['source']}")
            if phrase.get('notes'):
                click.echo(f"    メモ: {phrase['notes']}")
            if verbose:
                added_at = datetime.fromisoformat(phrase['added_at'])
                click.echo(f"    追加日時: {added_at.strftime('%Y-%m-%d %H:%M')}")
                click.echo(f"    ID: {phrase['id']}")

        click.echo()


@cli.command()
@click.argument('query', required=False)
@click.option('--model', '-m', default='okamototk/llama-swallow:70b', help='使用するモデル')
def ask(query, model):
    """AIに相談（蓄積したフレーズを参照）"""
    storage = PhraseStorage()
    phrases = storage.get_all_phrases()

    client = OllamaClient(model=model)

    if not client.check_connection():
        click.echo("エラー: Ollamaに接続できません", err=True)
        click.echo("Ollamaが起動していることを確認してください", err=True)
        return

    if not query:
        click.echo("=== AI相談モード ===")
        click.echo(f"蓄積フレーズ数: {len(phrases)}件")
        click.echo("質問を入力してください（Ctrl+Cで終了）:")
        click.echo()

        try:
            query = click.prompt('質問', type=str)
        except click.Abort:
            click.echo("\n終了します")
            return

    if not query.strip():
        click.echo("エラー: 質問が入力されていません", err=True)
        return

    click.echo()
    click.echo(f"質問: {query}")
    click.echo()
    click.echo("回答:")
    click.echo("-" * 60)

    response = client.ask(phrases=phrases, user_query=query, stream=True)

    click.echo("-" * 60)


if __name__ == '__main__':
    cli()
