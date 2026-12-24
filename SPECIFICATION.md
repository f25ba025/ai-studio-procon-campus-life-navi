# キャンパスライフNAVI - 詳細仕様書

## 📋 システム概要

### アプリケーションの目的
- 架空の学校「ドット情報専門学校」の、校内の施設と年間行事を案内するWebアプリケーション
- ユーザーが施設に口コミを投稿できるプラットフォーム
- 学生向けWeb開発学習教材

### 技術スタック
- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **API**: REST API
- **アーキテクチャ**: 3層アーキテクチャ (Controller/Service/Repository)

## 🏗️ システム構成

### ファイル構成
```
ai-studio-campus-life-navi/
├── app/                      # 3層アーキテクチャ版（現行）
│   ├── app.py               # メインアプリケーション
│   ├── config.py            # 設定ファイル
│   ├── controllers/         # Controller層
│   │   ├── spot_controller.py
│   │   ├── review_controller.py
│   │   └── user_controller.py
│   ├── services/            # Service層（ビジネスロジック）
│   │   ├── spot_service.py
│   │   ├── review_service.py
│   │   ├── user_service.py
│   │   └── file_service.py
│   ├── repositories/        # Repository層（データアクセス）
│   │   ├── database.py
│   │   ├── spot_repository.py
│   │   ├── review_repository.py
│   │   └── user_repository.py
│   └── models/              # Model層（未使用）
├── database/                # データベース関連
│   ├── schema.sql          # スキーマ定義
│   ├── add_campus_spots.py
│   ├── add_sample_users.py
│   └── add_sample_reviews.py
├── frontend/                # フロントエンド
│   ├── index.html          # トップページ
│   ├── spots.html          # 施設一覧
│   ├── spot-detail.html    # 施設詳細
│   ├── credits.html        # クレジット
│   ├── styles.css          # スタイルシート
│   ├── api-client.js       # API通信クラス
│   ├── spots.js            # 一覧画面ロジック
│   ├── spot-detail.js      # 詳細画面ロジック
│   └── assets/             # 画像等の静的ファイル
│       └── images/
│           ├── spots/      # 施設画像
│           ├── reviews/    # 口コミ画像（ユーザー投稿）
│           └── placeholders/
└── campus_life_navi.db        # SQLiteデータベース
```

### アーキテクチャ
**3層アーキテクチャ**:
- **Controller層**: HTTPリクエスト/レスポンス処理、ルーティング
- **Service層**: ビジネスロジック、バリデーション
- **Repository層**: データベースアクセス、SQL実行

**起動方法**:
```bash
cd app
python3 app.py
```

## 🗄️ データベース仕様

### テーブル構成

#### 1. users テーブル（ユーザーマスター）
| カラム名 | 型 | 制約 | 説明 |
|---------|-----|------|------|
| user_id | INTEGER | PRIMARY KEY | ユーザーID（自動採番） |
| password | TEXT | NOT NULL | パスワード（平文保存・学習用） |
| name | TEXT | NOT NULL | ユーザー名 |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

**サンプルデータ**: 4ユーザー
- user_id: 1, name: テストユーザー, password: test123
- user_id: 2, name: 在校生A, password: password123
- user_id: 3, name: 在校生B, password: password456
- user_id: 4, name: 卒業生C, password: password789

#### 2. campus_spots テーブル（施設マスター）
| カラム名 | 型 | 制約 | 説明 |
|---------|-----|------|------|
| spot_id | INTEGER | PRIMARY KEY | 施設ID（自動採番） |
| spot_name | TEXT | NOT NULL | 施設名 |
| address | TEXT | | 場所 |
| access | TEXT | | 行き方 |
| business_hours | TEXT | | 利用時間 |
| fee | TEXT | | 利用条件 |
| map_url | TEXT | | 案内ページへのリンク |
| description | TEXT | | 説明文 |
| avg_rating | REAL | DEFAULT 0 | 平均評価（自動計算） |
| review_count | INTEGER | DEFAULT 0 | 口コミ数（自動計算） |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

