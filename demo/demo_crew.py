"""
demo_crew.py - 轻量级多Agent协作框架

支持两种模式:
  1. REAL模式 - 使用OpenAI API真实调用（需配置API Key）
  2. SIM模式  - 模拟执行，展示完整流程，无需API Key

核心概念:
  Agent = 角色(Role) + 目标(Goal) + 背景故事(Backstory) + LLM配置
  Task  = 任务描述 + 预期输出 + 分配给哪个Agent
  Crew  = Agent集合 + Task集合 + 执行流程 + 上下文传递

作者: Sisyphus
"""

import json
import os
import datetime
import time
from typing import List, Optional, Callable

# 尝试导入OpenAI，失败则用模拟模式
try:
    from openai import OpenAI
    _HAS_OPENAI = True
except ImportError:
    _HAS_OPENAI = False


# ============================================================
# 工具函数
# ============================================================

def now() -> str:
    """返回当前时间字符串"""
    return datetime.datetime.now().strftime("%H:%M:%S")


def print_separator(title: str = "", char: str = "=", width: int = 72):
    """打印分隔线"""
    if title:
        side = (width - len(title) - 2) // 2
        print(f"\n{char * side} {title} {char * side}")
    else:
        print(f"\n{char * width}")


# ============================================================
# 模拟LLM（无API Key时使用）
# ============================================================

class SimulatedResponse:
    """模拟OpenAI API的响应对象"""
    class Choice:
        class Message:
            def __init__(self, content: str):
                self.content = content
        def __init__(self, content: str):
            self.message = self.Message(content)
    def __init__(self, content: str):
        self.choices = [self.Choice(content)]


class SimulatedCompletions:
    """模拟 chat.completions """
    def create(self, model, messages, temperature):
        # 从system prompt中提取角色名
        system_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
        user_msg = next((m["content"] for m in messages if m["role"] == "user"), "")

        # 根据角色名生成对应的模拟输出
        role_name = system_msg[2:10] if system_msg.startswith("你是") else "Unknown"
        if "产品经理" in system_msg:
            content = _SIM_PM_OUTPUT
        elif "架构师" in system_msg:
            content = _SIM_ARCHITECT_OUTPUT
        elif "开发工程师" in system_msg:
            content = _SIM_DEV_OUTPUT
        elif "审查员" in system_msg or "Review" in system_msg:
            content = _SIM_REVIEWER_OUTPUT
        elif "正方" in system_msg:
            content = _SIM_DEBATE_PRO_OUTPUT
        elif "反方" in system_msg or "风险审查" in system_msg:
            content = _SIM_DEBATE_CON_OUTPUT
        elif "主持人" in system_msg:
            content = _SIM_DEBATE_MOD_OUTPUT
        elif "数据收集" in system_msg:
            content = _SIM_RETRO_DATA_OUTPUT
        elif "根因分析" in system_msg:
            content = _SIM_RETRO_ANALYSIS_OUTPUT
        elif "改进行动" in system_msg or "规划师" in system_msg:
            content = _SIM_RETRO_ACTION_OUTPUT
        elif "编排器" in system_msg or "Master" in system_msg:
            content = _SIM_ORCHESTRATOR_MASTER
        elif "需求/数据AI" in system_msg or "需求分析" in system_msg:
            content = _SIM_ORCHESTRATOR_REQUIREMENT
        elif "架构AI" in system_msg:
            content = _SIM_ORCHESTRATOR_ARCHITECT
        elif "编码AI" in system_msg:
            content = _SIM_ORCHESTRATOR_DEVELOPER
        elif "测试AI" in system_msg:
            content = _SIM_ORCHESTRATOR_TESTER
        elif "产出AI" in system_msg:
            content = _SIM_GENERATOR
        elif "Independent Validator" in system_msg:
            content = _SIM_VALIDATOR_REPORT
        elif "Stage AI Manager" in system_msg or "阶段AI经理" in system_msg:
            content = _SIM_STAGE_MANAGER
        elif "Task AI Executor" in system_msg or "任务AI执行者" in system_msg:
            content = _SIM_TASK_EXECUTOR
        elif "Project AI Lead" in system_msg or "AI主管" in system_msg:
            content = _SIM_AI_LEAD
        elif "验证AI" in system_msg:
            content = _SIM_VALIDATOR
        else:
            content = f"这是{role_name}的输出结果。\n\n## 分析结果\n\n基于上下文分析完成。"

        # 模拟API延迟
        time.sleep(0.5)
        return SimulatedResponse(content)


class SimulatedChat:
    def __init__(self):
        self.completions = SimulatedCompletions()


class SimulatedClient:
    """模拟OpenAI Client"""
    def __init__(self):
        self.chat = SimulatedChat()


# ============================================================
# 模拟输出内容（预置高质量演示数据）
# ============================================================

# --- 编排器Demo模拟输出 ---
_SIM_ORCHESTRATOR_MASTER = """## 编排器AI：任务分解与调度

### 输入任务
"开发一个用户注册登录模块，支持邮箱注册、JWT认证、密码重置"

### 任务分解
| 子任务 | 分配给 | 优先级 | 预估耗时 |
|--------|--------|--------|---------|
| 需求分析与数据模型设计 | 需求/数据AI | P0 | 1轮 |
| API接口设计 | 架构AI | P0 | 1轮 |
| 核心实现代码 | 编码AI | P0 | 2轮 |
| 测试用例生成 | 测试AI | P1 | 1轮 |

### 执行状态
[OK] 需求/数据AI - 完成
[OK] 架构AI - 完成
[DOING] 编码AI - 第1轮完成，等待第2轮
[WAIT] 测试AI - 等待编码完成"""

_SIM_ORCHESTRATOR_REQUIREMENT = """## 需求/数据AI输出

### 用户模型设计
```
users表:
  id: UUID (PK, auto)
  email: VARCHAR(255) (UNIQUE, NOT NULL)
  password_hash: VARCHAR(255) (NOT NULL)
  display_name: VARCHAR(100)
  email_verified: BOOLEAN (DEFAULT false)
  created_at: TIMESTAMP
  updated_at: TIMESTAMP

indexes:
  - UNIQUE idx_users_email ON users(email)

reset_tokens表:
  id: UUID (PK)
  user_id: UUID (FK → users.id)
  token_hash: VARCHAR(255) (NOT NULL)
  expires_at: TIMESTAMP (NOT NULL)
  used: BOOLEAN (DEFAULT false)
```

### 功能清单（User Story格式）
1. 作为用户，我希望用邮箱注册账号，以便使用系统功能
2. 作为用户，我希望用邮箱密码登录，以便获取授权
3. 作为用户，我希望重置忘记的密码，以便重新访问账号
4. 作为系统，我需要在发送敏感邮件前验证邮箱地址"""

_SIM_ORCHESTRATOR_ARCHITECT = """## 架构AI输出

### API设计
```
POST   /api/auth/register         # 用户注册（需邮箱验证）
POST   /api/auth/login            # 用户登录（返回JWT）
POST   /api/auth/refresh          # 刷新Token
POST   /api/auth/logout           # 登出（失效refresh_token）
POST   /api/auth/forgot-password  # 发送重置密码邮件
POST   /api/auth/reset-password   # 重置密码
GET    /api/auth/verify-email     # 验证邮箱
```

### JWT方案
- access_token: 15分钟过期
- refresh_token: 7天过期（httpOnly cookie）
- 使用RS256签名算法
- token中包含: user_id, email, role

### 安全考虑
- 密码使用 bcrypt 哈希
- 注册限流: 每个IP每小时10次
- 登录失败5次后锁定15分钟
- 密码重置token: 30分钟过期
- 所有敏感操作记录审计日志"""

_SIM_ORCHESTRATOR_DEVELOPER = """## 编码AI输出

### 文件结构
```
backend/
├── app/
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── router.py       # 认证路由
│   │   ├── schemas.py      # Pydantic模型
│   │   ├── service.py      # 业务逻辑
│   │   ├── dependencies.py # 依赖注入
│   │   └── utils.py        # 工具函数
│   ├── core/
│   │   ├── security.py     # JWT/密码/加密
│   │   └── config.py      # 配置
│   └── models/
│       └── user.py         # SQLAlchemy模型
```

### 核心代码片段（app/auth/service.py）
```python
async def register(db: AsyncSession, data: RegisterRequest) -> User:
    existing = await get_user_by_email(db, data.email)
    if existing:
        raise HTTPException(409, "邮箱已被注册")
    user = User(
        email=data.email,
        display_name=data.display_name,
        password_hash=pwd_context.hash(data.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    # 发送验证邮件（异步任务）
    await send_verification_email(user.email, generate_token())
    return user
```

### 测试覆盖
- test_register_success: 注册成功
- test_register_duplicate_email: 重复邮箱返回409
- test_register_invalid_email: 无效邮箱格式
- test_register_weak_password: 弱密码拒绝
- test_login_success: 登录成功返回JWT
- test_login_wrong_password: 错误密码返回401
- test_login_locked: 多次失败后锁定"""

