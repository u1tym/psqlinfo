#!/usr/bin/env python3
"""
PostgreSQL Database Information Collector

PostgreSQLデータベースの情報（テーブル、ビュー、シーケンス、トリガー、関数、プロシージャ）
を収集してファイルに出力するツール
"""

import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional
import psycopg2
from psycopg2.extras import RealDictCursor


class DatabaseInfoCollector:
    """PostgreSQLデータベース情報収集クラス"""

    def __init__(self, config_path: str = "config.json"):
        """
        初期化

        Args:
            config_path: 設定ファイルのパス
        """
        self.config = self._load_config(config_path)
        self.connection: Optional[psycopg2.extensions.connection] = None

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        設定ファイルを読み込む

        Args:
            config_path: 設定ファイルのパス

        Returns:
            設定情報の辞書
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"エラー: 設定ファイル '{config_path}' が見つかりません")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"エラー: 設定ファイルのJSON形式が不正です: {e}")
            sys.exit(1)

    def connect(self) -> None:
        """データベースに接続する"""
        try:
            db_config = self.config['database']
            self.connection = psycopg2.connect(
                host=db_config['host'],
                port=db_config['port'],
                database=db_config['database'],
                user=db_config['user'],
                password=db_config['password']
            )
            print(f"データベース '{db_config['database']}' に接続しました")
        except psycopg2.Error as e:
            print(f"データベース接続エラー: {e}")
            sys.exit(1)

    def disconnect(self) -> None:
        """データベース接続を切断する"""
        if self.connection:
            self.connection.close()
            print("データベース接続を切断しました")

    def _execute_query(self, query: str) -> List[Dict[str, Any]]:
        """
        SQLクエリを実行して結果を取得する

        Args:
            query: 実行するSQLクエリ

        Returns:
            クエリ結果のリスト
        """
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query)
                return cursor.fetchall()
        except psycopg2.Error as e:
            print(f"クエリ実行エラー: {e}")
            return []

    def get_tables(self) -> List[Dict[str, Any]]:
        """
        テーブル情報を取得する

        Returns:
            テーブル情報のリスト
        """
        query = """
        SELECT
            schemaname,
            tablename,
            tableowner,
            hasindexes,
            hasrules,
            hastriggers
        FROM pg_tables
        WHERE schemaname NOT IN ('information_schema', 'pg_catalog')
        ORDER BY schemaname, tablename;
        """
        return self._execute_query(query)

    def get_views(self) -> List[Dict[str, Any]]:
        """
        ビュー情報を取得する

        Returns:
            ビュー情報のリスト
        """
        query = """
        SELECT
            schemaname,
            viewname,
            viewowner,
            definition
        FROM pg_views
        WHERE schemaname NOT IN ('information_schema', 'pg_catalog')
        ORDER BY schemaname, viewname;
        """
        return self._execute_query(query)

    def get_sequences(self) -> List[Dict[str, Any]]:
        """
        シーケンス情報を取得する

        Returns:
            シーケンス情報のリスト
        """
        query = """
        SELECT
            schemaname,
            sequencename,
            sequenceowner,
            data_type,
            start_value,
            min_value,
            max_value,
            increment_by,
            cycle
        FROM pg_sequences
        WHERE schemaname NOT IN ('information_schema', 'pg_catalog')
        ORDER BY schemaname, sequencename;
        """
        return self._execute_query(query)

    def get_triggers(self) -> List[Dict[str, Any]]:
        """
        トリガー情報を取得する

        Returns:
            トリガー情報のリスト
        """
        query = """
        SELECT
            t.trigger_schema,
            t.trigger_name,
            t.event_manipulation,
            t.event_object_table,
            t.action_timing,
            t.action_statement
        FROM information_schema.triggers t
        WHERE t.trigger_schema NOT IN ('information_schema', 'pg_catalog')
        ORDER BY t.trigger_schema, t.trigger_name;
        """
        return self._execute_query(query)

    def get_functions(self) -> List[Dict[str, Any]]:
        """
        関数情報を取得する

        Returns:
            関数情報のリスト
        """
        query = """
        SELECT
            n.nspname as schema_name,
            p.proname as function_name,
            pg_get_function_result(p.oid) as return_type,
            pg_get_function_arguments(p.oid) as arguments,
            l.lanname as language,
            p.prosrc as source_code
        FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        JOIN pg_language l ON p.prolang = l.oid
        WHERE n.nspname NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
        ORDER BY n.nspname, p.proname;
        """
        return self._execute_query(query)

    def get_procedures(self) -> List[Dict[str, Any]]:
        """
        プロシージャ情報を取得する

        Returns:
            プロシージャ情報のリスト
        """
        query = """
        SELECT
            routine_schema,
            routine_name,
            routine_type,
            data_type as return_type,
            routine_definition
        FROM information_schema.routines
        WHERE routine_schema NOT IN ('information_schema', 'pg_catalog')
        AND routine_type = 'PROCEDURE'
        ORDER BY routine_schema, routine_name;
        """
        return self._execute_query(query)

    def collect_all_info(self) -> Dict[str, Any]:
        """
        すべての情報を収集する

        Returns:
            収集した情報の辞書
        """
        print("データベース情報を収集中...")

        info = {
            'collection_time': datetime.now().isoformat(),
            'database_name': self.config['database']['database'],
            'tables': self.get_tables(),
            'views': self.get_views(),
            'sequences': self.get_sequences(),
            'triggers': self.get_triggers(),
            'functions': self.get_functions(),
            'procedures': self.get_procedures()
        }

        print("情報収集が完了しました")
        return info

    def format_output(self, info: Dict[str, Any]) -> str:
        """
        収集した情報を人が見やすい形式にフォーマットする

        Args:
            info: 収集した情報

        Returns:
            フォーマットされた文字列
        """
        output = []
        output.append("=" * 80)
        output.append("PostgreSQL データベース情報")
        output.append("=" * 80)
        output.append(f"収集日時: {info['collection_time']}")
        output.append(f"データベース名: {info['database_name']}")
        output.append("")

        # テーブル情報
        output.append("■ テーブル一覧")
        output.append("-" * 40)
        if info['tables']:
            for table in info['tables']:
                output.append(f"・スキーマ: {table['schemaname']}")
                output.append(f"  テーブル名: {table['tablename']}")
                output.append(f"  所有者: {table['tableowner']}")
                output.append(f"  インデックス: {'あり' if table['hasindexes'] else 'なし'}")
                output.append(f"  ルール: {'あり' if table['hasrules'] else 'なし'}")
                output.append(f"  トリガー: {'あり' if table['hastriggers'] else 'なし'}")
                output.append("")
        else:
            output.append("テーブルは見つかりませんでした")
            output.append("")

        # ビュー情報
        output.append("■ ビュー一覧")
        output.append("-" * 40)
        if info['views']:
            for view in info['views']:
                output.append(f"・スキーマ: {view['schemaname']}")
                output.append(f"  ビュー名: {view['viewname']}")
                output.append(f"  所有者: {view['viewowner']}")
                output.append("")
        else:
            output.append("ビューは見つかりませんでした")
            output.append("")

        # シーケンス情報
        output.append("■ シーケンス一覧")
        output.append("-" * 40)
        if info['sequences']:
            for seq in info['sequences']:
                output.append(f"・スキーマ: {seq['schemaname']}")
                output.append(f"  シーケンス名: {seq['sequencename']}")
                output.append(f"  所有者: {seq['sequenceowner']}")
                output.append(f"  データ型: {seq['data_type']}")
                output.append(f"  開始値: {seq['start_value']}")
                output.append(f"  最小値: {seq['min_value']}")
                output.append(f"  最大値: {seq['max_value']}")
                output.append(f"  増分: {seq['increment_by']}")
                output.append(f"  サイクル: {'あり' if seq['cycle'] else 'なし'}")
                output.append("")
        else:
            output.append("シーケンスは見つかりませんでした")
            output.append("")

        # トリガー情報
        output.append("■ トリガー一覧")
        output.append("-" * 40)
        if info['triggers']:
            for trigger in info['triggers']:
                output.append(f"・スキーマ: {trigger['trigger_schema']}")
                output.append(f"  トリガー名: {trigger['trigger_name']}")
                output.append(f"  対象テーブル: {trigger['event_object_table']}")
                output.append(f"  イベント: {trigger['event_manipulation']}")
                output.append(f"  タイミング: {trigger['action_timing']}")
                output.append("")
        else:
            output.append("トリガーは見つかりませんでした")
            output.append("")

        # 関数情報
        output.append("■ 関数一覧")
        output.append("-" * 40)
        if info['functions']:
            for func in info['functions']:
                output.append(f"・スキーマ: {func['schema_name']}")
                output.append(f"  関数名: {func['function_name']}")
                output.append(f"  戻り値型: {func['return_type']}")
                output.append(f"  引数: {func['arguments']}")
                output.append(f"  言語: {func['language']}")
                output.append("")
        else:
            output.append("関数は見つかりませんでした")
            output.append("")

        # プロシージャ情報
        output.append("■ プロシージャ一覧")
        output.append("-" * 40)
        if info['procedures']:
            for proc in info['procedures']:
                output.append(f"・スキーマ: {proc['routine_schema']}")
                output.append(f"  プロシージャ名: {proc['routine_name']}")
                output.append(f"  戻り値型: {proc['return_type']}")
                output.append("")
        else:
            output.append("プロシージャは見つかりませんでした")
            output.append("")

        output.append("=" * 80)
        output.append("情報収集完了")
        output.append("=" * 80)

        return "\n".join(output)

    def save_to_file(self, content: str) -> str:
        """
        内容をファイルに保存する

        Args:
            content: 保存する内容

        Returns:
            保存されたファイルのパス
        """
        # 出力ディレクトリを作成
        output_dir = self.config['output']['directory']
        os.makedirs(output_dir, exist_ok=True)

        # ファイル名を生成
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.config['output']['filename_prefix']}_{timestamp}.txt"
        filepath = os.path.join(output_dir, filename)

        # ファイルに保存
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        return filepath

    def run(self) -> None:
        """メイン処理を実行する"""
        try:
            self.connect()
            info = self.collect_all_info()
            formatted_content = self.format_output(info)
            filepath = self.save_to_file(formatted_content)
            print(f"結果をファイルに保存しました: {filepath}")
        except Exception as e:
            print(f"エラーが発生しました: {e}")
            sys.exit(1)
        finally:
            self.disconnect()


def main():
    """メイン関数"""
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
    else:
        config_path = "config.json"

    collector = DatabaseInfoCollector(config_path)
    collector.run()


if __name__ == "__main__":
    main()