**サンプルデータ**: 21施設
- 図書室、学生食堂、中庭、ラーニングコモンズ、キャリアセンター
- メディアスタジオ、グラウンド、自習室、学生課（総合受付）、ネットワーク実習室
- PC実習室、電子工作ラボ、購買部
- 体育館、学生ホール、カフェテラス
- その他5ヶ所

#### 3. reviews テーブル（口コミデータ）
| カラム名 | 型 | 制約 | 説明 |
|---------|-----|------|------|
| review_id | INTEGER | PRIMARY KEY | 口コミID（自動採番） |
| user_id | INTEGER | NOT NULL, FK | ユーザーID |
| spot_id | INTEGER | NOT NULL, FK | 施設ID |
| review_content | TEXT | NOT NULL | 口コミ内容 |
| rating | INTEGER | NOT NULL | 評価（1-5） |
| photo_filename | TEXT | | 画像ファイル名 |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

**制約**:
- UNIQUE(user_id, spot_id): 1ユーザー1施設につき1口コミのみ
- FOREIGN KEY (user_id) REFERENCES users(user_id)
- FOREIGN KEY (spot_id) REFERENCES campus_spots(spot_id)

#### 4. events テーブル（行事情報）
| カラム名 | 型 | 制約 | 説明 |
|---------|-----|------|------|
| event_id | INTEGER | PRIMARY KEY | 行事ID（自動採番） |
| event_name | TEXT | NOT NULL | 行事名 |
| event_date | TEXT | NOT NULL | 開催日（YYYY-MM-DD形式） |
| location | TEXT | | 開催場所 |
| area | TEXT | | 棟（bldg1, bldg2等） |
| category | TEXT | | カテゴリー（式典、スポーツ等） |
| description | TEXT | | 行事説明 |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 作成日時 |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 更新日時 |

**サンプルデータ**: 20件
- 冬期集中講座（1月）
- スポーツフェスティバル（8月）
- 資格試験対策講座（8月）
- 夏の食堂フェア（7月）
- 入学式（4月）、学園祭（10月）
- その他各月行事

### データベーストリガー

自動的に平均評価と口コミ数を更新するトリガーが設定されています。

#### 1. update_spot_rating_after_insert
口コミ追加時に施設の平均評価と口コミ数を更新

#### 2. update_spot_rating_after_delete
口コミ削除時に施設の平均評価と口コミ数を更新

#### 3. update_spot_rating_after_update
口コミ更新時に施設の平均評価を更新

### ERD（Entity Relationship Diagram）
```
users (1) ────< reviews >──── (1) campus_spots
  │               │                    │
  │               │                    │
  ├─ user_id (PK) ├─ review_id (PK)    ├─ spot_id (PK)
  ├─ password     ├─ user_id (FK)      ├─ spot_name
  ├─ name         ├─ spot_id (FK)      ├─ address
  ├─ created_at   ├─ review_content    ├─ access
  └─ updated_at   ├─ rating            ├─ business_hours
                  ├─ photo_filename    ├─ fee
                  ├─ created_at        ├─ map_url
                  └─ updated_at        ├─ description
                                       ├─ avg_rating ⭐
                                       ├─ review_count ⭐
                                       ├─ created_at
                                       └─ updated_at

⭐ = トリガーで自動更新される値
```

## 🔌 API仕様

### ベースURL
```
http://127.0.0.1:3001/api
```

### エンドポイント一覧

#### 施設関連

##### GET /api/spots
施設一覧を取得

**レスポンス例**:
```json
[
  {
    "spot_id": 1,
    "spot_name": "図書室",
    "address": "3号館 2階",
    "access": "正面玄関から3号館の階段で2階へ",
    "business_hours": "9:00-19:00（土曜は17:00まで）",
    "fee": "在校生は無料（学生証が必要）",
    "map_url": "spots.html",
    "description": "専門書と資格試験の問題集がそろう図書室...",
    "avg_rating": 4.5,
    "review_count": 3
  }
]
```

##### GET /api/spots/{spot_id}
特定の施設を取得

**パラメータ**:
- `spot_id`: 施設ID（整数）

**レスポンス**: 施設オブジェクト（上記と同じ形式）

#### 口コミ関連

##### GET /api/reviews/{spot_id}
特定施設の口コミ一覧を取得

**パラメータ**:
- `spot_id`: 施設ID（整数）

