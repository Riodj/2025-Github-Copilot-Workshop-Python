# ポモドーロタイマー Webアプリケーション アーキテクチャ設計書

## 📋 概要

本ドキュメントは、FlaskとHTML/CSS/JavaScriptを使用したポモドーロタイマーWebアプリケーションのアーキテクチャ設計を定義します。

## 🎯 設計原則

- **テスタビリティ**: ユニットテストが容易な設計
- **保守性**: モジュール化された疎結合なアーキテクチャ
- **拡張性**: 機能追加に対応できる柔軟な構造
- **セキュリティ**: SQLインジェクション等の脆弱性対策
- **パフォーマンス**: 効率的なアルゴリズムとデータ構造

## 🏗️ アーキテクチャパターン

### 基本パターン
- **MVC (Model-View-Controller)**: 責務の分離
- **Repository Pattern**: データアクセス層の抽象化
- **Dependency Injection**: テスタビリティ向上
- **Service Layer**: ビジネスロジックの集約

### レイヤード アーキテクチャ
```
┌─────────────────────────────────────┐
│           Presentation Layer        │  ← HTML/CSS/JavaScript
├─────────────────────────────────────┤
│            Controller Layer         │  ← Flask Routes
├─────────────────────────────────────┤
│             Service Layer           │  ← Business Logic
├─────────────────────────────────────┤
│            Repository Layer         │  ← Data Access
├─────────────────────────────────────┤
│              Model Layer            │  ← Domain Models
└─────────────────────────────────────┘
```

## 📁 プロジェクト構造

```
pomodoro-timer/
├── app.py                           # Flaskメインアプリケーション
├── config.py                        # 設定ファイル
├── requirements.txt                 # 本番依存関係
├── requirements-test.txt            # テスト専用依存関係
├── architecture.md                  # このドキュメント
│
├── models/                          # ドメインモデル層
│   ├── __init__.py
│   ├── pomodoro.py                 # ポモドーロセッション管理
│   ├── statistics.py               # 統計データ管理
│   └── interfaces.py               # インターフェース定義
│
├── services/                        # ビジネスロジック層
│   ├── __init__.py
│   ├── timer_service.py            # タイマー制御ロジック
│   ├── stats_service.py            # 統計計算ロジック
│   └── notification_service.py     # 通知機能
│
├── repositories/                    # データアクセス層
│   ├── __init__.py
│   ├── session_repository.py       # セッションデータ永続化
│   └── stats_repository.py         # 統計データアクセス
│
├── routes/                          # コントローラー層
│   ├── __init__.py
│   ├── timer.py                    # タイマー関連API
│   └── stats.py                    # 統計関連API
│
├── static/                          # 静的リソース
│   ├── css/
│   │   └── style.css               # スタイルシート
│   ├── js/
│   │   ├── timer.js                # タイマー機能
│   │   └── stats.js                # 統計表示
│   └── images/
│
├── templates/                       # HTMLテンプレート
│   ├── base.html                   # ベーステンプレート
│   └── index.html                  # メインページ
│
└── tests/                           # テストディレクトリ
    ├── __init__.py
    ├── conftest.py                 # pytest設定
    ├── unit/                       # ユニットテスト
    │   ├── test_models.py
    │   ├── test_services.py
    │   └── test_repositories.py
    ├── integration/                # 統合テスト
    │   ├── test_api.py
    │   └── test_database.py
    └── fixtures/                   # テストデータ・モック
        ├── mock_repository.py
        ├── mock_time_provider.py
        └── sample_data.py
```

## 🔌 API設計

