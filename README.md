# SQL-Masker

NDAに抵触せずにAIを活用するための、SQL匿名化・復元ツール。

## セットアップ

Python 3.10以上を推奨します。

```bash
pip install -r requirements.txt
```

## 構成

- `src/core.py`: 匿名化のコアロジック（単語境界 `\b` を使用した置換）。
- `src/cli.py`: CUIツール。ファイルの匿名化と復元を行います。
- `src/gui.py`: GUIツール (Mapping Builder)。SQLからカラムを抽出し、変換表を作成します。
- `mapping.json`: 変換設定ファイル。

## 使い方

### 1. 変換表の作成 (GUI)

```bash
python src/gui.py
```

- 左側のテキストエリアに `CREATE TABLE` 等のSQLを貼り付けます。
- 「Analyze」ボタンを押すとカラム名が抽出されます。
- 必要に応じて 「Randomize」で別名を生成したり、手動で編集したりします。
- 「Save mapping.json」で保存します。

### 2. 匿名化 (Mask)

AIに送信する前のコードを匿名化します。

```bash
python src/cli.py mask <入力ファイル/ディレクトリ> <出力先> --mapping mapping.json
```

### 3. 復元 (Unmask)

AIからの回答コードを元のカラム名に戻します。

```bash
python src/cli.py unmask <AIの回答ファイル> <出力先> --mapping mapping.json
```

## 注意事項

- 本ツールは単語境界（`\b`）に基づいた置換を行います。
- `mapping.json` を紛失すると復元ができなくなるため、大切に保管してください。
- 複雑なSQL構文や、文字列リテラル内の置換については、必要に応じて手動で確認してください。