**レスポンス例**:
```json
[
  {
    "review_id": 1,
    "user_id": 1,
    "user_name": "テストユーザー",
    "spot_id": 1,
    "review_content": "静かで集中できる図書室でした！",
    "rating": 5,
    "photo_filename": "review_1.jpg",
    "created_at": "2024-10-01 10:30:00"
  }
]
```

##### POST /api/reviews
口コミを投稿

**リクエスト形式**:
- Content-Type: `application/json` または `multipart/form-data`

**パラメータ（JSON）**:
```json
{
  "user_id": 1,
  "spot_id": 1,
  "review_content": "とても良かったです",
  "rating": 5
}
```

**パラメータ（FormData）**:
- `user_id`: ユーザーID
- `spot_id`: 施設ID
- `review_content`: 口コミ内容
- `rating`: 評価（1-5）
- `photo`: 画像ファイル（任意）

**レスポンス例**:
```json
{
  "success": true,
  "review_id": 42,
  "photo_filename": "review_42.jpg",
  "message": "口コミを投稿しました"
}
```

**エラーレスポンス例**:
```json
{
  "success": false,
  "error": "この施設には既に口コミを投稿済みです。1つの施設につき1つの口コミのみ投稿できます。"
}
```

##### DELETE /api/reviews/{review_id}
口コミを削除

**パラメータ**:
- `review_id`: 口コミID（URL）
- `user_id`: ユーザーID（リクエストボディ）

**リクエスト例**:
```json
{
  "user_id": 1
}
```

**レスポンス例**:
```json
{
  "success": true,
  "message": "口コミを削除しました"
}
```

**エラーレスポンス例**:
```json
{
  "success": false,
  "error": "他のユーザーの口コミは削除できません"
}
```

#### 認証関連

##### POST /api/auth
ユーザー認証

**リクエスト**:
```json
{
  "user_id": "1",
  "password": "test123"
}
```

**レスポンス（成功）**:
```json
{
  "success": true,
  "user": {
    "user_id": 1,
    "name": "テストユーザー"
  }
}
```

**レスポンス（失敗）**:
```json
{
  "success": false,
  "message": "ユーザーIDまたはパスワードが正しくありません"
}
```

##### POST /api/users
ユーザー登録

**リクエスト**:
```json
{
  "password": "newpass123",
  "name": "新規ユーザー"
}
```

**レスポンス**:
```json
{
  "success": true,
  "user_id": 5,
  "message": "ユーザー登録が完了しました"
}
```

#### 行事関連

##### GET /api/events
行事一覧を取得

**クエリパラメータ（任意）**:
- `month`: 月でフィルター（1〜12）
- `area`: 棟でフィルター（bldg1, bldg2等）

**レスポンス例**:
```json
[
  {
    "event_id": 1,
    "event_name": "入学式",
    "event_date": "2026-04-05",
    "location": "1号館 大講義室",
    "area": "bldg1",
    "category": "式典",
    "description": "新入生を迎える式典。式のあとにクラスごとの顔合わせがあります。",
    "created_at": "2025-01-01 00:00:00",
    "updated_at": "2025-01-01 00:00:00"
  }
]
```

##### GET /api/events?month=8
8月の行事を取得

**レスポンス**: 行事配列（上記と同形式）

##### GET /api/events?area=bldg1
1号館の行事を取得

**レスポンス**: 行事配列（上記と同形式）

##### GET /api/events/search?q={keyword}
行事を検索

**クエリパラメータ**:
- `q`: 検索キーワード（行事名、場所、説明から検索）

**レスポンス**: 行事配列（上記と同形式）

#### 静的ファイル配信

##### GET /
トップページ (`frontend/index.html`) を返す

##### GET /{filename}
`frontend/` ディレクトリ内の静的ファイルを配信

## 🎨 フロントエンド仕様

### ページ構成

#### 1. index.html（トップページ）
- アプリケーション紹介
- 主要施設の紹介
- 施設一覧へのリンク

#### 2. spots.html（施設一覧）
- 全施設のカード表示
- 平均評価・口コミ数の表示
- 詳細ページへのリンク

