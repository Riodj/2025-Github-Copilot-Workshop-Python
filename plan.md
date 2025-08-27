# 🚀 ポモドーロタイマー 段階的実装計画

このドキュメントは、ポモドーロタイマーアプリケーションを効率的に実装するための詳細な段階別実装計画です。

## 📊 実装戦略の概要

### 🎯 **基本方針**
- **アジャイル開発**: 短いイテレーションで動作する機能を段階的に構築
- **MVP優先**: 最小機能で動作するアプリケーションを最初に完成
- **テスト駆動**: 各段階でテストを含める
- **ユーザーフィードバック**: 各段階で実際に使用可能な状態を維持

### 🔄 **イテレーション戦略**
- **Sprint 1**: 動作するタイマー（1-2日）
- **Sprint 2**: APIとデータ管理（1-2日）
- **Sprint 3**: UI改善と統計（2-3日）
- **Sprint 4**: 高度な機能（2-3日）

---

## 🎯 **Sprint 1: 基本タイマー機能（1-2日）**

### 🎪 **目標**: 「動作するポモドーロタイマー」
最低限の機能で、実際に25分間のタイマーが動作する状態を作る。

#### 📝 **実装項目**

##### **1.1 プロジェクト基盤設定** ⏱️ *30分*
- [ ] `requirements.txt` 作成（Flask, pytest等）
- [ ] フォルダ構造作成（models/, services/, templates/, static/）
- [ ] `.gitignore` 設定
- [ ] 基本設定ファイル

##### **1.2 最小Flask アプリケーション** ⏱️ *45分*
```python
# app.py - 最小構成
from flask import Flask, render_template, jsonify
import time

app = Flask(__name__)

# インメモリタイマー状態
timer_state = {
    'is_running': False,
    'remaining_time': 25 * 60,  # 25分
    'start_time': None
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/timer/status')
def get_status():
    return jsonify(timer_state)

@app.route('/api/timer/start', methods=['POST'])
def start_timer():
    timer_state['is_running'] = True
    timer_state['start_time'] = time.time()
    return jsonify({'status': 'started'})

if __name__ == '__main__':
    app.run(debug=True)
```

##### **1.3 基本HTMLテンプレート** ⏱️ *1時間*
```html
<!-- templates/index.html -->
<!DOCTYPE html>
<html>
<head>
    <title>ポモドーロタイマー</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <div class="container">
        <div class="timer-display">
            <div id="time">25:00</div>
        </div>
        <div class="controls">
            <button id="start-btn">スタート</button>
            <button id="pause-btn">一時停止</button>
            <button id="reset-btn">リセット</button>
        </div>
    </div>
    <script src="{{ url_for('static', filename='js/timer.js') }}"></script>
</body>
</html>
```

##### **1.4 基本JavaScript** ⏱️ *1.5時間*
```javascript
// static/js/timer.js
class PomodoroTimer {
    constructor() {
        this.timeDisplay = document.getElementById('time');
        this.startBtn = document.getElementById('start-btn');
        this.pauseBtn = document.getElementById('pause-btn');
        this.resetBtn = document.getElementById('reset-btn');
        
        this.bindEvents();
        this.updateDisplay();
    }

    async updateDisplay() {
        const response = await fetch('/api/timer/status');
        const data = await response.json();
        this.displayTime(data.remaining_time);
    }

    displayTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        this.timeDisplay.textContent = 
            `${minutes.toString().padStart(2, '0')}:${remainingSeconds.toString().padStart(2, '0')}`;
    }
}

new PomodoroTimer();
```

##### **1.5 基本CSS** ⏱️ *45分*
```css
/* static/css/style.css */
.container {
    text-align: center;
    max-width: 400px;
    margin: 50px auto;
}

.timer-display {
    font-size: 4rem;
    font-weight: bold;
    margin: 20px 0;
}

.controls button {
    padding: 10px 20px;
    margin: 5px;
    font-size: 1rem;
}
```

### 🎯 **Sprint 1 成果物**
- 動作するFlaskアプリケーション
- 基本的なタイマー表示
- スタート/ストップ/リセット機能

---

## 🔧 **Sprint 2: API完成とデータ管理（1-2日）**

### 🎪 **目標**: 「完全なタイマー制御とセッション管理」

#### 📝 **実装項目**

##### **2.1 タイマー制御ロジック強化** ⏱️ *2時間*
- [ ] 正確な時間計算（サーバーサイド）
- [ ] 一時停止・再開機能
- [ ] セッション完了検知
- [ ] 作業/休憩セッションの切り替え

