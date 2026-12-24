"""
統計データのビジネスロジックを担当
"""
import time

from repositories.stats_repository import StatsRepository

class StatsService:
    """統計データのビジネスロジック（取得結果を一定時間メモリにキャッシュする）"""

    CACHE_TIMEOUT = 300  # キャッシュの有効期限（秒）

    def __init__(self):
        self.repository = StatsRepository()
        self.cache = {}  # {キー: (データ, 有効期限)}

    def _get_cache(self, key):
        """有効期限内のキャッシュを取得（なければNone）"""
        data, expires_at = self.cache.get(key, (None, 0))
        return data if time.monotonic() < expires_at else None

    def _set_cache(self, key, data):
        """データをキャッシュに保存"""
        self.cache[key] = (data, time.monotonic() + self.CACHE_TIMEOUT)

    def get_summary(self):
        """基本統計情報を取得"""
        cached = self._get_cache('summary')
        if cached:
            return cached

        summary = self.repository.fetch_summary()
        if not summary:
            # データ取得失敗時のデフォルト値（復旧後すぐ反映されるよう、キャッシュしない）
            return {
                'total_spots': 0,
                'total_reviews': 0,
                'total_users': 0,
                'total_events': 0,
                'avg_rating_overall': 0
            }

        # 口コミが0件のとき平均評価はNULLになるので、確認してから丸める
        if summary['avg_rating_overall'] is not None:
            summary['avg_rating_overall'] = round(summary['avg_rating_overall'], 1)
        else:
            summary['avg_rating_overall'] = 0

        self._set_cache('summary', summary)
        return summary

    def get_spots_by_area(self, area_filter=None):
        """棟別施設数を取得"""
        # 絞り込み条件は任意の文字列でキャッシュが増え続けるため、全件取得のみキャッシュする
        if not area_filter:
            cached = self._get_cache('spots_by_area')
            if cached:
                return cached

        areas = self.repository.fetch_spots_by_area(area_filter)
        if not areas:
            return []

        if not area_filter:
            self._set_cache('spots_by_area', areas)
        return areas

    def get_events_by_month(self):
        """月別行事数を取得（全12ヶ月分、データがない月は0件として返す）"""
        cached = self._get_cache('events_by_month')
        if cached:
            return cached

        months = self.repository.fetch_events_by_month()

        # 全12ヶ月のデータを準備（データがない月は0件）
        result = []
        month_dict = {month['month']: month['count'] for month in months}

        month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']

        for month_num in range(1, 13):
            result.append({
                'month': month_num,
                'month_name': month_names[month_num - 1],
                'count': month_dict.get(month_num, 0)
            })

        if months:
            self._set_cache('events_by_month', result)
        return result

    def get_top_spots(self, limit=5):
        """人気施設ランキングを取得"""
        try:
            limit = int(limit)
            if limit < 1:
                limit = 5
            if limit > 20:
                limit = 20
        except (ValueError, TypeError):
            limit = 5

        cache_key = f'top_spots_{limit}'
        cached = self._get_cache(cache_key)
        if cached:
            return cached

        spots = self.repository.fetch_top_spots(limit)
        if not spots:
            return []

        # 評価を小数点1桁に丸める
        for spot in spots:
            spot['avg_rating'] = round(spot['avg_rating'], 1)

        self._set_cache(cache_key, spots)
        return spots
