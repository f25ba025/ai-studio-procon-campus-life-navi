"""
口コミのビジネスロジック
"""
from repositories.review_repository import ReviewRepository
from services.file_service import FileService

class ReviewService:
    """口コミに関するビジネスロジック"""

    def __init__(self):
        self.review_repo = ReviewRepository()
        self.file_service = FileService()

    def get_reviews_by_spot(self, spot_id):
        """施設の口コミを取得"""
        # N+1クエリ問題
        # 口コミを取得後、ループ内で各口コミのユーザー名を取得している
        # 口コミが100件あれば、1回（口コミ取得）+ 100回（ユーザー名取得）= 101回のクエリ
        from repositories.user_repository import UserRepository
        user_repo = UserRepository()

        reviews = self.review_repo.find_by_spot_id(spot_id)

        # 各口コミにユーザー名を追加（N+1問題発生）
        for review in reviews:
            user = user_repo.find_by_id(review['user_id'])
            review['user_name'] = user['name'] if user else '不明'

        return reviews

    def create_review(self, review_data):
        """口コミを作成（画像なし）"""
        # 必須フィールドチェック
        required_fields = ['user_id', 'spot_id', 'review_content', 'rating']
        for field in required_fields:
            if field not in review_data:
                return {'success': False, 'error': f'{field}が指定されていません'}

        # 文字数制限チェックがない（10万文字でも投稿可能）
        # 本来は len(review_data['review_content']) > 1000 などでチェックすべき

        # 重複チェック：既に口コミが存在する場合はエラー
        existing_review = self.review_repo.find_by_user_and_spot(
            review_data['user_id'],
            review_data['spot_id']
        )
        if existing_review:
            return {
                'success': False,
                'error': 'この施設には既に口コミを投稿済みです。1つの施設につき1つの口コミのみ投稿できます。'
            }

        # 口コミ作成
        review_id = self.review_repo.create(review_data)

        if review_id:
            return {
                'success': True,
                'review_id': review_id,
                'message': '口コミを投稿しました'
            }
        else:
            return {'success': False, 'error': '口コミの作成に失敗しました'}

    def create_review_with_photo(self, request):
        """口コミを作成（画像あり）"""
        # フォームデータの取得
        user_id = request.form.get('user_id')
        spot_id = request.form.get('spot_id')
        review_content = request.form.get('review_content')
        rating = request.form.get('rating')
        photo = request.files.get('photo')

        # 必須フィールドチェック
        if not all([user_id, spot_id, review_content, rating]):
            return {'success': False, 'error': '必須項目が不足しています'}

        # 重複チェック：既に口コミが存在する場合はエラー
        existing_review = self.review_repo.find_by_user_and_spot(user_id, spot_id)
        if existing_review:
            return {
                'success': False,
                'error': 'この施設には既に口コミを投稿済みです。1つの施設につき1つの口コミのみ投稿できます。'
            }

        # 画像のバリデーション
        if photo and photo.filename:
            validation_error = self.file_service.validate_image(photo)
            if validation_error:
                return {'success': False, 'error': validation_error}

        # 口コミ作成
        review_data = {
            'user_id': user_id,
            'spot_id': spot_id,
            'review_content': review_content,
            'rating': rating
        }
        review_id = self.review_repo.create(review_data)

        if not review_id:
            return {'success': False, 'error': '口コミの作成に失敗しました'}

        # 画像保存
        photo_filename = None
        if photo and photo.filename:
            try:
                photo_filename = self.file_service.save_review_photo(photo, review_id)
                self.review_repo.update_photo_filename(review_id, photo_filename)
            except Exception as e:
                print(f"画像保存エラー: {e}")
                # トランザクション処理不備
                # 画像保存失敗時に口コミをロールバックしていない
                # 本来はトランザクションを使って、画像保存失敗時は口コミも削除すべき
                # 画像保存失敗しても口コミは作成済みなので成功として返す

        return {
            'success': True,
            'review_id': review_id,
            'photo_filename': photo_filename,
            'message': '口コミを投稿しました'
        }

    def delete_review(self, review_id, user_id):
        """口コミを削除（権限チェック付き）"""
        # 口コミを取得
        review = self.review_repo.find_by_id(review_id)

        if not review:
            return {'success': False, 'error': '口コミが見つかりません'}

        try:
            requesting_user_id = int(user_id)
        except (TypeError, ValueError):
            return {'success': False, 'error': 'ユーザーIDが正しくありません'}

        if review['user_id'] != requesting_user_id:
            return {'success': False, 'error': '他のユーザーの口コミは削除できません'}

        # 画像ファイルの削除処理が抜けている（ディスク容量を圧迫）
        # 画像ファイルがあれば削除
        # if review.get('photo_filename'):
        #     self.file_service.delete_review_photo(review['photo_filename'])

        # 口コミ削除
        if self.review_repo.delete(review_id):
            return {
                'success': True,
                'message': '口コミを削除しました'
            }
        else:
            return {'success': False, 'error': '口コミの削除に失敗しました'}
