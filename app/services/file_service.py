"""
ファイルアップロード処理
"""
import os
from config import Config

class FileService:
    """ファイルアップロードに関するビジネスロジック"""

    # 許可する画像形式のマジックナンバー（ファイル先頭の固有バイト列）
    IMAGE_SIGNATURES = (
        b'\xff\xd8\xff',        # JPEG
        b'\x89PNG\r\n\x1a\n',  # PNG
        b'GIF87a',              # GIF
        b'GIF89a',              # GIF
    )

    def validate_image(self, file):
        """画像ファイルのバリデーション"""
        if not file or not file.filename:
            return None

        # 拡張子チェック
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in Config.ALLOWED_EXTENSIONS:
            return 'jpg, jpeg, png, gifのみ対応しています'

        # ファイルサイズチェック
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        if file_size > Config.MAX_CONTENT_LENGTH:
            return '画像ファイルは5MB以下にしてください'

        # 拡張子の偽装対策として、ファイルの中身が画像かどうかを先頭バイトで確認
        header = file.read(max(len(signature) for signature in self.IMAGE_SIGNATURES))
        file.seek(0)  # 保存時に先頭から書き込めるよう戻す
        if not header.startswith(self.IMAGE_SIGNATURES):
            return '画像ファイルではありません。jpg, jpeg, png, gifの画像を選択してください'

        return None

    def save_review_photo(self, file, review_id):
        """口コミ写真を保存"""
        file_ext = os.path.splitext(file.filename)[1].lower()
        filename = f'review_{review_id}{file_ext}'

        # 保存先ディレクトリの確認（存在しなければ作成）
        upload_dir = Config.UPLOAD_FOLDER
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir, exist_ok=True)

        # ファイル保存
        file_path = os.path.join(upload_dir, filename)
        try:
            file.save(file_path)
        except Exception:
            # 書き込み途中で失敗した場合に、不完全なファイルを残さない
            self.delete_review_photo(filename)
            raise

        return filename

    def delete_review_photo(self, filename):
        """口コミ写真を削除"""
        if not filename:
            return True

        file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                return True
            except Exception as e:
                print(f"ファイル削除エラー: {e}")
                return False

        return True