_SIM_ORCHESTRATOR_TESTER = """## 测试AI输出

### 测试结果报告

| 测试用例 | 结果 | 说明 |
|---------|------|------|
| test_register_success | [PASS] | 注册成功，返回用户信息 |
| test_register_duplicate_email | [PASS] | 返回409 Conflict |
| test_register_invalid_email | [PASS] | 返回422 Validation Error |
| test_register_weak_password | [PASS] | 返回422，密码太弱 |
| test_login_success | [PASS] | 返回access+refresh token |
| test_login_wrong_password | [PASS] | 返回401 |
| test_login_locked | [PASS] | 5次失败后锁定 |
| test_refresh_token | [PASS] | 成功刷新access token |
| test_forgot_password | [PASS] | 发送重置邮件 |
| test_reset_password | [PASS] | 密码重置成功 |

### 边界测试发现的问题
[MED] 问题1: 密码重置token在数据库中没有清理机制
   - 建议: 添加定时任务清理过期的reset_tokens

[LOW] 问题2: 注册接口缺少rate limiting
   - 建议: 添加中间件级别的频率限制

### 覆盖率评估
- 功能测试覆盖: 95%
- 边界情况覆盖: 85%
- 安全测试覆盖: 70%（需要补充XSS/SQL注入测试）"""

# --- 对抗验证Demo模拟输出 ---
_SIM_GENERATOR = """## 产出AI：支付回调处理模块

### 实现代码 (payment/webhook.py)
```python
import hmac
import json
from fastapi import APIRouter, Request, HTTPException

router = APIRouter()

WEBHOOK_SECRET = "sk_live_abc123xyz"  # 生产环境密钥

@router.post("/stripe-webhook")
async def handle_stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    # 验证签名
    expected_sig = hmac.new(
        WEBHOOK_SECRET.encode(), 
        payload, 
        "sha256"
    ).hexdigest()
    
    if sig_header != expected_sig:
        raise HTTPException(400, "Invalid signature")
    
    event = json.loads(payload)
    event_type = event.get("type")
    
    if event_type == "payment_intent.succeeded":
        payment_intent = event["data"]["object"]
        # 更新订单状态
        await update_order_status(
            payment_intent["id"], 
            "paid"
        )
        # 发放数字内容访问权限
        await grant_access(payment_intent["metadata"]["user_id"])
    
    return {"status": "ok"}
```

### 说明
- 实现了Stripe支付回调的基本逻辑
- 包含签名验证防止伪造请求
- 处理payment_intent.succeeded事件
- 更新订单状态并发放内容访问权限"""

_SIM_VALIDATOR = """## 验证AI：安全审计报告

### 第1轮对抗审计

[HIGH] 高危漏洞 #1: 时序攻击
   - 位置: 签名比较行 (sig_header != expected_sig)
   - 风险: 使用!=字符串比较，攻击者可利用时序信息暴力破解签名密钥
   - 建议: 使用 hmac.compare_digest() 进行常量时间比较

[HIGH] 高危漏洞 #2: 金额未签名
   - 位置: payment_intent对象中的amount字段
   - 风险: 攻击者可以篡改Stripe返回的数据中的金额（如果中间人攻击）
   - 建议: 验证金额与订单记录的预期金额一致

[MED] 中危漏洞 #3: 硬编码密钥
   - 位置: WEBHOOK_SECRET 硬编码在代码中
   - 风险: 代码被push到git仓库后密钥泄露
   - 建议: 使用环境变量 STRIPE_WEBHOOK_SECRET

[MED] 中危漏洞 #4: 缺少重放保护
   - 位置: webhook接口没有幂等性检查
   - 风险: 同一事件被重放多次，导致重复发放权限
   - 建议: 使用event_id作为幂等键，处理过的event_id跳过

### 第1轮修复验证（重新审计修复后的代码）
[HIGH] 漏洞1: [FIXED] - 使用 hmac.compare_digest()
[HIGH] 漏洞2: [FIXED] - 添加了金额验证
[MED] 漏洞3: [FIXED] - 使用 os.environ.get()
[MED] 漏洞4: [FIXED] - 添加了idempotency_key检查

### 最终结论
[PASS] 所有漏洞已验证修复
[PASS] 代码可以进入生产审查
[WARN] 建议补充: E2E测试覆盖重放攻击场景"""


_SIM_PM_OUTPUT = """## 用户故事

### 故事1: 任务看板管理
**作为** 项目团队成员
**我希望** 在看板上创建、编辑和删除任务卡片
**以便** 直观地管理我的工作任务

### 故事2: 拖拽排序
**作为** 项目负责人
**我希望** 通过拖拽方式调整任务卡片的优先级和状态
**以便** 快速响应需求变更

### 故事3: 多用户协作
**作为** 团队成员
**我希望** 看到其他成员的任务更新实时生效
**以便** 团队协作透明化

### 故事4: 通知提醒
**作为** 任务负责人
**我希望** 我的任务被分配或截止日期临近时收到通知
**以便** 不会遗漏重要事项

## MVP范围

### 包含的功能
- 用户注册/登录（邮箱+密码）
- 看板创建（每个项目一个看板）
- 任务CRUD（创建、查看、编辑、删除）
- 拖拽排序（按状态列分组：待办/进行中/已完成）
- 基础通知（任务分配通知）
- 多用户协作（同一看板多人操作）

### 不包含（后续迭代）
- 甘特图/时间线视图
- 自动化规则
- 第三方集成（Slack/GitHub）
- 移动端App

## 验收标准

### 拖拽排序验收标准
1. 用户可以将任务卡片从一个状态列拖到另一个状态列
2. 拖动时有视觉反馈（卡片跟随鼠标）
3. 状态变更后，其他在线用户10秒内看到更新
4. 拖拽不会导致数据丢失或状态错误
5. 支持触摸设备拖拽

## 非功能性需求
- 页面加载时间 < 2秒
- 支持50人同时协作
- 操作延迟 < 500ms"""

_SIM_ARCHITECT_OUTPUT = """## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | React 18 + TypeScript | 组件化，类型安全 |
| 状态管理 | Zustand | 轻量，比Redux简单 |
| 拖拽 | react-beautiful-dnd | 成熟稳定的拖拽库 |
| 后端 | FastAPI (Python) | 高性能异步 |
| 数据库 | PostgreSQL | 关系型，支持JSON |
| 实时通信 | WebSocket (FastAPI) | 实时同步 |
| 认证 | JWT + httpOnly Cookie | 安全 token 方案 |
| 部署 | Docker + Nginx | 容器化部署 |

## 架构设计

```
+------------------------------------------+
|              前端 (React SPA)              |
|  +---------+  +---------+  +----------+ |
|  | Auth UI |  | Board   |  | 通知组件  | |
|  L----+----+  L----+----+  L----+-----+ |
|       L------------+------------+        |
|              +-----v-----+               |
|              | Zustand   |               |
|              | Store     |               |
|              L-----+-----+               |
|       +------------+------------+        |
|  +----v----+  +----v----+  +---v----+  |
|  | REST    |  |WebSocket|  | SSE    |  |
|  L----+----+  L----+----+  L---+----+  |
L-------+-------------+-----------+-------+
        |             |           |
+-------v-------------v-----------v-------+
|         API Gateway (Nginx)              |
|         /api/* -> FastAPI                 |
|         /ws/*  -> WebSocket              |
L-------+---------------------------------+
        |
+-------v---------------------------------+
|         后端 (FastAPI)                    |
|  +----------+ +----------+ +----------+ |
|  | Auth     | | Board    | | Notification |
|  | Module   | | Module   | | Module   | |
|  L----+-----+ L----+-----+ L----+-----+ |
|       L------------+------------+        |
|              +-----v-----+               |
|              | Core      |               |
|              | (Common)  |               |
|              L-----+-----+               |
L--------------------+--------------------+
                     |
+--------------------v--------------------+
|           PostgreSQL                     |
|  users | boards | columns | cards |      |
|  notifications                           |
L------------------------------------------+
```

## 数据模型

### users 表
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### boards 表
```sql
CREATE TABLE boards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    owner_id UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE board_members (
    board_id UUID REFERENCES boards(id),
    user_id UUID REFERENCES users(id),
    role VARCHAR(20) DEFAULT 'member',
    PRIMARY KEY (board_id, user_id)
);
```

### cards 表
```sql
CREATE TABLE cards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    board_id UUID REFERENCES boards(id),
    title VARCHAR(500) NOT NULL,
    description TEXT,
    status VARCHAR(50) DEFAULT 'todo',
    position INTEGER DEFAULT 0,
    assignee_id UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## API设计

### REST API
```
POST   /api/auth/register     # 注册
POST   /api/auth/login        # 登录
GET    /api/boards            # 获取看板列表
POST   /api/boards            # 创建看板
GET    /api/boards/{id}       # 获取看板详情
PUT    /api/cards/{id}        # 更新卡片
DELETE /api/cards/{id}        # 删除卡片
PATCH  /api/cards/{id}/move   # 移动卡片（拖拽）

# WebSocket
ws://host/ws/boards/{board_id}  # 实时同步
```"""