#### 3. spot-detail.html（施設詳細）
- 施設の詳細情報
- 口コミ一覧表示
- 口コミ投稿フォーム（ログイン時）
- 口コミ削除ボタン（自分の投稿のみ）
- 画像クリックで拡大表示モーダル

#### 4. events.html（行事一覧）
- 行事カード一覧表示
- 月別フィルター（1月〜12月）
- 棟別フィルター（1号館、2号館、3号館など）
- キーワード検索機能
- 日付表示（月/日）

#### 5. credits.html（クレジット）
- 画像の出典情報

### JavaScript構成

#### api-client.js
APIクライアントクラス

**主要メソッド**:
- `getCampusSpots()`: 施設一覧取得
- `getCampusSpot(spotId)`: 施設詳細取得
- `searchCampusSpots(keyword)`: 施設検索
- `getReviews(spotId)`: 口コミ一覧取得
- `postReview(userId, spotId, reviewContent, rating)`: 口コミ投稿
- `deleteReview(reviewId, userId)`: 口コミ削除
- `authenticateUser(userId, password)`: ユーザー認証
- `registerUser(password, name)`: ユーザー登録
- `getEvents()`: 行事一覧取得
- `getEventsByMonth(month)`: 月別行事取得
- `getEventsByArea(area)`: 棟別行事取得
- `searchEvents(keyword)`: 行事検索

#### spots.js
施設一覧画面のロジック

**主要機能**:
- 施設データの読み込みと表示
- 星評価の視覚的表示

#### spot-detail.js
施設詳細画面のロジック

**グローバル変数**:
- `isLoggedIn`: ログイン状態（boolean）
- `currentUser`: 現在のユーザー情報（object）
- `currentRating`: 現在選択中の評価
- `currentSpotId`: 現在表示中の施設ID

**主要関数**:
- `loadUserFromStorage()`: LocalStorageからユーザー情報を復元
- `loadSpotDetails()`: 施設詳細を取得・表示
- `loadReviews()`: 口コミ一覧を取得・表示
- `handleLogin()`: ログイン処理
- `setRating(rating)`: 星評価を設定
- `submitReview(event)`: 口コミ投稿処理
- `deleteReview(reviewId)`: 口コミ削除処理
- `showImageModal(imageSrc)`: 画像拡大モーダル表示
- `closeImageModal()`: モーダルを閉じる

#### events.js
行事一覧画面のロジック

**グローバル変数**:
- `allEvents`: 全行事データ（配列）
- `currentFilter`: 現在適用中のフィルター（object）

**主要関数**:
- `loadEventsFromDatabase()`: 行事データの読み込み
- `displayEvents(events)`: 行事一覧の表示
- `filterByMonth(month, clickedButton)`: 月別フィルタリング
- `filterByArea(area, clickedButton)`: 棟別フィルタリング
- `searchEvents()`: キーワード検索
- `clearSearch()`: 検索クリア

### スタイリング

#### styles.css
- レスポンシブデザイン（モバイル対応）
- 星評価の視覚的表示
- カードレイアウト
- モーダルダイアログ
- フォームスタイリング

## ⚙️ 主要機能詳細

### 1. 認証機能

**実装場所**:
- Backend: `app/services/user_service.py`
- Frontend: `frontend/spot-detail.js` L144-176

**フロー**:
1. ユーザーがユーザーIDとパスワードを入力
2. `/api/auth` にPOSTリクエスト
3. バックエンドでユーザー認証
4. 成功時、ユーザー情報をLocalStorageに保存
5. `isLoggedIn = true`, `currentUser` に情報を格納

**ログイン状態の保持**:
- LocalStorage キー: `'currentUser'`
- ページリロード時に `loadUserFromStorage()` で復元

**テストアカウント**:
```
ユーザーID: 1
パスワード: test123
名前: テストユーザー
```

### 2. 口コミ投稿機能

**実装場所**:
- Backend: `app/services/review_service.py`
- Frontend: `frontend/spot-detail.js` L194-263

**バリデーション**:
1. ログイン必須チェック
2. 評価（1-5）必須チェック
3. 口コミ内容の空欄チェック
4. 既存口コミの重複チェック（1ユーザー1施設1口コミ）
5. 画像形式・サイズチェック（任意）

