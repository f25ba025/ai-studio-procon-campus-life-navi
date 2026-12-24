"""
行事データへのアクセスを担当
"""
from repositories.database import get_db, close_db

class EventRepository:
    """行事テーブルへのデータアクセス"""

    def find_all(self):
        """全行事を取得"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM events ORDER BY event_date')
            events = [dict(row) for row in cursor.fetchall()]
            return events
        except Exception as e:
            print(f"行事一覧取得エラー: {e}")
            return []
        finally:
            close_db(conn)

    def find_by_month(self, month):
        """月別で行事を取得"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            # 月の範囲チェックがない（13月なども受け付ける）
            # 月の形式は "01", "02", ... "12"
            month_str = f'{int(month):02d}'
            cursor.execute('''
                SELECT * FROM events
                WHERE substr(event_date, 6, 2) = ?
                ORDER BY event_date
            ''', (month_str,))
            events = [dict(row) for row in cursor.fetchall()]
            return events
        except Exception as e:
            print(f"月別行事取得エラー: {e}")
            return []
        finally:
            close_db(conn)

    def find_by_area(self, area):
        """棟別で行事を取得"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM events
                WHERE area = ?
                ORDER BY event_date
            ''', (area,))
            events = [dict(row) for row in cursor.fetchall()]
            return events
        except Exception as e:
            print(f"棟別行事取得エラー: {e}")
            return []
        finally:
            close_db(conn)

    def find_by_month_and_area(self, month, area):
        """月と棟の両方の条件で行事を取得"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            month_str = f'{int(month):02d}'
            cursor.execute('''
                SELECT * FROM events
                WHERE substr(event_date, 6, 2) = ? AND area = ?
                ORDER BY event_date
            ''', (month_str, area))
            events = [dict(row) for row in cursor.fetchall()]
            return events
        except Exception as e:
            print(f"月別・棟別行事取得エラー: {e}")
            return []
        finally:
            close_db(conn)

    def find_by_keyword(self, keyword):
        """キーワードで行事を検索（行事名、場所、説明から検索）"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            # SQLインジェクション脆弱性（文字列連結を使用）
            query = f'''
                SELECT * FROM events
                WHERE event_name LIKE '%{keyword}%'
                   OR location LIKE '%{keyword}%'
                   OR description LIKE '%{keyword}%'
                ORDER BY event_date
            '''
            cursor.execute(query)
            events = [dict(row) for row in cursor.fetchall()]
            return events
        except Exception as e:
            print(f"行事検索エラー: {e}")
            return []
        finally:
            close_db(conn)