##### **2.2 データモデル実装** ⏱️ *1.5時間*
```python
# models/pomodoro.py
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class PomodoroSession:
    id: Optional[str] = None
    duration: int = 25 * 60  # デフォルト25分
    remaining_time: int = 25 * 60
    is_running: bool = False
    is_work_session: bool = True
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    is_completed: bool = False
```

##### **2.3 サービス層実装** ⏱️ *2時間*
```python
# services/timer_service.py
class TimerService:
    def __init__(self):
        self.current_session = None
        self.completed_sessions = 0

    def start_timer(self) -> PomodoroSession:
        if not self.current_session:
            self.current_session = PomodoroSession()
        
        self.current_session.is_running = True
        self.current_session.start_time = datetime.now()
        return self.current_session

    def get_current_status(self) -> dict:
        if not self.current_session:
            return {'remaining_time': 25 * 60, 'is_running': False}
        
        # リアルタイム計算
        if self.current_session.is_running:
            elapsed = (datetime.now() - self.current_session.start_time).total_seconds()
            remaining = max(0, self.current_session.duration - elapsed)
            self.current_session.remaining_time = int(remaining)
        
        return {
            'remaining_time': self.current_session.remaining_time,
            'is_running': self.current_session.is_running,
            'is_work_session': self.current_session.is_work_session,
            'completed_sessions': self.completed_sessions
        }
```

##### **2.4 完全なAPI実装** ⏱️ *1.5時間*
- [ ] `GET /api/timer/status` - リアルタイム状態
- [ ] `POST /api/timer/start` - タイマー開始
- [ ] `POST /api/timer/pause` - 一時停止
- [ ] `POST /api/timer/reset` - リセット
- [ ] `POST /api/timer/complete` - セッション完了

##### **2.5 フロントエンド強化** ⏱️ *2時間*
- [ ] 1秒間隔での状態更新
- [ ] ボタン状態の制御（実行中は停止ボタンを表示）
- [ ] セッション完了時の自動処理
- [ ] 基本的なアニメーション

### 🎯 **Sprint 2 成果物**
- 完全に動作するポモドーロタイマー
- 正確な時間管理
- セッション完了の自動検知

---

## 🎨 **Sprint 3: UI改善と統計機能（2-3日）**

### 🎪 **目標**: 「美しいUIと基本統計」

#### 📝 **実装項目**

##### **3.1 円形プログレスバー** ⏱️ *3時間*
```javascript
// static/js/progress-circle.js
class CircularProgress {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.canvas.width = 300;
        this.canvas.height = 300;
    }

    draw(progress) {
        const centerX = this.canvas.width / 2;
        const centerY = this.canvas.height / 2;
        const radius = 120;
        
        // 背景円
        this.ctx.beginPath();
        this.ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
        this.ctx.strokeStyle = '#e0e0e0';
        this.ctx.lineWidth = 10;
        this.ctx.stroke();
        
        // プログレス円
        const startAngle = -Math.PI / 2;
        const endAngle = startAngle + (progress * 2 * Math.PI);
        
        this.ctx.beginPath();
        this.ctx.arc(centerX, centerY, radius, startAngle, endAngle);
        this.ctx.strokeStyle = '#ff6b6b';
        this.ctx.lineWidth = 10;
        this.ctx.stroke();
    }
}
```

##### **3.2 改良されたCSS** ⏱️ *2時間*
- [ ] レスポンシブデザイン
- [ ] 色彩設計（作業=赤、休憩=緑）
- [ ] ボタンのアニメーション
- [ ] タイポグラフィ改善

##### **3.3 統計機能基盤** ⏱️ *2.5時間*
```python
# services/stats_service.py
class StatsService:
    def __init__(self):
        self.session_history = []

    def record_completed_session(self, session: PomodoroSession):
        session.end_time = datetime.now()
        session.is_completed = True
        self.session_history.append(session)

    def get_today_stats(self) -> dict:
        today = datetime.now().date()
        today_sessions = [s for s in self.session_history 
                         if s.end_time.date() == today and s.is_completed]
        
        return {
            'completed_sessions': len(today_sessions),
            'work_sessions': len([s for s in today_sessions if s.is_work_session]),
            'break_sessions': len([s for s in today_sessions if not s.is_work_session]),
            'total_focus_time': sum(s.duration for s in today_sessions if s.is_work_session) // 60
        }
```

##### **3.4 統計表示UI** ⏱️ *2時間*
- [ ] 今日の進捗パネル
- [ ] 完了セッション数表示
- [ ] 総集中時間表示
- [ ] 簡単なグラフ表示

### 🎯 **Sprint 3 成果物**
- 美しい円形プログレスバー
- レスポンシブなUI
- 基本的な統計機能