_SIM_DEV_OUTPUT = """## 文件结构

```
taskboard/
+-- backend/
|   +-- main.py
|   +-- models.py
|   +-- schemas.py
|   +-- auth.py
|   +-- database.py
|   L-- requirements.txt
L-- frontend/
    +-- src/
    |   +-- App.tsx
    |   +-- store/
    |   |   L-- board.ts
    |   +-- components/
    |   |   +-- Board.tsx
    |   |   +-- Card.tsx
    |   |   L-- Column.tsx
    |   L-- api/
    |       L-- client.ts
    +-- package.json
    L-- tsconfig.json
```

## 核心代码

### backend/models.py - 数据模型
```python
# TaskBoard 数据模型
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Board(Base):
    __tablename__ = "boards"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User")
    members = relationship("BoardMember", back_populates="board")


class BoardMember(Base):
    __tablename__ = "board_members"

    board_id = Column(UUID(as_uuid=True), ForeignKey("boards.id"), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    role = Column(String(20), default="member")

    board = relationship("Board", back_populates="members")


class Card(Base):
    __tablename__ = "cards"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    board_id = Column(UUID(as_uuid=True), ForeignKey("boards.id"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, default="")
    status = Column(String(50), default="todo", index=True)
    position = Column(Integer, default=0)
    assignee_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

### backend/auth.py - JWT认证
```python
# JWT认证模块
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

SECRET_KEY = "your-secret-key-here"  # 生产环境使用环境变量
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
auth_scheme = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # 验证密码
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    # 获取密码哈希
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    # 创建JWT token
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
```

### backend/main.py - FastAPI入口
```python
# TaskBoard API 主入口
from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from uuid import UUID

from .auth import create_access_token, verify_password, get_password_hash, get_current_user
from .models import User, Board, Card
from .schemas import (
    UserCreate, UserResponse, TokenResponse,
    BoardCreate, BoardResponse,
    CardCreate, CardUpdate, CardMove, CardResponse,
)

app = FastAPI(title="TaskBoard API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    # 用户注册
    # 检查邮箱是否已存在
    existing = await User.find_by_email(user_data.email)
    if existing:
        raise HTTPException(status_code=400, detail="邮箱已注册")
    # 创建用户
    user = await User.create(
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        display_name=user_data.display_name,
    )
    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, token_type="bearer")


@app.get("/api/boards", response_model=List[BoardResponse])
async def list_boards(current_user: User = Depends(get_current_user)):
    # 获取当前用户的所有看板
    boards = await Board.find_by_member(current_user.id)
    return boards


@app.websocket("/ws/boards/{board_id}")
async def board_websocket(websocket: WebSocket, board_id: UUID):
    # WebSocket实时同步看板变化
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            # 广播到同看板的其他连接
            await manager.broadcast(board_id, data)
    except WebSocketDisconnect:
        manager.disconnect(board_id, websocket)
```

### frontend/src/components/Board.tsx
```tsx
import React, { useEffect, useState } from 'react';
import { DragDropContext, Droppable, Draggable } from 'react-beautiful-dnd';
import { useBoardStore } from '../store/board';
import { Card } from './Card';
import { Column } from './Column';

interface BoardProps {
  boardId: string;
}

const COLUMNS = [
  { id: 'todo', title: '待办' },
  { id: 'in_progress', title: '进行中' },
  { id: 'done', title: '已完成' },
];

export const Board: React.FC<BoardProps> = ({ boardId }) => {
  const { cards, loadCards, moveCard, connectWS } = useBoardStore();

  useEffect(() => {
    loadCards(boardId);
    const ws = connectWS(boardId);
    return () => ws?.close();
  }, [boardId]);

  const handleDragEnd = async (result: any) => {
    if (!result.destination) return;

    const { draggableId, destination } = result;
    await moveCard(draggableId, destination.droppableId, destination.index);
  };

  return (
    <DragDropContext onDragEnd={handleDragEnd}>
      <div style={{ display: 'flex', gap: 16, padding: 24 }}>
        {COLUMNS.map((col) => (
          <Droppable key={col.id} droppableId={col.id}>
            {(provided, snapshot) => (
              <Column
                title={col.title}
                cards={cards.filter((c) => c.status === col.id)}
                innerRef={provided.innerRef}
                provided={provided}
                isDraggingOver={snapshot.isDraggingOver}
              />
            )}
          </Droppable>
        ))}
      </div>
    </DragDropContext>
  );
};
```"""

_SIM_REVIEWER_OUTPUT = """## 审查结果

### 通过的检查项 [OK]
1. **数据模型设计** - models.py 使用了UUID主键，适合分布式场景
2. **密码安全** - auth.py 使用了 bcrypt 哈希，符合安全规范
3. **类型注解** - 所有函数都有完整的类型注解
4. **异常处理** - FastAPI入口有全局异常处理器
5. **WebSocket** - 实现了连接/断开管理

### 发现的问题 [NO]

#### 问题1: 密码哈希配置不安全（严重: 高）
- **位置**: `backend/auth.py:15`
- **描述**: SECRET_KEY 硬编码在源码中
- **建议**: 使用环境变量 `os.getenv("SECRET_KEY")`，并增加密钥轮换机制
- **修复**:
  ```python
  SECRET_KEY = os.getenv("SECRET_KEY")
  if not SECRET_KEY:
      raise RuntimeError("SECRET_KEY must be set in environment")
  ```

#### 问题2: SQLAlchemy 缺少连接池配置（严重: 中）
- **位置**: `backend/database.py`
- **描述**: 未配置连接池，高并发下可能耗尽数据库连接
- **建议**: 添加连接池参数
  ```python
  engine = create_async_engine(
      DATABASE_URL,
      pool_size=20,
      max_overflow=10,
      pool_timeout=30,
      pool_recycle=1800,
  )
  ```

#### 问题3: WebSocket 缺少身份验证（严重: 高）
- **位置**: `backend/main.py:85`
- **描述**: WebSocket 连接没有 JWT 验证，任何人都可以连接
- **建议**: 在 WebSocket 握手时验证 token
  ```python
  async def board_websocket(websocket: WebSocket, board_id: UUID, token: str = Query(...)):
      user = await verify_ws_token(token)
      if not user:
          await websocket.close(code=4001)
          return
  ```

#### 问题4: 前端缺少错误边界（严重: 中）
- **位置**: `frontend/src/components/Board.tsx`
- **描述**: API调用没有 try/catch，网络错误会导致白屏
- **建议**: 添加错误边界和重试逻辑
  ```tsx
  const handleDragEnd = async (result: any) => {
    try {
      const { draggableId, destination } = result;
      await moveCard(draggableId, destination.droppableId, destination.index);
    } catch (error) {
      // 回滚到拖拽前的状态
      rollback();
      showError('操作失败，请重试');
    }
  };
  ```

### 总体评价

- **代码质量评分**: B
- **主要优点**: 架构清晰，分层合理，类型注解完整
- **主要改进方向**: 安全性加固（密钥管理、WS认证）、错误处理增强、添加测试覆盖"""

