# PostgreSQL Database Information Collector

PostgreSQLデータベースの情報（テーブル、ビュー、シーケンス、トリガー、関数、プロシージャ）を収集してファイルに出力するPythonツールです。

## 機能

- テーブル情報の収集
- ビュー情報の収集
- シーケンス情報の収集
- トリガー情報の収集
- 関数情報の収集
- プロシージャ情報の収集
- 人が見やすい箇条書き形式での出力

## インストール

1. 依存関係をインストール:
```bash
pip install -r requirements.txt
```

## 設定

`config.json` ファイルでデータベース接続情報を設定してください:

```json
{
    "database": {
        "host": "localhost",
        "port": 5432,
        "database": "your_database_name",
        "user": "your_username",
        "password": "your_password"
    },
    "output": {
        "directory": "./output",
        "filename_prefix": "db_info"
    }
}
```

## 使用方法

### 基本的な使用方法
```bash
python db_info_collector.py
```

### 設定ファイルを指定する場合
```bash
python db_info_collector.py my_config.json
```

## 出力

- 出力ファイルは `output/` ディレクトリに保存されます
- ファイル名は `db_info_YYYYMMDD_HHMMSS.txt` 形式です
- 人が見やすい箇条書き形式で情報が出力されます

## 出力例

```
================================================================================
PostgreSQL データベース情報
================================================================================
収集日時: 2024-12-01T14:30:22.123456
データベース名: my_database

■ テーブル一覧
----------------------------------------
・スキーマ: public
  テーブル名: users
  所有者: postgres
  インデックス: あり
  ルール: なし
  トリガー: あり

■ ビュー一覧
----------------------------------------
・スキーマ: public
  ビュー名: user_summary
  所有者: postgres

...
```

## 必要な権限

データベースユーザーには以下の権限が必要です:
- 対象スキーマへのアクセス権限
- システムカタログ（pg_tables, pg_views等）への読み取り権限
- information_schemaへの読み取り権限

## 注意事項

- パスワードは設定ファイルに平文で保存されます。セキュリティにご注意ください
- 大量のデータがある場合、処理に時間がかかる場合があります
- 出力ディレクトリが存在しない場合は自動作成されます