**画像アップロード**:
- 対応形式: JPEG, PNG, GIF
- 最大サイズ: 5MB
- 保存先: `frontend/assets/images/reviews/`
- ファイル名: `review_{review_id}.{拡張子}`

**処理フロー**:
1. フロントエンドでバリデーション
2. 画像がある場合は FormData、ない場合は JSON で送信
3. バックエンドで重複チェック
4. 口コミ作成
5. 画像保存（ある場合）
6. トリガーで平均評価・口コミ数を自動更新
7. フロントエンドで一覧を再読み込み

### 3. 口コミ削除機能

**実装場所**:
- Backend: `app/services/review_service.py` L86-109
- Frontend: `frontend/spot-detail.js` L266-292

**権限制御**:
- 自分が投稿した口コミのみ削除可能
- `review.user_id === currentUser.user_id` でチェック
- バックエンドでも二重チェック

**削除ボタンの表示条件**:
```javascript
const deleteButtonHtml = (currentUser && Number(review.user_id) === Number(currentUser.user_id))
    ? `<button onclick="deleteReview(${review.review_id})">削除</button>`
    : '';
```

**処理フロー**:
1. 削除ボタンクリック
2. 確認ダイアログ表示
3. `/api/reviews/{review_id}` に DELETE リクエスト
4. バックエンドで権限チェック
5. 画像ファイル削除（存在する場合）
6. 口コミ削除
7. トリガーで平均評価・口コミ数を自動更新
8. フロントエンドで一覧を再読み込み

### 4. 口コミ重複制限機能

**実装方針**:
- データベースレベル: UNIQUE(user_id, spot_id) 制約
- サービスレベル: `find_by_user_and_spot()` でチェック
- フロントエンドレベル: 既存口コミの有無を確認

**実装場所**:
- Database: `campus_life_navi.db` reviews テーブル
- Backend: `app/services/review_service.py` L26-35, L62-68
- Backend: `app/repositories/review_repository.py` L113-131
- Frontend: `frontend/spot-detail.js` L217-227

**エラーメッセージ**:
```
この施設には既に口コミを投稿済みです。1つの施設につき1つの口コミのみ投稿できます。
```

### 5. 画像表示・拡大機能

**実装場所**:
- Frontend: `frontend/spot-detail.js` L107-113, L294-333

**表示仕様**:
- サムネイル: 最大250px
- クリックで拡大モーダル表示
- モーダル内: 最大90%サイズ
- 背景クリックまたはESCキーで閉じる

**モーダル実装**:
```javascript
function showImageModal(imageSrc) {
    // モーダルHTMLを動的生成
    // position: fixed で全画面表示
    // background: rgba(0, 0, 0, 0.9) で半透明背景
}

function closeImageModal() {
    // モーダル要素を削除
}

// ESCキーで閉じる
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeImageModal();
    }
});
```

### 6. 平均評価・口コミ数の自動更新

**実装方式**: データベーストリガー

**更新タイミング**:
- 口コミ追加時（INSERT）
- 口コミ削除時（DELETE）
- 口コミ更新時（UPDATE）

**計算ロジック**:
```sql
-- 平均評価
avg_rating = AVG(rating) FROM reviews WHERE spot_id = {spot_id}

-- 口コミ数
review_count = COUNT(*) FROM reviews WHERE spot_id = {spot_id}
```

**表示形式**:
- フロントエンド: `toFixed(1)` で小数点第1位まで表示
- 例: 4.25 → "4.3"

## 🔧 設定・環境

### サーバー設定

**app/config.py**:
```python
class Config:
    # プロジェクトルートの絶対パス
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # データベース
    DB_NAME = os.path.join(PROJECT_ROOT, 'campus_life_navi.db')

    # ファイルアップロード
    UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'frontend', 'assets', 'images', 'reviews')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

    # フロントエンド
    FRONTEND_DIR = os.path.join(PROJECT_ROOT, 'frontend')
```

**サーバー起動設定**:
- ポート: 3001
- ホスト: 127.0.0.1
- デバッグモード: True（学習用）
- CORS: 全オリジン許可（学習用）

### データベース設定

