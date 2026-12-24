# Python 3.11をベースイメージとして使用
# なぜ mirror.gcr.io から取るか: Docker Hub はログインしないと、同じ IP アドレスから6時間に100回までしか取得できない。
# 学校では全員が同じ IP アドレスになることがあるので、Google の Docker Hub ミラーから取る。
# @sha256 で中身を固定しているので、どこから取っても Docker Hub の python:3.11-slim と同じイメージになる。
# ミラーから取れないときは、FROM python:3.11-slim@sha256:（同じ値）に戻す。
FROM mirror.gcr.io/library/python:3.11-slim@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

# 作業ディレクトリを設定
WORKDIR /app

# 必要なシステムパッケージをインストール（Playwright用の依存関係を追加）
RUN apt-get update && apt-get install -y \
    sqlite3 \
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libwayland-client0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# requirements.txtをコピーして依存関係をインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Playwrightのブラウザをインストール
RUN playwright install chromium

# アプリケーションのソースコードをコピー
COPY app/ ./app/
COPY database/ ./database/
COPY frontend/ ./frontend/

# テストスクリプトをコピー
COPY tests/ ./tests/

# データベース初期化スクリプトをコピー
COPY database/init_db.py ./
COPY database/add_campus_spots.py ./database/
COPY database/add_sample_users.py ./database/
COPY database/add_sample_reviews.py ./database/

# 起動スクリプトをコピー
COPY docker-entrypoint.sh .
RUN chmod +x docker-entrypoint.sh

# ポート3001を公開
EXPOSE 3001

# 起動スクリプトを実行
ENTRYPOINT ["./docker-entrypoint.sh"]
