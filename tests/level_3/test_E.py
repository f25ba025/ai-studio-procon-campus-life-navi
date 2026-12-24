#!/usr/bin/env python3
"""
Level 3 - Issue E のテストスクリプト
問題: 口コミ投稿フォームで、JavaScriptによる口コミ内容のバリデーションが実装されていない
期待: 口コミ内容が空白または空白スペースのみの場合、エラーメッセージを表示すること
"""

import sys
from playwright.sync_api import sync_playwright


def test_review_text_validation():
    """
    口コミ投稿フォームで口コミ内容が空白の場合にバリデーションが動作するかをチェック
    """
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        # 口コミのAPIを差し替える。
        # なぜ: アプリのアラートはどれも「口コミ」を含む（「投稿しました」「投稿に失敗しました」「既に投稿済み」）。
        # 文だけで見ると、チェックがなくても合格してしまうため、
        # 「アラートが出て、口コミの送信（POST）が行われなかったこと」で判定する。
        # 一覧の取得（GET）は空にして、「既に投稿済み」のアラートが出ないようにする。
        # 送信（POST）はサーバーに届けず記録だけするので、データベースは変わらない。
        posted = []

        def handle_reviews(route):
            if route.request.method == 'POST':
                posted.append(route.request.url)
                route.fulfill(status=200, content_type='application/json',
                              body='{"success": false, "error": "テスト用のため送信していません"}')
            else:
                route.fulfill(status=200, content_type='application/json', body='[]')

        # 採点のコンテナの Playwright 1.40 では、'**/api/reviews**' の形だと口コミの取得が差し替わらなかった。
        # そのため、URL に '/api/reviews' が含まれるかで選ぶ
        page.route(lambda url: '/api/reviews' in url, handle_reviews)

        try:
            # spot-detail.htmlにアクセス
            page.goto('http://localhost:3001/spot-detail.html?id=1', wait_until='networkidle')

            # localStorageにテストユーザー情報を設定してログイン状態にする
            page.evaluate("""
                localStorage.setItem('currentUser', JSON.stringify({
                    user_id: 1,
                    name: 'テストユーザー'
                }));
            """)

            # ページをリロードしてログイン状態を反映
            page.reload(wait_until='networkidle')

            print("テストユーザーでログインしました")

            # 口コミフォームが表示されるか確認
            review_form = page.locator('#reviewForm')

            if review_form.count() == 0:
                print("❌ エラー: 口コミフォームが見つかりませんでした")
                browser.close()
                return False

            print("✅ 口コミフォームを見つけました")

            # 口コミセクションまでスクロール
            page.evaluate("document.querySelector('#reviewForm').scrollIntoView()")
            page.wait_for_timeout(500)

            # 名前を入力
            # 3/C を直すと、ログイン中は名前の欄に名前が入り、読み取り専用になる。
            # 読み取り専用の欄に書き込もうとするとエラーになるので、書き込めるときだけ入力する
            name_input = page.locator('#reviewerName')
            if name_input.is_editable():
                name_input.fill('テストユーザー')

            # 星評価を設定（バリデーションが星評価だけでなく口コミ内容もチェックするため）
            star_buttons = page.locator('.star-rating .star')
            if star_buttons.count() > 0:
                star_buttons.nth(4).click()  # 5つ星を選択
                print("星評価を5に設定しました")

            # 口コミテキストに空白スペースのみを入力
            review_text = page.locator('#reviewText')
            review_text.fill('   ')  # 空白スペースのみ

            print("口コミテキストに空白スペースのみを入力しました")

            # ダイアログ（alert）をキャプチャ
            dialog_message = None

            def handle_dialog(dialog):
                nonlocal dialog_message
                dialog_message = dialog.message
                dialog.accept()

            page.on('dialog', handle_dialog)

            # 投稿ボタンをクリック
            submit_button = page.locator('#reviewForm button[type="submit"]')
            submit_button.click()
            page.wait_for_timeout(1000)

            browser.close()

            # 空白だけの口コミが送信されていたら不合格（送信のあとのアラートは、チェックのアラートではない）
            if posted:
                print(f"❌ 不合格: 空白スペースのみの口コミが送信されました（アラート: 「{dialog_message}」）")
                print("   送信する前に、JavaScriptで口コミ内容をチェックしてください")
                return False

            # アラートが表示されたかチェック
            if dialog_message:
                print(f"✅ アラートが表示されました: 「{dialog_message}」")
                # 口コミ内容に関するメッセージかチェック
                if '口コミ' in dialog_message or '内容' in dialog_message or '入力' in dialog_message or '空' in dialog_message:
                    print("✅ 合格: 口コミ内容のバリデーションが正しく動作しています")
                    return True
                else:
                    print("⚠️  アラートは表示されましたが、口コミ内容に関するメッセージではありませんでした")
                    return False
            else:
                print("❌ 不合格: 空白スペースのみでもアラートが表示されませんでした")
                print("   JavaScriptバリデーションが実装されていない可能性があります")
                return False

        except Exception as e:
            print(f"❌ エラー: テスト実行中にエラーが発生しました: {e}")
            browser.close()
            return False


def main():
    print("=" * 60)
    print("Level 3 - Issue E: 口コミ内容バリデーションチェック")
    print("=" * 60)
    print("※ このテストを実行する前に、ポート3001でアプリケーションが起動している必要があります")
    print("=" * 60)
    print()

    result = test_review_text_validation()

    print()
    print("=" * 60)
    if result:
        print("✅ テスト合格")
        print()
        print("口コミ内容のバリデーションが正しく実装されています。")
        print("口コミ内容が空白またはスペースのみの場合、エラーメッセージが表示されます。")
        sys.exit(0)
    else:
        print("❌ テスト不合格")
        print()
        print("口コミ内容のバリデーションに問題があります。")
        print("口コミ内容が空白またはスペースのみの場合、JavaScriptでエラーメッセージを表示してください。")
        print("Issue Eの「どうあるべきか」を確認してください。")
        sys.exit(1)


if __name__ == "__main__":
    main()