**ファイル**: `campus_life_navi.db`
**場所**: プロジェクトルート
**文字エンコーディング**: UTF-8
**接続設定**: `repositories/database.py`

```python
def get_db():
    conn = sqlite3.connect(Config.DB_NAME)
    conn.row_factory = sqlite3.Row  # 辞書形式でアクセス可能
    return conn
```

## 🚀 セットアップ手順

### 1. 依存関係のインストール
```bash
pip install flask flask-cors
```

### 2. データベース初期化
```bash
# 初期化スクリプトを使用（推奨）
python3 database/init_db.py

# サンプルデータ投入
python3 database/add_campus_spots.py
python3 database/add_sample_users.py
python3 database/add_sample_reviews.py
python3 database/add_sample_events.py
```

### 3. サーバー起動
```bash
cd app
python3 app.py
```

### 4. アクセス
ブラウザで http://127.0.0.1:3001 を開く

## 🐛 デバッグ・トラブルシューティング

### よくあるエラー

#### 1. データベースファイル未作成
```
sqlite3.OperationalError: no such table: users
```
**対処法**: スキーマファイルを実行してテーブル作成
```bash
sqlite3 campus_life_navi.db < database/schema.sql
```

#### 2. ポート競合
```
OSError: [Errno 48] Address already in use
```
**対処法**: 既存のプロセスを終了
```bash
lsof -ti:3001 | xargs kill -9
```

#### 3. モジュール未インストール
```
ModuleNotFoundError: No module named 'flask'
```
**対処法**:
```bash
pip install flask flask-cors
```

#### 4. トリガーが動作しない
**症状**: 口コミ追加・削除後も平均評価が更新されない
**対処法**: トリガーを再作成
```bash
sqlite3 campus_life_navi.db "SELECT name FROM sqlite_master WHERE type='trigger';"
# トリガーが表示されない場合は再作成が必要
```

#### 5. 画像が表示されない
**対処法**:
- 画像ファイルのパスを確認
- `frontend/assets/images/spots/` に画像が存在するか確認
- `frontend/assets/images/placeholders/no-image.png` が存在するか確認

### 確認コマンド

**データベース内容確認**:
```bash
sqlite3 campus_life_navi.db
.tables
SELECT * FROM users;
SELECT * FROM campus_spots LIMIT 5;
SELECT COUNT(*) FROM reviews;
SELECT spot_name, avg_rating, review_count FROM campus_spots;
```

**トリガー確認**:
```bash
sqlite3 campus_life_navi.db "SELECT name FROM sqlite_master WHERE type='trigger';"
```

**サーバーログ確認**: デバッグモードで詳細ログが表示されます

## 📚 バリデーション仕様

### フロントエンドバリデーション

**口コミ投稿時**:
1. ログイン状態チェック
2. 評価が0でないことをチェック
3. 口コミ内容が空でないことをチェック
4. 既存口コミの重複チェック

**ログイン時**:
1. ユーザーIDの入力チェック
2. パスワードの入力チェック

### バックエンドバリデーション

**口コミ投稿時** (`review_service.py`):
1. 必須フィールドチェック（user_id, spot_id, review_content, rating）
2. 重複チェック（同一ユーザー・同一施設）
3. 画像ファイルのバリデーション（形式・サイズ）

**口コミ削除時** (`review_service.py`):
1. 口コミの存在チェック
2. 権限チェック（投稿者本人のみ削除可能）

**ユーザー認証時** (`user_service.py`):
1. ユーザーIDの存在チェック
2. パスワードの一致チェック

### 画像ファイルバリデーション

**許可される形式**: PNG, JPG, JPEG, GIF
**最大サイズ**: 5MB

**バリデーション実装** (`file_service.py`):
```python
def validate_image(self, file):
    if not file or not file.filename:
        return None

    # 拡張子チェック
    ext = file.filename.rsplit('.', 1)[1].lower()
    if ext not in Config.ALLOWED_EXTENSIONS:
        return '画像ファイルはPNG、JPG、GIF形式のみ対応しています'

    # ファイルサイズチェック（5MB）
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    if size > Config.MAX_CONTENT_LENGTH:
        return 'ファイルサイズは5MB以下にしてください'

    return None
```

## 📊 データ仕様