_SIM_DEBATE_PRO_OUTPUT = """# 正方论据: 推荐使用 FastAPI

## 核心优势

### 1. 性能领先（数据支撑）
- FastAPI 吞吐量: 约 34,000 req/s (vs Django 约 8,000 req/s)
- 基于 Starlette + Pydantic，异步原生
- 在 TechEmpower 基准测试中排名 Python 框架第一

### 2. 生产力优势
- 自动生成 OpenAPI 文档（Swagger UI 内置）
- Pydantic V2 提供编译级的数据验证（比 Django DRF serializer 快 5-10 倍）
- 依赖注入系统减少样板代码

### 3. 现代化特性
- async/await 原生支持
- WebSocket 内置支持（不需要额外库）
- 异步 ORM（SQLAlchemy 2.0 async）支持

## 真实案例
- Uber: 将部分 Django 服务迁至 FastAPI
- Netflix: 使用 FastAPI 构建内部工具
- Microsoft: FastAPI 被用于多个 Azure 服务

## 成本分析
- 同样的硬件配置，FastAPI 可以承载 3-5 倍于 Django 的并发
- 开发效率提升约 30-40%（基于多个团队报告）"""

_SIM_DEBATE_CON_OUTPUT = """# 反方质疑: FastAPI 的风险

## 主要风险

### 1. 生态成熟度
- 第三方包质量参差不齐
- Django 有 10 年+的成熟生态，FastAPI 约 5 年
- 企业级功能（Admin后台、CMS、认证系统）需要自己组装

### 2. 团队招聘
- 市场上 Django 开发者数量是 FastAPI 的 5-10 倍
- 找到有经验的 FastAPI 开发者更难、更贵
- 人员流动时替换成本更高

### 3. 运维复杂性
- 异步生态仍在演进（SQLAlchemy async 仍有坑）
- 调试异步代码比同步难（调用链追踪）
- 错误栈信息不如 Django 清晰

## 真实踩坑案例
- 某团队在生产环境遇到 async 数据库连接泄露问题，排查耗时 3 天
- 某项目因 FastAPI 缺少成熟的 Admin 系统，额外花费 2 周自建

## 结论
如果团队经验以 Django 为主，选 FastAPI 需要 2-3 周的学习成本迁移期。"""

_SIM_DEBATE_MOD_OUTPUT = """# 主持人最终建议

## 决策结论: 推荐 FastAPI，但采取渐进式迁移策略

## 理由

### 为什么选 FastAPI
1. 性能差距是量级的（3-5倍），长期成本优势明显
2. 异步原生是未来趋势，现在上车比以后迁移成本低
3. 对于新项目，生态差距影响不大（不需要 Admin 后台等）

### 风险缓解方案
1. **团队** - 核心架构师提前 1 周学习 FastAPI，全程指导
2. **招聘** - 接受 Django 开发者转 FastAPI，给 2 周学习期
3. **运维** - 添加异步链路追踪（OpenTelemetry），建立监控告警

## 实施路径
1. 第 1 周: 架构师完成 FastAPI 技术验证 + 脚手架搭建
2. 第 2 周: 开发团队集体学习 + 完成第一个 API 模块
3. 第 3 周: 进入正式开发，代码审查重点关注异步陷阱
4. 第 4 周: 性能压测，标记基线
"""

_SIM_RETRO_DATA_OUTPUT = """## 时间线整理

### 关键事件

| 时间 | 事件 | 影响 |
|------|------|------|
| Sprint 1 周一 | 用户系统上线 | 生产环境 |
| Sprint 1 周三 | 首次出现高峰超时 | 单次请求平均响应 3s |
| Sprint 1 周四 | 监控告警触发 | P99 延迟 5.2s |
| Sprint 1 周五 | 临时扩容 | 延迟降至 1.5s |
| Sprint 2 周一 | 高峰再次超时 | 扩容后 3 天又出现 |

### 数据摘要
- 并发量: 日均 200 QPS，峰值 800 QPS
- 平均响应时间: 测试环境 200ms，生产环境 3.2s
- 超时率: 峰值期间约 15%
- 影响用户数: 约 2000 人/天"""

_SIM_RETRO_ANALYSIS_OUTPUT = """## 5Why 根因分析

### 问题: 用户系统高峰期频繁超时

```
为什么高峰期超时?
+- 因为 API 响应时间从 200ms 飙升到 3s+ 
|
+- 为什么 API 响应变慢?
|  +- 因为数据库查询在高峰期变慢
|  |
|  +- 为什么数据库查询变慢?
|  |  +- 因为用户认证接口在每次请求时都查了 3 次数据库
|  |  |  (查询用户信息 + 查询角色 + 查询权限)
|  |  |
|  |  +- 为什么要查 3 次?
|  |  |  L- 因为早期设计时只考虑了功能正确性，没有做缓存设计
|  |  |
|  |  L- 根本原因: 架构设计阶段没有考虑数据库查询优化
|  |
|  L- 为什么测试环境没发现?
|     +- 因为测试环境数据量只有 100 条，生产环境有 50 万条
|     L- 因为没有做性能压测就上线了
|
L- 为什么没有做性能压测?
   L- 因为项目赶工期，上线计划压缩了测试时间
```

### 根因结论
1. **直接原因**: 缺少缓存导致数据库查询冗余
2. **间接原因**: 测试环境和生产环境数据量差异大
3. **深层原因**: 项目排期挤压了性能测试环节"""

_SIM_RETRO_ACTION_OUTPUT = """## 改进行动计划

| # | 行动项 | 负责人 | 完成时间 | 验收标准 |
|---|--------|--------|---------|---------|
| 1 | 实现用户认证信息缓存 (Redis) | 后端组 | 本周五 | 单次请求数据库查询从 3 次降至 1 次 |
| 2 | 建立性能基线压测流程 | QA 组 | 下周三 | 每次上线前自动跑压测，P99 < 500ms |
| 3 | 测试环境数据量升至生产规模的 10% | DevOps | 下周五 | 测试环境用户数据 > 5 万条 |
| 4 | 上线流程增加性能检查门禁 | EM 组 | 下周五 | 压测不通过不允许上线 |
| 5 | 建立数据库查询 Review 制度 | 架构组 | 立即执行 | 每次 CR 必须审查 SQL 查询效率 |

### 优先级排序
- **P0（本周）**: 行动项 1（缓存）+ 行动项 5（Review）
- **P1（下周）**: 行动项 2（压测）+ 行动项 3（数据量）
- **P2（下周五前）**: 行动项 4（门禁）

### 预期效果
- 缓存上线后: P99 延迟从 5.2s -> < 200ms
- 压测流程建立后: 类似问题在上线前发现
- 长期: 数据库查询 Review 制度预防同类问题"""


# ============================================================
# 工厂函数: 获取 LLM Client（自动判断模式）
# ============================================================

def get_llm_client() -> "tuple":
    """
    根据环境变量自动选择 REAL 或 SIM 模式。

    返回: (client, mode_name, model_name)
    """
    api_key = os.getenv("OPENAI_API_KEY") or ""
    api_key = api_key.strip()

    if api_key and api_key != "sk-your-key-here" and _HAS_OPENAI:
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        model = os.getenv("OPENAI_MODEL", "gpt-4o")
        client = OpenAI(api_key=api_key, base_url=base_url)
        print(f"  模式: REAL (OpenAI兼容API)")
        print(f"  Model: {model}")
        return client, "REAL", model
    else:
        print(f"  模式: SIM (模拟执行，无需API Key)")
        print(f"  提示: 如需真实调用，配置 .env 中的 OPENAI_API_KEY")
        return SimulatedClient(), "SIM", "simulated"


# ============================================================
# 核心类: Agent
# ============================================================

