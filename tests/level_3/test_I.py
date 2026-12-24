#!/usr/bin/env python3
"""
Level 3 - Issue I のテストスクリプト
問題: 行事コントローラーでエラーハンドリングが不十分（例外発生時にスタックトレースが露出）
期待: try-exceptでエラーをキャッチして適切なエラーレスポンスを返すこと

確かめ方:
    行事のAPI（get_events と search_events）の中で、わざと例外を起こす。
    リポジトリ層が例外をすべて捕まえて空の一覧を返すため、URL の値を変えるだけでは
    コントローラーまで例外が届かない。そこでサービスの関数を、例外を投げる関数に差し替える。
    開発用サーバー（debug）と同じく、捕まえていない例外は外に出る設定にして呼び出し、
    次の3つを満たせば合格とする。
      1. 例外がコントローラーで捕まえられている（外に出てこない）
      2. 応答がエラーのステータス（400以上）で、JSON の "error" にメッセージがある
      3. 応答に例外の中身（内部の情報）やスタックトレースが入っていない
"""

import json
import os
import sys

# app/ のモジュール（config、controllers など）を読み込めるようにする
APP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'app')
sys.path.insert(0, os.path.abspath(APP_DIR))

# 例外に入れておく「内部の情報」。応答にこの文が出たら、内部の情報が漏れている
SECRET = 'テスト用の内部情報: /app/data/campus_life_navi.db'

# (確かめるURL, 差し替えるサービスの関数, 説明)
CASES = [
    ('/api/events', 'get_all_events', 'get_events()（行事の一覧）'),
    ('/api/events?month=4', 'get_events_by_month', 'get_events()（月で絞り込み）'),
    ('/api/events/search?q=test', 'search_events', 'search_events()（行事の検索）'),
]


def raise_error(*args, **kwargs):
    raise RuntimeError(SECRET)


def check_case(client, event_service, url, method, label):
    """1つのURLについて、例外が起きたときの応答を確かめる"""
    print(f"--- {label}: {url}")
    setattr(event_service, method, raise_error)
    try:
        response = client.get(url)
    except Exception:
        print("❌ 例外が捕まえられていません（サーバーではスタックトレースが表示されます）")
        return False
    finally:
        delattr(event_service, method)  # 差し替えを元に戻す

    body = response.get_data(as_text=True)
    data = response.get_json(silent=True)
    # jsonify は日本語を \uXXXX の形で書くので、JSON は読み直した中身でも探す
    body_json = json.dumps(data, ensure_ascii=False) if data is not None else ''

    if SECRET in body or SECRET in body_json or 'Traceback' in body:
        print("❌ 応答に例外の中身（内部の情報）が入っています")
        print("   str(e) などをそのまま返さず、利用者向けの決まったメッセージを返してください")
        return False

    if response.status_code < 400:
        print(f"❌ エラーなのに、ステータスが {response.status_code} になっています（400以上にしてください）")
        return False

    if not isinstance(data, dict) or not data.get('error'):
        print("❌ 応答が JSON の {'error': 'メッセージ'} の形になっていません")
        return False

    print(f"✅ ステータス {response.status_code}、メッセージ「{data['error']}」")
    return True


def test_error_handling():
    """行事のAPIで例外が起きたとき、安全なエラーの応答が返るかをチェック"""
    try:
        from app import app
        import controllers.event_controller as event_controller
    except Exception as e:
        print(f"❌ エラー: アプリを読み込めませんでした: {e}")
        return False

    # 開発用サーバー（debug）と同じく、捕まえていない例外を外に出す
    app.config['PROPAGATE_EXCEPTIONS'] = True
    client = app.test_client()

    results = [check_case(client, event_controller.event_service, url, method, label)
               for url, method, label in CASES]
    return all(results)


def main():
    print("=" * 60)
    print("Level 3 - Issue I: エラーハンドリングチェック")
    print("=" * 60)
    print()

    result = test_error_handling()

    print()
    print("=" * 60)
    if result:
        print("✅ テスト合格")
        print()
        print("エラーハンドリングが正しく実装されています。")
        print("例外発生時にスタックトレースが露出しません。")
        sys.exit(0)
    else:
        print("❌ テスト不合格")
        print()
        print("エラーハンドリングに問題があります。")
        print("get_events() と search_events() の両方で、try-exceptでエラーをキャッチして")
        print("適切なエラーレスポンスを返してください。")
        print("Issue Iの「どうあるべきか」を確認してください。")
        sys.exit(1)


if __name__ == "__main__":
    main()
