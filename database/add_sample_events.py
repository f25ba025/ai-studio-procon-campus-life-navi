#!/usr/bin/env python3
import sqlite3
import os
import sys

def get_db_path():
    """データベースファイルのパスを取得"""
    # 環境変数DB_PATHが設定されていればそれを使用（Docker用）
    db_path = os.environ.get('DB_PATH')
    if db_path:
        return db_path
    # 環境変数がなければデフォルトのパス（プロジェクトルート）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    return os.path.join(project_root, 'data', 'campus_life_navi.db')

def add_sample_events():
    """年間行事のサンプルデータを追加"""

    # データベースに接続
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 年間行事のサンプルデータ（2026年度: 2026年4月〜2027年3月）
    sample_events = [
        # 1月
        ('冬期集中講座', '2027-01-06', '2号館 PC実習室', 'bldg2', '講座', '資格試験に向けた2日間の集中講座。過去問題の解き方を講師が解説します。'),
        ('冬期集中講座', '2027-01-07', '2号館 PC実習室', 'bldg2', '講座', '資格試験に向けた2日間の集中講座。過去問題の解き方を講師が解説します。'),

        # 2月
        ('卒業制作展', '2027-02-15', '5号館 多目的スペース', 'bldg5', '展示', '卒業年次の学生が1年かけて作った作品を展示します。在校生も自由に見学できます。'),

        # 3月
        ('卒業式', '2027-03-28', '1号館 大講義室', 'bldg1', '式典', '卒業生を送り出す式典。式のあとは中庭で記念撮影ができます。'),

        # 4月
        ('入学式', '2026-04-05', '1号館 大講義室', 'bldg1', '式典', '新入生を迎える式典。式のあとにクラスごとの顔合わせがあります。'),
        ('新入生オリエンテーション', '2026-04-12', '体育館', 'gym', '交流', '校内の施設と学校生活のルールを先輩が案内します。クラス対抗のレクリエーションもあります。'),

        # 5月
        ('図書室利用ガイダンス', '2026-05-03', '3号館 図書室', 'bldg3', 'ガイダンス', '本の探し方と借り方、学習スペースの予約方法を司書が説明します。'),
        ('サークル紹介フェア', '2026-05-10', '学生ホール', 'hall', '交流', '各サークルがブースを出して活動を紹介します。その場で入部の申し込みができます。'),

        # 6月
        ('企業ガイダンス', '2026-06-14', '4号館 キャリアセンター', 'bldg4', 'ガイダンス', '採用担当の方から仕事の内容と求める人物像を聞ける説明会です。'),

        # 7月
        ('夏のオープンキャンパス', '2026-07-12', '1号館 学生課前', 'bldg1', '学校説明', '高校生に向けて授業を体験してもらう行事。在校生がスタッフとして案内します。'),
        ('夏の食堂フェア', '2026-07-25', '5号館 学生食堂', 'bldg5', '交流', '期間限定の冷たいメニューが並ぶ食堂のフェア。人気投票で秋の定番メニューが決まります。'),

        # 8月
        ('スポーツフェスティバル', '2026-08-02', '体育館', 'gym', 'スポーツ', 'クラス対抗で競う2日間のスポーツ大会。バスケットボールと綱引きが盛り上がります。'),
        ('スポーツフェスティバル', '2026-08-03', '体育館', 'gym', 'スポーツ', 'クラス対抗で競う2日間のスポーツ大会。バスケットボールと綱引きが盛り上がります。'),
        ('資格試験対策講座', '2026-08-09', '1号館 大講義室', 'bldg1', '講座', '秋の試験に向けた対策講座。約150人が参加する、年間で最大の講座です。'),
        ('納涼交流会', '2026-08-16', '5号館 学生食堂', 'bldg5', '交流', '学年をこえて話せる夕方の交流会。かき氷と軽食が出ます。'),

        # 9月
        ('インターンシップ報告会', '2026-09-20', '4号館 メディアスタジオ', 'bldg4', 'キャリア', '夏のインターンシップに参加した学生が、学んだことを発表します。'),

        # 10月
        ('学園祭', '2026-10-11', 'グラウンド 特設ステージ', 'ground', '学園祭', '模擬店とステージ発表でにぎわう年に一度の学園祭。作品の展示もあります。'),
        ('eスポーツ大会', '2026-10-18', '5号館 多目的スペース', 'bldg5', 'スポーツ', 'チームで対戦するゲーム大会。実況と配信も学生が担当します。'),

        # 11月
        ('球技大会', '2026-11-08', 'グラウンド', 'ground', 'スポーツ', 'フットサルとソフトボールで競う秋の球技大会。'),

        # 12月
        ('プログラミングコンテスト', '2026-12-06', '3号館 ラーニングコモンズ', 'bldg3', 'コンテスト', '決められた時間でアプリのバグを直す校内コンテスト。チームでも個人でも参加できます。'),
        # XSSテスト用行事（level_3のBのバグ確認用）
        ('<img src=x onerror="alert(\'XSS攻撃\')">テスト行事', '2026-12-25', '2号館 PC実習室', 'bldg2', 'その他', 'XSSテスト用の行事です。この行事名にはXSSコードが含まれています。'),
    ]

    # データを挿入
    try:
        cursor.executemany(
            'INSERT INTO events (event_name, event_date, location, area, category, description) VALUES (?, ?, ?, ?, ?, ?)',
            sample_events
        )
        conn.commit()
        print(f"✅ {len(sample_events)}件の行事データを追加しました！")

        # 追加後の行事数を確認
        cursor.execute('SELECT COUNT(*) FROM events')
        total_count = cursor.fetchone()[0]
        print(f"📊 行事テーブルの総データ数: {total_count}件")

        # 月別の行事数を表示
        print("\n月別行事数:")
        cursor.execute('''
            SELECT substr(event_date, 6, 2) as month, COUNT(*) as event_count
            FROM events
            GROUP BY month
            ORDER BY month
        ''')
        for row in cursor.fetchall():
            print(f"  {int(row[0])}月: {row[1]}件")

        # 棟別の行事数を表示
        print("\n棟別行事数:")
        cursor.execute('''
            SELECT area, COUNT(*) as event_count
            FROM events
            GROUP BY area
            ORDER BY event_count DESC
        ''')
        for row in cursor.fetchall():
            print(f"  {row[0]}: {row[1]}件")

    except sqlite3.IntegrityError as e:
        print(f"❌ エラー: データの重複があります。{e}")
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_sample_events()