### RESTful エンドポイント

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/timer/status` | タイマー状態取得 |
| `POST` | `/api/timer/start` | タイマー開始 |
| `POST` | `/api/timer/pause` | タイマー一時停止 |
| `POST` | `/api/timer/reset` | タイマーリセット |
| `POST` | `/api/timer/complete` | セッション完了 |
| `GET` | `/api/stats/today` | 今日の統計取得 |
| `GET` | `/api/stats/weekly` | 週間統計取得 |

### レスポンス形式

```json
{
  "status": "success|error",
  "data": {
    // レスポンスデータ
  },
  "message": "エラーメッセージ（エラー時）"
}
```

## 📊 データモデル設計

### ドメインモデル

#### PomodoroSession
```python
@dataclass
class PomodoroSession:
    id: Optional[str]
    duration: int              # 設定時間（秒）
    remaining_time: int        # 残り時間（秒）
    is_running: bool           # 実行中フラグ
    is_work_session: bool      # 作業セッション/休憩セッション
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    is_completed: bool         # 完了フラグ
```

#### DailyStats
```python
@dataclass
class DailyStats:
    date: date
    completed_sessions: int    # 完了セッション数
    total_focus_time: int      # 総集中時間（分）
    work_sessions: int         # 作業セッション数
    break_sessions: int        # 休憩セッション数
```

### インターフェース定義

```python
class SessionRepositoryInterface(ABC):
    @abstractmethod
    def save_session(self, session: PomodoroSession) -> None: ...
    
    @abstractmethod
    def get_sessions_by_date(self, date: date) -> List[PomodoroSession]: ...

class TimeProviderInterface(ABC):
    @abstractmethod
    def now(self) -> datetime: ...
    
    @abstractmethod
    def timestamp(self) -> float: ...

class NotificationInterface(ABC):
    @abstractmethod
    def send_notification(self, message: str) -> None: ...
```

## 🎨 フロントエンド設計

### 技術スタック
- **Vanilla JavaScript**: フレームワークレス（軽量化）
- **CSS Grid/Flexbox**: レスポンシブレイアウト
- **Canvas API**: 円形プログレスバー描画
- **Web APIs**: Notification API, Audio API

### 状態管理
```javascript
class PomodoroTimer {
    constructor() {
        this.state = {
            timeRemaining: 25 * 60,     // 残り時間（秒）
            isRunning: false,           // 実行中フラグ
            isWorkSession: true,        // 作業/休憩フラグ
            completedToday: 0,          // 今日の完了数
            totalTimeToday: 0           // 今日の総時間（分）
        };
        this.updateInterval = null;
    }
}
```

### UIコンポーネント
- **CircularProgress**: 円形プログレスバー
- **TimerDisplay**: 時間表示（MM:SS形式）
- **ControlButtons**: 開始/リセットボタン
- **StatsPanel**: 統計表示パネル
- **NotificationHandler**: 通知制御

## 🔄 リアルタイム更新

### ポーリング方式
```javascript
// 1秒間隔でサーバー状態を同期
setInterval(async () => {
    if (timer.isRunning) {
        await timer.syncWithServer();
    }
}, 1000);
```

### 将来の拡張: WebSocket
```javascript
// リアルタイム通信（Phase 3実装予定）
const ws = new WebSocket('ws://localhost:5000/timer');
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    timer.updateState(data);
};
```

## 💾 データ永続化戦略

### 段階的実装

#### Phase 1: インメモリ
- セッションストレージ（開発初期）
- サーバー再起動でデータ消失

#### Phase 2: SQLite
- ローカルファイルベースDB
- 軽量で設定不要

#### Phase 3: PostgreSQL
- 本格運用時
- スケーラビリティ対応

### データベーススキーマ（Phase 2以降）

```sql
-- セッションテーブル
CREATE TABLE pomodoro_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    duration INTEGER NOT NULL,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    is_completed BOOLEAN DEFAULT FALSE,
    is_work_session BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 統計ビュー
CREATE VIEW daily_stats AS
SELECT 
    DATE(start_time) as date,
    COUNT(*) as total_sessions,
    SUM(CASE WHEN is_completed = 1 THEN 1 ELSE 0 END) as completed_sessions,
    SUM(CASE WHEN is_completed = 1 THEN duration ELSE 0 END) / 60 as total_focus_time
FROM pomodoro_sessions
GROUP BY DATE(start_time);
```

## 🧪 テスト戦略

### テストピラミッド

```
        E2E Tests
      ┌─────────────┐     ← Selenium/Playwright
     Integration Tests     ← Flask Test Client
   ┌───────────────────┐
        Unit Tests        ← pytest
 ┌─────────────────────────┐
