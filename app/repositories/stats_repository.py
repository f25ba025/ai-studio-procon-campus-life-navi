"""
統計データへのアクセスを担当
"""
from repositories.database import get_db, close_db

class StatsRepository:
    """統計データへのデータアクセス"""

    def fetch_summary(self):
        """基本統計情報を取得"""
        conn = get_db()
        if not conn:
            return None

        try:
            cursor = conn.cursor()
            # バグ: COALESCEがないため、口コミが0件の時にNULLが返る
            cursor.execute('''
                SELECT
                    (SELECT COUNT(*) FROM campus_spots) as total_spots,
                    (SELECT COUNT(*) FROM reviews) as total_reviews,
                    (SELECT COUNT(*) FROM users) as total_users,
                    (SELECT COUNT(*) FROM events) as total_events,
                    (SELECT AVG(avg_rating) FROM campus_spots WHERE review_count > 0) as avg_rating_overall
            ''')
            result = cursor.fetchone()
            return dict(result) if result else None
        except Exception as e:
            print(f"基本統計取得エラー: {e}")
            return None
        finally:
            close_db(conn)

    def fetch_spots_by_area(self, area_filter=None):
        """棟別施設数を取得"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            # バグ: N+1クエリ問題 - 施設ごとに個別にクエリを発行している
            # さらにバグ: SQLインジェクション脆弱性 - area_filterを直接埋め込んでいる
            if area_filter:
                # バグ: f-stringで直接埋め込み（SQLインジェクション）
                query = f"SELECT spot_id FROM campus_spots WHERE address LIKE '%{area_filter}%'"
                cursor.execute(query)
            else:
                cursor.execute('SELECT spot_id FROM campus_spots')
            spot_ids = [row['spot_id'] for row in cursor.fetchall()]

            # 各施設の詳細を個別に取得（N+1クエリ）
            spots = []
            for spot_id in spot_ids:
                cursor.execute('SELECT spot_id, spot_name, address FROM campus_spots WHERE spot_id = ?', (spot_id,))
                spot = cursor.fetchone()
                if spot:
                    spots.append(spot)

            # 棟ごとにカウント
            area_count = {}
            for spot in spots:
                address = spot['address'] or ''
                area = self._determine_area(address, spot['spot_name'])
                area_count[area] = area_count.get(area, 0) + 1

            # 結果を整形
            area_names = {
                'bldg1': '1号館',
                'bldg2': '2号館',
                'bldg3': '3号館',
                'bldg4': '4号館',
                'bldg5': '5号館',
                'gym': '体育館',
                'other': 'その他'
            }

            result = []
            for area, count in area_count.items():
                result.append({
                    'area': area,
                    'area_name': area,
                    'count': count
                })

            # カウント順でソート
            result.sort(key=lambda x: x['count'], reverse=True)
            return result

        except Exception as e:
            print(f"棟別統計取得エラー: {e}")
            return []
        finally:
            close_db(conn)

    def _determine_area(self, address, spot_name):
        """場所と施設名から棟を判定"""
        if '1号館' in address:
            return 'bldg1'
        elif '2号館' in address:
            return 'bldg2'
        elif '3号館' in address:
            return 'bldg3'
        elif '4号館' in address or 'スタジオ' in spot_name:
            return 'bldg4'
        elif '5号館' in address or '食堂' in spot_name:
            return 'bldg5'
        elif '体育館' in address:
            return 'gym'
        else:
            return 'other'

    def fetch_events_by_month(self):
        """月別行事数を取得"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            # バグ: GROUP BY に event_id も含めてしまい、正しく集計できない
            cursor.execute('''
                SELECT
                    CAST(substr(event_date, 6, 2) AS INTEGER) as month,
                    COUNT(*) as count
                FROM events
                GROUP BY month, event_id
                ORDER BY month
            ''')
            events = cursor.fetchall()

            # 月名を追加
            result = []
            for event in events:
                result.append({
                    'month': event['month'],
                    'month_name': f"{event['month']}月",
                    'count': event['count']
                })

            return result

        except Exception as e:
            print(f"月別行事統計取得エラー: {e}")
            return []
        finally:
            close_db(conn)

    def fetch_top_spots(self, limit=5):
        """人気施設ランキングを取得"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT spot_id, spot_name, avg_rating, review_count
                FROM campus_spots
                WHERE review_count > 0
                ORDER BY avg_rating DESC, review_count DESC, spot_id ASC
                LIMIT ?
            ''', (limit,))
            spots = [dict(row) for row in cursor.fetchall()]
            return spots

        except Exception as e:
            print(f"人気施設ランキング取得エラー: {e}")
            return []
        finally:
            close_db(conn)