### 施設データ（21ヶ所）

| spot_id | 施設 | 場所 |
|---------|------|------|
| 1 | 図書室 | 3号館 2階 |
| 2 | 学生食堂 | 5号館 1階 |
| 3 | 中庭 | キャンパス中央（屋外） |
| 4 | ラーニングコモンズ | 3号館 1階 |
| 5 | キャリアセンター | 4号館 1階 |
| 6 | メディアスタジオ | 4号館 3階 |
| 7 | グラウンド | キャンパス東側（屋外） |
| 8 | 自習室 | 2号館 1階 |
| 9 | 学生課（総合受付） | 1号館 1階 |
| 10 | ネットワーク実習室 | 2号館 3階 |
| 11 | PC実習室 | 2号館 2階 |
| 12 | 電子工作ラボ | 2号館 4階 |
| 13 | 購買部 | 5号館 2階 |
| 14 | 体育館 | キャンパス北側（別棟） |
| 15 | 学生ホール | 学生ホール棟 1階 |
| 16 | カフェテラス | 学生ホール棟 2階 |
| 17 | 駐輪場 | 正門横（屋外） |
| 18 | 保健室 | 1号館 1階 |
| 19 | テニスコート | キャンパス東側（屋外） |
| 20 | 展望ラウンジ | 4号館 6階 |
| 21 | 屋上庭園 | 学生ホール棟 屋上 |

### サンプルユーザー（4名）

| user_id | name | password |
|---------|------|----------|
| 1 | テストユーザー | test123 |
| 2 | 在校生A | password123 |
| 3 | 在校生B | password456 |
| 4 | 卒業生C | password789 |

### サンプル口コミ

各施設に0〜4件の口コミが投稿されています。
詳細は `database/add_sample_reviews.py` を参照。

## 📝 学習用途について

このアプリケーションは学生向けのWeb開発学習教材として設計されています。

### 学習目標

1. **Web開発の基礎理解**
   - HTML/CSS/JavaScriptの連携
   - REST APIの概念と実装
   - データベース操作（CRUD）
   - 3層アーキテクチャの理解

2. **デバッグスキルの向上**
   - ブラウザ開発者ツールの使用
   - エラーログの読み方
   - 問題の切り分け方法

3. **セキュリティ意識の向上**
   - 入力値検証の重要性
   - パスワード管理のベストプラクティス
   - ファイルアップロードのセキュリティ

### 仕込み可能なバグの例

#### 簡単（10個程度）
1. 星評価が0のまま投稿できる
2. 口コミ内容が空でも投稿できる
3. 画像拡大モーダルが閉じない
4. 平均評価の表示桁数が多すぎる
5. 削除ボタンの表示条件ミス
6. ログアウト後も口コミ投稿できる
7. 存在しない施設IDでエラーが出ない
8. 画像ファイルサイズチェック漏れ
9. 口コミ削除後に一覧が更新されない
10. エラーメッセージが表示されない

#### 中級（5個程度）
1. 同じ施設に複数口コミ投稿できる（UNIQUE制約削除）
2. トリガーが動作せず平均評価が更新されない
3. 他人の口コミを削除できる（権限チェック不備）
4. SQLインジェクション脆弱性
5. XSS脆弱性（口コミ内容のエスケープ漏れ）

#### 上級（5個程度）
1. セッション管理の不備
2. ファイルアップロードの脆弱性（任意ファイル実行）
3. CSRF脆弱性
4. データベーストランザクション処理の不備
5. 競合状態（レースコンディション）

### セキュリティ上の注意（意図的な簡略化）

このアプリケーションは学習目的のため、以下のセキュリティ対策を意図的に簡略化しています：

1. **パスワード平文保存**: 本番環境ではハッシュ化必須
2. **CORS設定が緩い**: `*` で全許可
3. **セッション管理なし**: LocalStorageのみ
4. **入力値検証が簡易的**: より厳密な検証が必要

## 🤝 貢献

このプロジェクトは教育目的で作成されています。改善提案やバグ報告は歓迎します。

## 📄 ライセンス

MIT License

---

**最終更新日**: 2024年10月3日
**バージョン**: 1.0
**対象**: 学生向けWeb開発学習教材
