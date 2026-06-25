# CI/CD 配置指南

## 按模型的CI/CD配置

### 模型-L: 最小CI/CD

```
触发: 推送到main分支
流水线:
  Step 1: Lint (ESLint/Ruff)
  Step 2: Test (pytest/jest)
  Step 3: Build (打包)
  总时间: < 5分钟

部署: 手动触发 → 直接部署到生产
回滚: git revert + 重部署
```

### 模型-S: 标准CI/CD

```
触发: PR创建 + 推送main
流水线:
  Step 1: Lint + 格式化检查 (3分钟)
  Step 2: 单元测试 + 覆盖率 (8分钟)
  Step 3: 构建 + 制品打包 (3分钟)
  Step 4: 安全扫描依赖 (2分钟)
  Step 5: 部署到预发布 (5分钟)
  总时间: < 20分钟

部署: 自动部署到预发布 → 手动确认 → 部署生产
回滚: CI/CD回滚按钮
```

### 模型-R: 完整CI/CD

```
触发: PR创建 + 推送develop + 推送main
流水线:
  PR阶段:
    Step 1: Lint + 类型检查
    Step 2: 单元测试 (全量) + 覆盖率 (≥90%强制)
    Step 3: SAST安全扫描
    Step 4: 依赖漏洞扫描
    Step 5: 构建验证

  预发布阶段 (合并到main后自动触发):
    Step 1: 集成测试
    Step 2: E2E测试 (关键流程)
    Step 3: 性能测试 (基线对比)
    Step 4: DAST安全扫描
    Step 5: 容器镜像签名

  生产发布阶段:
    Step 1: 金丝雀部署 (5%流量, 观察10分钟)
    Step 2: 自动回滚触发 (如果错误率上升)
    Step 3: 全量部署 (滚动更新)
    Step 4: 发布后监控 (15分钟)
```

## 配置文件示例

### GitHub Actions (Python项目)

```yaml
# .github/workflows/ci.yml
name: CI

on:
  pull_request:
    branches: [main, develop]
  push:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install ruff
      - run: ruff check .

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - run: pip install pytest pytest-cov
      - run: pytest --cov=. --cov-fail-under=80 tests/

  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - run: pip install bandit safety
      - run: bandit -r . -f json -o bandit-report.json
      - run: safety check -r requirements.txt

  build:
    runs-on: ubuntu-latest
    needs: [lint, test, security]
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t myapp:${{ github.sha }} .
      - run: docker tag myapp:${{ github.sha }} myapp:latest
```

### GitLab CI (多环境部署)

```yaml
# .gitlab-ci.yml
stages:
  - lint
  - test
  - build
  - deploy-staging
  - deploy-production

variables:
  DOCKER_IMAGE: $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA

lint:
  stage: lint
  script:
    - ruff check .

test:
  stage: test
  script:
    - pytest --cov=. --cov-report=term tests/

build:
  stage: build
  script:
    - docker build -t $DOCKER_IMAGE .
    - docker push $DOCKER_IMAGE

deploy-staging:
  stage: deploy-staging
  script:
    - kubectl set image deployment/myapp-staging myapp=$DOCKER_IMAGE
  environment: staging
  only:
    - main

deploy-production:
  stage: deploy-production
  script:
    - kubectl set image deployment/myapp-production myapp=$DOCKER_IMAGE
  environment: production
  when: manual
  only:
    - tags
```

## 环境管理策略

```
模型-L:
  开发环境 → 生产环境（2环境）
  环境配置: .env文件

模型-S:
  开发环境 → 测试环境 → 预发布环境 → 生产环境（4环境）
  环境配置: 环境变量 + CI/CD传入

模型-R:
  开发环境 → 测试环境 → 集成环境 → 预发布环境 → 蓝绿生产（5+环境）
  环境配置: Kubernetes ConfigMap/Secret + Vault
```

## CI/CD 安全配置

```
密钥管理:
  □ API密钥/密码存储在CI/CD Secret中（不在代码库）
  □ 使用 Vault / AWS Secrets Manager 管理密钥
  □ 轮换密钥至少每90天一次

制品安全:
  □ 容器镜像签名 (cosign)
  □ 制品完整性校验 (SHA256)
  □ 依赖缓存隔离（防止缓存投毒）
```