---

## ⚡ **Sprint 4: 高度な機能（2-3日）**

### 🎪 **目標**: 「プロダクション品質のアプリケーション」

#### 📝 **実装項目**

##### **4.1 通知機能** ⏱️ *2時間*
- [ ] ブラウザ通知（Web Notification API）
- [ ] 音声アラート
- [ ] 通知のカスタマイズ

##### **4.2 設定機能** ⏱️ *2時間*
- [ ] 作業時間・休憩時間の設定
- [ ] ダークモード/ライトモード
- [ ] 音声オン/オフ

##### **4.3 データ永続化** ⏱️ *3時間*
- [ ] SQLiteデータベース統合
- [ ] セッション履歴の保存
- [ ] 統計データの永続化

##### **4.4 テスト実装** ⏱️ *3時間*
- [ ] ユニットテスト（services/, models/）
- [ ] API統合テスト
- [ ] フロントエンドテスト

##### **4.5 セキュリティ強化** ⏱️ *1.5時間*
- [ ] 入力値検証
- [ ] CSRFプロテクション
- [ ] エラーハンドリング

### 🎯 **Sprint 4 成果物**
- プロダクション品質のアプリケーション
- 完全なテストカバレッジ
- セキュリティ対策

---

## 📈 **実装の優先順位とリスク管理**

### 🎯 **必須機能（Must Have）**
1. 基本タイマー機能
2. 開始/停止/リセット
3. セッション完了検知
4. 基本的なUI

### 🎁 **重要機能（Should Have）**
1. 円形プログレスバー
2. 統計表示
3. レスポンシブデザイン
4. 通知機能

### 🌟 **追加機能（Could Have）**
1. ダークモード
2. 設定カスタマイズ
3. データエクスポート
4. 高度な統計

### ⚠️ **リスク要因と対策**

| リスク | 影響度 | 対策 |
|--------|--------|------|
| JavaScript非同期処理の複雑化 | 中 | Promise/async-await使用、段階的実装 |
| Canvas APIの習得時間 | 中 | 既存ライブラリ活用、シンプルな実装 |
| データベース設計の変更 | 高 | マイグレーション機能、インターフェース分離 |
| ブラウザ互換性 | 低 | モダンブラウザ対象、Polyfill使用 |

---

## 🚀 **実装スケジュール**

### **Week 1: Core Development**
- **Day 1-2**: Sprint 1 (基本タイマー)
- **Day 3-4**: Sprint 2 (API完成)
- **Day 5**: テスト・デバッグ

### **Week 2: Enhancement**
- **Day 1-3**: Sprint 3 (UI改善)
- **Day 4-5**: Sprint 4 (高度機能)

### **Daily Schedule Template**
```
09:00-10:30 | 実装作業
10:30-10:45 | 休憩
10:45-12:00 | 実装作業
12:00-13:00 | 昼休み
13:00-14:30 | 実装作業
14:30-14:45 | 休憩
14:45-16:00 | テスト・デバッグ
16:00-17:00 | ドキュメント更新・振り返り
```

---

## 🔍 **品質管理チェックリスト**

### **各Sprint完了時のチェック項目**

#### ✅ **機能チェック**
- [ ] 想定通りに動作する
- [ ] エラー処理が適切
- [ ] ユーザビリティが良い
- [ ] パフォーマンスが良い

#### ✅ **コード品質チェック**
- [ ] 適切なコメント
- [ ] 命名規則の統一
- [ ] DRY原則の遵守
- [ ] テストカバレッジ80%以上

#### ✅ **ユーザビリティチェック**
- [ ] 直感的な操作
- [ ] 適切なフィードバック
- [ ] エラーメッセージがわかりやすい
- [ ] レスポンシブデザイン

---

## 📝 **次のアクション**

### **今すぐ始めること**
1. **Sprint 1の実装開始**
   - `requirements.txt` の作成
   - 基本フォルダ構造の設定
   - 最小Flask アプリの実装

2. **開発環境の準備**
   - Python仮想環境の作成
   - 必要パッケージのインストール
   - デバッグ環境の設定

3. **進捗管理の開始**
   - features.mdのチェックリスト活用
   - 日次進捗の記録
   - 実装時間の記録

### **成功の鍵**
- **小さく始める**: 最小機能から段階的に構築
- **継続的テスト**: 各機能実装後にすぐテスト
- **ユーザー視点**: 実際に使いながら改善
- **学習を記録**: 学んだことをドキュメント化

---

**作成日**: 2025年8月27日  
**最終更新**: 2025年8月27日  
**次回レビュー**: Sprint 1完了後