```

### テストカバレッジ目標
- **Unit Tests**: 90%以上
- **Integration Tests**: 80%以上
- **E2E Tests**: 主要フロー

### モック戦略
```python
# 外部依存関係のモック化
@pytest.fixture
def mock_time_provider():
    return MockTimeProvider()

@pytest.fixture
def mock_session_repo():
    return MockSessionRepository()

@pytest.fixture
def timer_service(mock_session_repo, mock_time_provider):
    return TimerService(mock_session_repo, mock_time_provider)
```

## 🔧 設定管理

### 環境別設定
```python
class Config:
    # デフォルト設定
    WORK_DURATION = 25 * 60          # 作業時間（秒）
    SHORT_BREAK = 5 * 60             # 短い休憩（秒）
    LONG_BREAK = 15 * 60             # 長い休憩（秒）
    SESSIONS_UNTIL_LONG_BREAK = 4    # 長い休憩までのセッション数

class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

class TestingConfig(Config):
    TESTING = True
    WORK_DURATION = 5  # テスト用短縮時間

class ProductionConfig(Config):
    DEBUG = False
    # 本番環境用設定
```

## 🚀 実装フェーズ

### Phase 1: 基本機能（MVP）
**目標**: 基本的なポモドーロタイマー機能
- [x] Flaskアプリケーション setup
- [ ] 基本UI（静的HTML/CSS）
- [ ] タイマー機能（JavaScript）
- [ ] 基本API（開始/停止/リセット）
- [ ] インメモリデータ管理

**期間**: 1-2週間

### Phase 2: 高度な機能
**目標**: 統計機能とデータ永続化
- [ ] 統計機能（日次・週次）
- [ ] SQLiteデータベース統合
- [ ] UI/UXの改善
- [ ] レスポンシブ対応
- [ ] 包括的なテスト

**期間**: 2-3週間

### Phase 3: 追加機能
**目標**: エンタープライズ機能
- [ ] 音声・ブラウザ通知
- [ ] カスタマイズ設定
- [ ] 進捗グラフ・チャート
- [ ] データエクスポート機能
- [ ] WebSocket リアルタイム通信
- [ ] PostgreSQL対応

**期間**: 3-4週間

## 🔒 セキュリティ考慮事項

### 実装必須事項
- **SQLインジェクション対策**: パラメータ化クエリ使用
- **XSS対策**: HTMLエスケープ処理
- **CSRF対策**: Flask-WTF使用
- **入力値検証**: 型チェック・バリデーション
- **エラーハンドリング**: 機密情報の漏洩防止

### セキュリティチェックリスト
- [ ] 全てのユーザー入力をサニタイズ
- [ ] SQLクエリはパラメータ化
- [ ] HTTPSの強制（本番環境）
- [ ] セッション管理の適切な実装
- [ ] エラーメッセージの適切な制御

## 📈 パフォーマンス最適化

### フロントエンド
- CSS/JavaScript minification
- 画像最適化
- ブラウザキャッシュ活用
- 非同期処理によるUIブロック防止

### バックエンド
- データベースインデックス最適化
- クエリ最適化
- キャッシュ戦略（Redis等）
- ページネーション実装

## 🔍 監視・ログ

### ログ戦略
```python
import logging

# アプリケーションログ
app.logger.info("タイマー開始: user_id=%s, duration=%d", user_id, duration)

# エラーログ
app.logger.error("データベースエラー: %s", str(e), exc_info=True)

# パフォーマンスログ
app.logger.debug("API応答時間: %fms", response_time)
```

### メトリクス収集
- API応答時間
- エラー率
- ユーザーセッション数
- データベース接続プール状況

## 📚 技術ドキュメント

### 開発者向けドキュメント
- API仕様書（OpenAPI/Swagger）
- データベーススキーマ定義
- 開発環境セットアップガイド
- テスト実行手順

### 運用ドキュメント
- デプロイ手順
- 監視・アラート設定
- バックアップ・復旧手順
- トラブルシューティングガイド

---

## 📝 変更履歴

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-08-27 | 初版作成 |

---

**Last Updated**: 2025年8月27日  
**Document Owner**: Development Team