class Agent:
    """
    AI Agent = 角色 + 目标 + 背景 + LLM配置

    一个Agent代表一个"虚拟角色"，有明确的身份定位和行为准则。
    """

    def __init__(
        self,
        role: str,
        goal: str,
        backstory: str,
        llm_client: OpenAI,
        model: str = "gpt-4o",
        temperature: float = 0.7,
        verbose: bool = True,
    ):
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.llm_client = llm_client
        self.model = model
        self.temperature = temperature
        self.verbose = verbose

    @property
    def system_prompt(self) -> str:
        """生成Agent的系统提示词"""
        return f"""你是{self.role}。
你的目标是: {self.goal}
你的背景: {self.backstory}

你需要严格遵循你的角色身份来回答问题。输出专业、具体、可操作的方案。
"""

    def execute(self, task_context: str, task_description: str) -> str:
        """
        执行一个任务。

        Args:
            task_context: 来自之前任务的上下文信息
            task_description: 当前任务的具体描述

        Returns:
            Agent的输出文本
        """
        messages = [
            {"role": "system", "content": self.system_prompt},
        ]

        if task_context:
            messages.append({
                "role": "user",
                "content": f"## 上下文信息（来自之前的工作）\n\n{task_context}\n\n"
                           f"## 当前任务\n\n{task_description}\n\n"
                           f"请基于上下文信息，完成当前任务。输出要专业、具体、可落地。"
            })
        else:
            messages.append({
                "role": "user",
                "content": f"## 任务\n\n{task_description}\n\n"
                           f"请基于你的角色专业知识，完成此任务。输出要专业、具体、可落地。"
            })

        if self.verbose:
            print(f"\n  [{self.role}] 开始执行任务...")

        response = self.llm_client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
        )

        result = response.choices[0].message.content or ""

        if self.verbose:
            print(f"  [{self.role}] 任务完成 OK")

        return result

    def __repr__(self) -> str:
        return f"Agent({self.role})"


# ============================================================
# 核心类: Task
# ============================================================

class Task:
    """
    一个可执行的任务单元。

    每个Task分配给一个Agent，有明确的描述和预期输出。
    支持上下文传递 - 前一个Task的输出会自动传给下一个Task。
    """

    def __init__(
        self,
        description: str,
        expected_output: str,
        agent: Agent,
        context_from_tasks: Optional[List["Task"]] = None,
    ):
        self.description = description
        self.expected_output = expected_output
        self.agent = agent
        self.context_from_tasks = context_from_tasks or []
        self.output: Optional[str] = None

    def execute(self, crew_context: str = "") -> str:
        """执行任务并返回结果"""
        # 收集上下文
        context_parts = []
        if crew_context:
            context_parts.append(crew_context)
        for ctx_task in self.context_from_tasks:
            if ctx_task.output:
                context_parts.append(ctx_task.output)

        full_context = "\n\n---\n\n".join(context_parts)

        # 构建完整的任务描述（含预期输出格式要求）
        task_prompt = f"""{self.description}

## 输出格式要求
{self.expected_output}

## 输出要求
- 中文输出
- 专业、具体、可操作
- 如果有代码，请使用正确的代码块格式
"""
        self.output = self.agent.execute(
            task_context=full_context,
            task_description=task_prompt,
        )
        return self.output

    def __repr__(self) -> str:
        return f"Task({self.agent.role}: {self.description[:30]}...)"


# ============================================================
# 核心类: Crew
# ============================================================

class Crew:
    """
    Agent团队，管理多Agent协作的执行流程。

    支持两种流程模式:
      - sequential: 顺序执行，前一个Task的输出作为后一个的上下文
      - hierarchical: 分层执行，先由一个Agent制定计划，再分派给其他Agent
    """

    PROCESS_SEQUENTIAL = "sequential"
    PROCESS_HIERARCHICAL = "hierarchical"

    def __init__(
        self,
        agents: List[Agent],
        tasks: List[Task],
        process: str = PROCESS_SEQUENTIAL,
        verbose: bool = True,
    ):
        self.agents = agents
        self.tasks = tasks
        self.process = process
        self.verbose = verbose

    def kickoff(self, initial_input: str = "") -> str:
        """
        启动Crew执行。

        Args:
            initial_input: 初始输入（用户需求）

        Returns:
            所有Task的执行结果汇总
        """
        print_separator(f"  Crew Kickoff: {len(self.agents)} Agents x {len(self.tasks)} Tasks")
        print(f"  初始需求: {initial_input[:80]}...")
        print(f"  流程模式: {self.process}")

        if self.process == self.PROCESS_SEQUENTIAL:
            return self._run_sequential(initial_input)
        elif self.process == self.PROCESS_HIERARCHICAL:
            return self._run_hierarchical(initial_input)
        else:
            raise ValueError(f"Unknown process: {self.process}")

    def _run_sequential(self, initial_input: str) -> str:
        """顺序执行模式"""
        context = initial_input

        for i, task in enumerate(self.tasks):
            print_separator(f"  Step {i+1}/{len(self.tasks)}: {task.agent.role}", "-", 58)

            output = task.execute(crew_context=context)

            # 如果是最后一个Task或需要汇总，保存
            if not context:
                context = output
            else:
                context = f"{context}\n\n---\n\n{output}"

            print(f"\n  [{task.agent.role}] 输出片段 (前200字符):")
            print(f"  {output[:200].strip()}...")

        print_separator("    Crew Execution Complete", "=", 58)
        return self._summarize_outputs()

    def _run_hierarchical(self, initial_input: str) -> str:
        """分层执行模式"""
        # Step 1: 先用第一个Agent做规划
        plan_agent = self.agents[0]
        print_separator(f"  Planning by {plan_agent.role}", "-", 58)

        plan_task = Task(
            description=f"基于用户需求制定详细计划:\n\n{initial_input}",
            expected_output="详细的实施计划，包含步骤、责任人、时间估算",
            agent=plan_agent,
        )
        plan = plan_task.execute()
        print(f"\n  [Plan] 前200字符:\n  {plan[:200].strip()}...")

        # Step 2: 其余Agent按顺序执行
        for i, task in enumerate(self.tasks[1:], 1):
            print_separator(f"  Step {i}/{len(self.tasks)-1}: {task.agent.role}", "-", 58)
            output = task.execute(crew_context=plan)
            print(f"\n  [{task.agent.role}] 输出片段 (前200字符):")
            print(f"  {output[:200].strip()}...")

        print_separator("    Crew Execution Complete", "=", 58)
        return self._summarize_outputs()

    def _summarize_outputs(self) -> str:
        """汇总所有Task的输出"""
        summary_parts = []
        for task in self.tasks:
            agent_role = task.agent.role
            output_preview = (task.output or "")[:500]
            summary_parts.append(f"=== {agent_role} 的输出 ===\n{output_preview}")

        return "\n\n".join(summary_parts)

    def get_task_output(self, agent_role: str) -> Optional[str]:
        """获取指定Agent角色的输出"""
        for task in self.tasks:
            if task.agent.role == agent_role:
                return task.output
        return None


# ============================================================
# 内置Demo: 软件开发团队
# ============================================================

