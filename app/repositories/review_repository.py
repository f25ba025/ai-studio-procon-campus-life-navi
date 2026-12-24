"""
口コミデータへのアクセスを担当
"""
from repositories.database import get_db, close_db

class ReviewRepository:
    """口コミテーブルへのデータアクセス"""

    def find_by_spot_id(self, spot_id):
        """施設IDで口コミを取得（投稿者名をuser_nameとして含む）"""
        conn = get_db()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            # ユーザーが存在しない口コミも表示するため、LEFT JOINで結合する
            cursor.execute('''
                SELECT r.*, COALESCE(u.name, '不明') AS user_name
                FROM reviews r
                LEFT JOIN users u ON r.user_id = u.user_id
                WHERE r.spot_id = ?
                ORDER BY r.created_at DESC
            ''', (spot_id,))
            reviews = [dict(row) for row in cursor.fetchall()]
            return reviews
        except Exception as e:
            print(f"口コミ取得エラー: {e}")
            return []
        finally:
            close_db(conn)

    def create(self, review_data):
        """口コミを作成"""
        conn = get_db()
        if not conn:
            return None

        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO reviews (user_id, spot_id, review_content, rating)
                VALUES (?, ?, ?, ?)
            ''', (
                review_data['user_id'],
                review_data['spot_id'],
                review_data['review_content'],
                review_data['rating']
            ))
            conn.commit()
            review_id = cursor.lastrowid
            return review_id
        except Exception as e:
            print(f"口コミ作成エラー: {e}")
            return None
        finally:
            close_db(conn)

    def update_photo_filename(self, review_id, photo_filename):
        """口コミの写真ファイル名を更新"""
        conn = get_db()
        if not conn:
            return False

        try:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE reviews
                SET photo_filename = ?
                WHERE review_id = ?
            ''', (photo_filename, review_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"写真ファイル名更新エラー: {e}")
            return False
        finally:
            close_db(conn)

    def find_by_id(self, review_id):
        """IDで口コミを取得"""
        conn = get_db()
        if not conn:
            return None

        try:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM reviews WHERE review_id = ?', (review_id,))
            review = cursor.fetchone()
            return dict(review) if review else None
        except Exception as e:
            print(f"口コミ取得エラー: {e}")
            return None
        finally:
            close_db(conn)

    def delete(self, review_id):
        """口コミを削除"""
        conn = get_db()
        if not conn:
            return False

        try:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM reviews WHERE review_id = ?', (review_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"口コミ削除エラー: {e}")
            return False
        finally:
            close_db(conn)

    def find_by_user_and_spot(self, user_id, spot_id):
        """特定ユーザーの特定施設への口コミを取得"""
        conn = get_db()
        if not conn:
            return None

        try:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM reviews WHERE user_id = ? AND spot_id = ?',
                (user_id, spot_id)
            )
            review = cursor.fetchone()
            return dict(review) if review else None
        except Exception as e:
            print(f"口コミ取得エラー: {e}")
            return None
        finally:
            close_db(conn)
