"""
行事のビジネスロジック
"""
from repositories.event_repository import EventRepository

class EventService:
    """行事に関するビジネスロジック"""

    def __init__(self):
        self.event_repo = EventRepository()

    def get_all_events(self):
        """全行事を取得"""
        return self.event_repo.find_all()

    def get_events_by_month(self, month):
        """月別で行事を取得"""
        return self.event_repo.find_by_month(month)

    def get_events_by_area(self, area):
        """棟別で行事を取得"""
        return self.event_repo.find_by_area(area)

    def get_events_by_month_and_area(self, month, area):
        """月と棟の両方の条件で行事を取得"""
        return self.event_repo.find_by_month_and_area(month, area)

    def search_events(self, keyword):
        """キーワードで行事を検索"""
        return self.event_repo.find_by_keyword(keyword)