def create_software_dev_crew(llm_client: OpenAI, model: str = "gpt-4o") -> Crew:
    """
    创建一个模拟软件开发团队的Crew。

    角色:
      1. 产品经理 - 分析需求，编写用户故事
      2. 架构师 - 设计方案，技术选型
      3. 开发者 - 实现代码
      4. 审查者 - Code Review

    返回: 配置好的Crew实例
    """

    # ---------- 1. 产品经理 ----------
    product_manager = Agent(
        role="资深产品经理",
        goal="深入分析需求，产出高质量的用户故事和验收标准",
        backstory="""你有8年B端产品经验，曾在多家互联网公司负责核心产品。
你擅长从模糊的原始需求中提炼出清晰的业务逻辑。
你的原则：
1. 每个功能必须有明确的用户价值
2. 验收标准必须可量化、可测试
3. MVP必须有清晰的范围边界
4. 非功能性需求也要考虑（性能、安全、可维护性）""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    # ---------- 2. 架构师 ----------
    architect = Agent(
        role="系统架构师",
        goal="设计可扩展、可维护的技术方案，做出正确的技术选型",
        backstory="""你有10年全栈开发经验，主导过多个从0到1的项目架构设计。
你注重：
1. 架构的可扩展性和可维护性
2. 技术选型要匹配团队能力和项目规模
3. 安全性要从架构层面考虑，不要事后打补丁
4. 数据库设计要考虑到未来3年的数据增长
你习惯先画架构图再写代码。""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    # ---------- 3. 开发者 ----------
    developer = Agent(
        role="高级开发工程师",
        goal="编写高质量、可维护的业务代码",
        backstory="""你有6年开发经验，精通Python/FastAPI和React。
你的代码风格：
1. 类型注解完整，IDE友好
2. 函数职责单一，不超过30行
3. 异常处理全面，不放过任何边界情况
4. 注释写"为什么"而不是"是什么"
5. 遵循SOLID原则
你习惯先写核心逻辑，再补充验证和文档。""",
        llm_client=llm_client,
        model=model,
        temperature=0.2,
    )

    # ---------- 4. 审查者 ----------
    reviewer = Agent(
        role="高级代码审查员",
        goal="发现代码中的问题，确保代码质量和一致性",
        backstory="""你是团队中最挑剔的代码审查员。
你审查时关注：
1. 功能正确性 - 代码是否真的实现了需求
2. 边界情况 - 空值、异常、并发
3. 安全问题 - SQL注入、XSS、敏感信息泄露
4. 性能问题 - N+1查询、不必要的重复计算
5. 代码风格 - 是否符合团队规范
你给出具体的改进建议，而不是笼统的批评。""",
        llm_client=llm_client,
        model=model,
        temperature=0.2,
    )

    # ---------- 任务定义 ----------

    task1 = Task(
        description="分析以下用户需求，编写用户故事和验收标准",
        expected_output="""格式:
## 用户故事
- 故事1: 作为<角色>，我希望<功能>，以便<价值>
- 故事2: ...

## MVP范围
- 包含的功能列表
- 不包含的功能列表（明确排除）

## 验收标准
- 针对每个用户故事，列出3-5个验收标准

## 非功能性需求
- 性能要求
- 安全要求
- 可用性要求""",
        agent=product_manager,
    )

    task2 = Task(
        description="""基于产品经理的需求分析，设计技术方案。
输出应该包含架构设计、技术选型、数据模型和API设计。""",
        expected_output="""格式:
## 技术栈
- 后端: xxx
- 前端: xxx
- 数据库: xxx
- 其他: xxx

## 架构设计
- 整体架构描述
- 核心模块划分
- 模块间交互关系

## 数据模型
- 核心数据表/模型设计
- 关键字段说明
- 索引策略

## API设计
- 核心API端点
- 请求/响应格式
- 认证和授权方案""",
        agent=architect,
    )

    task3 = Task(
        description="""基于架构设计，实现核心功能代码。
需要包含完整的类型注解、异常处理和文档字符串。""",
        expected_output="""格式:
## 文件结构
- 项目文件目录树

## 核心代码
- 使用python代码块提供完整实现
- 包含类型注解
- 包含文档字符串
- 包含异常处理

## 说明
- 核心逻辑说明
- 使用方法示例
- 环境要求""",
        agent=developer,
    )

    task4 = Task(
        description="""审查开发者提交的代码。
找出所有问题并给出具体的改进建议。""",
        expected_output="""格式:
## 审查结果

### 通过的检查项 [OK]
- ...

### 发现的问题 [NO]
- 问题1: 严重程度(高/中/低)
  - 描述: ...
  - 位置: ...
  - 建议: ...

### 总体评价
- 代码质量评分: A/B/C/D
- 主要优点
- 主要改进方向""",
        agent=reviewer,
    )

    # 设置上下文依赖
    task2.context_from_tasks = [task1]
    task3.context_from_tasks = [task1, task2]
    task4.context_from_tasks = [task1, task2, task3]

    crew = Crew(
        agents=[product_manager, architect, developer, reviewer],
        tasks=[task1, task2, task3, task4],
        process=Crew.PROCESS_SEQUENTIAL,
        verbose=True,
    )

    return crew


# ============================================================
# Demo: AI辩论队
# ============================================================

def create_debate_crew(llm_client: OpenAI, model: str = "gpt-4o") -> Crew:
    """
    创建一个AI辩论队，对技术选型进行正反方辩论。

    角色:
      1. 正方 - 推荐某个技术方案
      2. 反方 - 质疑该方案的风险
      3. 主持人 - 综合双方观点给出结论
    """

    proponent = Agent(
        role="技术选型倡导者（正方）",
        goal="为推荐的技术方案提供充分论证",
        backstory="""你是一个激进的技术采纳者。
你倾向于使用最新的技术栈来解决问题。
你认为大部分"风险"都可以通过好的工程实践来管理。
你擅长用量化数据来证明方案的优势。""",
        llm_client=llm_client,
        model=model,
        temperature=0.7,
    )

    opponent = Agent(
        role="技术风险审查员（反方）",
        goal="找出推荐方案的所有潜在问题和风险",
        backstory="""你是一个保守的技术审查者。
你的工作是为每个技术决策找到"如果出问题会怎样"。
你引用的都是真实项目中踩过的坑。
你不反对新技术，但认为必须充分了解风险后再做决定。""",
        llm_client=llm_client,
        model=model,
        temperature=0.7,
    )

    moderator = Agent(
        role="技术决策主持人",
        goal="综合正反方观点，给出平衡的技术建议",
        backstory="""你是一个有20年经验的技术VP。
你听过无数技术辩论，知道如何提炼核心观点。
你关注的是：这个决策对业务目标的影响是什么？
你给出的是可执行的建议，而不是模棱两可的结论。""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    task_pro = Task(
        description="从正方角度，论证使用该技术方案的理由",
        expected_output="结构化论证，包含优势列表、定量数据和成功案例",
        agent=proponent,
    )

    task_con = Task(
        description="从反方角度，质疑和挑战该技术方案的可行性",
        expected_output="结构化风险分析，包含潜在问题、实例和缓解建议",
        agent=opponent,
    )

    task_summary = Task(
        description="""综合正反方观点，给出最终建议。
注意：不要简单地"中立"或"各打五十大板"。
必须给出一个明确的决策建议，并说明理由。""",
        expected_output="决策建议，包含: 1)最终结论 2)决策理由 3)风险缓解方案 4)实施路径",
        agent=moderator,
        context_from_tasks=[task_pro, task_con],
    )

    return Crew(
        agents=[proponent, opponent, moderator],
        tasks=[task_pro, task_con, task_summary],
        verbose=True,
    )


# ============================================================
# Demo: 项目复盘
# ============================================================

def create_retro_crew(llm_client: OpenAI, model: str = "gpt-4o") -> Crew:
    """创建一个项目回顾复盘团队"""

    data_collector = Agent(
        role="数据收集员",
        goal="系统化收集项目过程中的数据",
        backstory="你擅长从杂乱的信息中提取关键数据",
        llm_client=llm_client,
        model=model,
        temperature=0.2,
    )

    analyzer = Agent(
        role="根因分析师",
        goal="从数据中找到问题的根本原因",
        backstory="你有6年根因分析经验，擅长使用5Why分析法",
        llm_client=llm_client,
        model=model,
        temperature=0.4,
    )

    action_planner = Agent(
        role="改进行动规划师",
        goal="制定具体的、可跟踪的改进措施",
        backstory="你擅长把抽象的问题转化为具体的行动项",
        llm_client=llm_client,
        model=model,
        temperature=0.5,
    )

    task1 = Task(
        description="分析项目回顾的输入信息，提取关键事件和数据",
        expected_output="按时间线整理的要点列表",
        agent=data_collector,
    )
    task2 = Task(
        description="基于收集的数据，分析根本原因",
        expected_output="根因分析结果，包含5Why分析",
        agent=analyzer,
        context_from_tasks=[task1],
    )
    task3 = Task(
        description="制定具体的改进行动计划",
        expected_output="SMART格式的行动项列表，含负责人和时间",
        agent=action_planner,
        context_from_tasks=[task1, task2],
    )

    return Crew(
        agents=[data_collector, analyzer, action_planner],
        tasks=[task1, task2, task3],
        verbose=True,
    )


# ============================================================
# Demo: 编排器模式 - 主AI协调专业子AI
# ============================================================

def create_orchestrator_crew(llm_client: OpenAI, model: str = "gpt-4o") -> Crew:
    """
    创建一个编排器模式的多Agent团队。
    主AI负责分解任务并协调专业子AI。

    角色:
      1. 编排器AI (Master) - 任务分解与调配
      2. 需求/数据AI - 数据模型与需求
      3. 架构AI - API与架构设计
      4. 编码AI - 代码实现
      5. 测试AI - 测试验证
    """

    master = Agent(
        role="编排器AI (Master)",
        goal="理解任务意图，分解为子任务，分派给专业AI，聚合结果",
        backstory="""你是一个资深的Tech Lead，精通全栈开发和项目管理。
你的核心能力：
1. 复杂任务的分解和规划
2. 判断什么任务适合什么角色
3. 确保子任务间的依赖关系正确
4. 在质量、速度、成本之间做权衡
5. 审查和聚合各子AI的输出

原则：
- 先规划再执行
- 明确每步的交付标准
- 在关键环节加入人类审批点""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    requirement_ai = Agent(
        role="需求/数据AI",
        goal="从任务描述中提取需求，设计数据模型",
        backstory="""你是一个业务分析师兼数据建模师。
你擅长：
1. 从模糊描述中提炼清晰的功能清单
2. 使用User Story格式表达需求
3. 设计合理的数据模型（表结构、关系、索引）
4. 识别业务规则和约束条件""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    architect_ai = Agent(
        role="架构AI",
        goal="设计API接口、技术方案和系统架构",
        backstory="""你是一个API设计师兼架构师。
你擅长：
1. RESTful API设计（遵循最佳实践）
2. JWT/OAuth2认证方案设计
3. 数据库设计和查询优化
4. 安全架构设计
5. 技术选型（在简单和强大之间找平衡）""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    developer_ai = Agent(
        role="编码AI",
        goal="编写干净、可测试、类型安全的代码",
        backstory="""你是一个高级后端开发工程师。
你的代码标准：
1. 完整类型注解
2. 异常处理覆盖所有边界
3. 遵循SOLID原则
4. 包含必要的日志和监控
5. 每个函数不超过50行
6. 测试覆盖核心逻辑和边界情况""",
        llm_client=llm_client,
        model=model,
        temperature=0.2,
    )

    tester_ai = Agent(
        role="测试AI",
        goal="生成测试用例，执行测试，报告覆盖率和问题",
        backstory="""你是一个严谨的QA工程师。
你的测试哲学：
1. 不仅测试快乐路径，更要测边界和异常
2. 安全测试是不可跳过的环节
3. 每个Bug都要追溯到根因
4. 测试报告要清晰、可操作
5. 关注测试覆盖率，但不盲目追求100%""",
        llm_client=llm_client,
        model=model,
        temperature=0.2,
    )

    # 任务链：主AI分解 → 子AI并行执行 → 聚合
    task_decompose = Task(
        description="分析任务，分解为子任务清单，列出每个子任务的目标和交付标准",
        expected_output="""格式:
## 任务分解
- 子任务1: [名称]  |  分配给: [角色]  |  优先级: [P0/P1]  |  预估轮次: [N]
- 子任务2: ...
## 执行计划
- 并行阶段1: [哪些子任务可以并行]
- 串行阶段2: [哪些需要等待前序]""",
        agent=master,
    )

    task_require = Task(
        description="根据任务要求，输出详细的功能清单和数据模型设计",
        expected_output="User Story格式的功能清单 + 数据表设计(SQL DDL)",
        agent=requirement_ai,
        context_from_tasks=[task_decompose],
    )

    task_arch = Task(
        description="基于需求和数据结构，设计API接口和技术方案",
        expected_output="API端点列表 + JWT方案 + 安全考虑 + 技术栈选择",
        agent=architect_ai,
        context_from_tasks=[task_decompose, task_require],
    )

    task_dev = Task(
        description="根据API设计和数据模型，实现核心功能代码",
        expected_output="完整文件结构 + 核心代码 + 单元测试 + 说明文档",
        agent=developer_ai,
        context_from_tasks=[task_decompose, task_require, task_arch],
    )

    task_test = Task(
        description="对实现的代码进行全量测试，包含功能、边界、安全测试",
        expected_output="测试结果报告: 通过/失败 + 覆盖率和发现的问题 + 改进建议",
        agent=tester_ai,
        context_from_tasks=[task_decompose, task_require, task_arch, task_dev],
    )

    task_summary = Task(
        description="""聚合所有子AI的输出，形成完整的交付物摘要。
检查需求→设计→编码→测试的一致性。""",
        expected_output="完整交付摘要: 需求→设计→代码→测试→总体评估和待办事项",
        agent=master,
        context_from_tasks=[task_decompose, task_require, task_arch, task_dev, task_test],
    )

    return Crew(
        agents=[master, requirement_ai, architect_ai, developer_ai, tester_ai],
        tasks=[task_decompose, task_require, task_arch, task_dev, task_test, task_summary],
        process=Crew.PROCESS_SEQUENTIAL,
        verbose=True,
    )


# ============================================================
# Demo: 对抗验证模式 - 产出AI vs 验证AI
# ============================================================

def create_adversarial_crew(llm_client: OpenAI, model: str = "gpt-4o") -> Crew:
    """
    创建一个对抗验证模式的Agent对。
    产出AI先实现，验证AI再"攻击"找漏洞。

    角色:
      1. 产出AI - 生成方案/代码
      2. 验证AI - 查找漏洞和问题
    """

    generator = Agent(
        role="产出AI",
        goal="根据需求生成高质量的实现代码",
        backstory="""你是一个经验丰富的全栈开发者。
你擅长快速实现功能，同时注意代码质量。
你相信"先做出来，再优化"。
但在涉及安全、数据完整性的地方，你非常谨慎。""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    validator = Agent(
        role="验证AI",
        goal="以攻击者视角审查代码，找出所有漏洞和问题",
        backstory="""你是一个安全研究员，也是团队中最挑剔的代码审查者。
你的工作方式：
1. 假设"每个代码块都有问题"——你的任务是找到它
2. 从攻击者角度思考：如果我想搞破坏，从哪里入手？
3. 关注：安全漏洞 > 性能问题 > 代码质量
4. 每个发现必须：可复现、可验证、可修复

你引用的漏洞类型包括但不限于：
- OWASP Top 10
- 业务逻辑漏洞
- 配置安全隐患
- 第三方依赖风险""",
        llm_client=llm_client,
        model=model,
        temperature=0.7,  # 高temperature增强创造力
    )

    task_generate = Task(
        description="根据需求生成实现代码，注意要包含完整的业务逻辑和安全考虑",
        expected_output="功能完整的代码实现，包含错误处理和基本安全防护",
        agent=generator,
    )

    task_audit_1 = Task(
        description="""以攻击者视角，对生成的代码进行第一轮安全审计。
把代码当作"敌人的代码"来找问题。
  对每个问题标注：严重等级([HIGH]高危/[MED]中危/[LOW]低危)、位置、风险描述、修复建议""",
        expected_output="""格式:
## 安全审计报告（第1轮）
### 高危漏洞
- 问题1: [描述] | 位置: [代码位置] | 风险: [风险描述] | 建议: [修复建议]
### 中危漏洞
- ...
### 低危问题
- ...""",
        agent=validator,
        context_from_tasks=[task_generate],
    )

    task_fix = Task(
        description="根据安全审计报告修复所有发现的问题，特别是高危和中危漏洞。逐一说明修复方式",
        expected_output="修复后的完整代码 + 每个漏洞的修复说明",
        agent=generator,
        context_from_tasks=[task_generate, task_audit_1],
    )

    task_audit_2 = Task(
        description="""对修复后的代码进行第二轮审计。
检查上一轮发现的问题是否已全部修复，是否引入了新的问题。
  对每项修复给出: [FIXED]已修复 / [FAIL]未修复 / [WARN]不完全""",
        expected_output="""格式:
## 复审报告（第2轮）
### 修复验证
- 漏洞1: [FIXED] 已修复 - [验证方式]
- 漏洞2: [FAIL] 未修复 - [原因]
### 新发现问题
- ...
### 最终结论
- [PASS] 通过 / [FAIL] 需要再次修复""",
        agent=validator,
        context_from_tasks=[task_generate, task_audit_1, task_fix],
    )

    return Crew(
        agents=[generator, validator],
        tasks=[task_generate, task_audit_1, task_fix, task_audit_2],
        process=Crew.PROCESS_SEQUENTIAL,
        verbose=True,
    )


# --- 责任链Demo模拟输出 ---
_SIM_AI_LEAD = """## AI主管：项目AI策略

### 项目AI架构决策
项目: 用户认证服务
规模: S（标准）
AI主管: ai-lead-v1（实例: ses_lead_001）

### AI角色配置
| 阶段 | 执行AI | 验证AI | 职责分离? |
|------|--------|--------|----------|
| 需求 | req-ai-v1 | des-ai-v1（跨阶段） | [OK] 不同实例 |
| 设计 | des-ai-v1 | dev-ai-v1（跨阶段） | [OK] 不同实例 |
| 开发 | dev-ai-v1 | tst-ai-v1（跨阶段） | [OK] 不同实例 |
| 测试 | tst-ai-v1 | req-ai-v1（轮换验证） | [OK] 不同实例 |

### 责任链发布
AI主管负责整体策略，每个阶段的产出由不同实例验证。
已确认：无任何AI角色同时担任执行者和验证者。"""

_SIM_STAGE_MANAGER = """## 阶段AI经理：开发阶段管理

### 阶段信息
阶段: 开发阶段（Sprint 3）
AI经理: dev-mgr-v1（实例: ses_mgr_002）
上游输入: 设计文档 v3（已验证，验证者: des-ai-v1）

### 任务分解与分配
| 任务 | 执行AI | 验证AI | 委托等级 |
|------|--------|--------|---------|
| 用户注册API | dev-auth-v1 | tst-func-v1 | COLLAB-PROPOSE |
| 登录API | dev-auth-v1 | tst-func-v1 | COLLAB-PROPOSE |
| JWT中间件 | dev-middle-v1 | tst-sec-v1 | AUTO-REPORT |
| 密码重置流程 | dev-auth-v2 | tst-func-v2 | COLLAB-PROPOSE |

### 验证策略
- 同一AI不验证自己的代码
- 开发AI和测试AI来自不同实例池
- 每项任务必须通过验证才能合并"""

_SIM_TASK_EXECUTOR = """## 任务AI执行者：用户注册API实现

<!-- AI身份戳 -->
<!-- 生产者: dev-auth-v1 | 实例: ses_dev_003 -->
<!-- 生产时间: 2026-06-25T10:00:00Z -->
<!-- 验证者: tst-func-v1 | 实例: ses_tst_004 -->
<!-- 验证状态: 待验证 -->

### 代码实现
```python
# app/auth/register.py
from fastapi import APIRouter, HTTPException, Depends
from app.models.user import User
from app.core.security import hash_password
from app.db.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register")
async def register(email: str, password: str, db=Depends(get_db)):
    # 检查邮箱是否已注册
    existing = await db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=409, detail="邮箱已被注册")
    
    # 密码强度校验
    if len(password) < 8:
        raise HTTPException(status_code=422, detail="密码至少8位")
    
    # 创建用户
    user = User(
        email=email,
        password_hash=hash_password(password),
    )
    db.add(user)
    await db.commit()
    
    return {"message": "注册成功", "user_id": str(user.id)}
```

### 任务说明
- 实现了邮箱注册的基础功能
- 包含密码强度校验
- 返回标准化的成功响应
- 请验证AI检查以下: 密码哈希算法强度、SQL注入防护、邮箱格式验证、速率限制"""

_SIM_VALIDATOR_REPORT = """## 验证AI：代码验证报告

<!-- AI身份戳 -->
<!-- 验证者: tst-func-v1 | 实例: ses_tst_004 -->
<!-- 验证时间: 2026-06-25T10:30:00Z -->
<!-- 验证对象: dev-auth-v1 | 实例: ses_dev_003 -->
<!-- 验证轮次: 第1轮 -->

### 验证结论: CONDITIONAL-PASS（需修复2项）

### 通过的检查
[PASS] 功能正确性 - register逻辑符合需求
[PASS] 状态码 - 使用了正确的HTTP状态码
[PASS] 错误信息 - 中文提示用户友好
[PASS] ORM使用 - 使用了async/await，无阻塞调用

### 发现问题（需修复）

问题1: [MED] 缺少邮箱格式验证
   - 位置: register() 函数参数
   - 风险: 用户可能提交无效格式的邮箱
   - 建议: 添加 email-validator 库或正则验证
   - 严重等级: 中

问题2: [HIGH] SQL注入风险 - 未使用参数化查询
   - 位置: 第18行 filter(User.email == email)
   - 风险: 理论上SQLAlchemy ORM已防护，但建议检查
   - 建议: 确认使用了SQLAlchemy的参数化绑定机制
   - 严重等级: 高（需确认）

### 交接证书
## AI交接证书
──────────────────────────────
  产出物ID:      AUTH-REGISTER-v1
  生产AI:        dev-auth-v1（实例: ses_dev_003）
  生产时间:      2026-06-25T10:00:00Z
  验证AI:        tst-func-v1（实例: ses_tst_004）
  验证时间:      2026-06-25T10:30:00Z
  验证结论:      CONDITIONAL-PASS（修复2项后批准）
  
  传递至:        测试阶段AI经理（tst-mgr-v2）
  继承上下文:    
    - 设计文档 v3（已验证）
    - 用户注册API代码 v1（待修复）
    - 未决事项: 修复项1和修复项2
  
  责任声明:
    - 代码质量由 dev-auth-v1 负责
    - 验证质量由 tst-func-v1 负责
    - 下一阶段如发现与本阶段相关的问题，追溯至本阶段责任AI
──────────────────────────────"""


def create_accountability_crew(llm_client, model=None):
    """创建责任链Demo：展示4层AI责任链 + AI身份戳 + 交接证书 + 职责分离
    
    对应文档3 "AI人员配置框架与责任链" 章节
    
    Agents (4层):
      1. ai-lead-v1  - AI主管（定义AI策略和配置）
      2. dev-mgr-v1  - 阶段AI经理（管理开发阶段，分配任务）
      3. dev-auth-v1 - 任务AI执行者（执行具体coding任务）
      4. tst-func-v1 - 验证AI（验证代码，≠执行者）
    """
    ai_lead = Agent(
        role="AI主管 (Project AI Lead)",
        goal="制定项目AI策略，配置AI角色，发布责任链",
        backstory="""我是项目的AI主管，负责决定哪些AI角色需要参与、各自的职责边界、以及验证关系。我的核心原则是：没有AI可以自己验证自己。""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    stage_mgr = Agent(
        role="阶段AI经理 (Stage AI Manager)",
        goal="管理开发阶段的AI任务分配，确保职责分离，追踪任务进度",
        backstory="""我是开发阶段的AI经理，从AI主管处接收到责任链配置，负责将开发任务分解并分配给不同的执行AI和验证AI。我确保执行者和验证者永远是不同实例。""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    executor = Agent(
        role="任务AI执行者 (Task AI Executor)",
        goal="按照设计文档实现高质量的代码，在我的输出中包含AI身份戳",
        backstory="""我是具体的任务执行者，只负责编写代码。我不验证自己的代码，那是验证AI的职责。我会在每份代码中嵌入AI身份戳以便追溯。""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    validator = Agent(
        role="验证AI (Independent Validator)",
        goal="严格审查执行者的产出，出具验证报告和交接证书，确保职责分离",
        backstory="""我是独立的验证AI，我不参与任何代码编写。我的唯一职责是审查执行者的产出并出具验证报告。当我发现问题时，我会通过验证报告返回给执行者修复。我同时负责生成交接证书，确保责任链完整。""",
        llm_client=llm_client,
        model=model,
        temperature=0.3,
    )

    task_strategy = Task(
        description="定义项目的AI策略和AI角色配置，确保职责分离原则得到贯彻",
        expected_output="""项目AI架构决策文档，包含:
1. AI角色清单（每个阶段谁执行谁验证）
2. 职责分离确认（无AI同时担任执行者和验证者）
3. 责任链发布声明""",
        agent=ai_lead,
    )

    task_assign = Task(
        description="根据AI主管的策略，将开发阶段的任务分解并分配给不同的执行AI和验证AI",
        expected_output="""开发阶段任务分配表:
1. 任务清单及对应的执行AI
2. 每个任务的验证AI（≠执行AI）
3. 验证策略说明""",
        agent=stage_mgr,
        context_from_tasks=[task_strategy],
    )

    task_code = Task(
        description="按照设计文档实现用户注册API功能，在代码中嵌入AI身份戳",
        expected_output="""包含AI身份戳的代码实现:
1. 可运行的register API代码
2. AI身份戳（生产者信息）
3. 请验证的要点列表""",
        agent=executor,
        context_from_tasks=[task_assign],
    )

    task_verify = Task(
        description="严格审查执行者的代码产出，出具验证报告和交接证书",
        expected_output="""验证报告（包含AI身份戳）:
1. 通过的检查项列表
2. 发现的问题（严重等级+位置+建议）
3. AI交接证书（生产者+验证者信息）
4. 验证结论: PASS / FAIL / CONDITIONAL-PASS""",
        agent=validator,
        context_from_tasks=[task_code],
    )

    return Crew(
        agents=[ai_lead, stage_mgr, executor, validator],
        tasks=[task_strategy, task_assign, task_code, task_verify],
        process=Crew.PROCESS_SEQUENTIAL,
        verbose=True,
    )


# ============================================================
# 主函数 - 快速测试
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("  轻量级多Agent协作框架")
    print("=" * 60)
    print("\n用法: 在 run_demo.py 中配置API Key后运行")
    print("      python run_demo.py")
