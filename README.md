# BioAgent 应用市场（专家 / 技能 / 连接器）

独立部署的能力市场：开发者注册登录后上传专家包/技能包/连接器，用户浏览、详情页安装与分享。与主平台（bioagent）的安装链打通（hub 兼容端点）。

## 架构

```
biomarket/
├── backend/      # FastAPI :8030（目录/下载 hub 兼容、开发者认证与作品管理、管理 CRUD）
├── frontend/     # 门户 :5194（浏览/搜索/详情/安装/分享）
├── developer/    # 开发者后台 :5195（注册/登录/发布/上传安装包/我的作品）
├── admin/        # 管理后台 :5196（admin/biomarket_admin123，四表管理 + 停用/启用）
└── docker-compose.yml   # 完全独立：自带 postgres（:5434，库 biomarket）+ minio（:9004/:9005，bucket biomarket）
```

## 外网地址

- 门户：https://biomarket.7otech.com/
- 开发者后台：https://biomarket-console.7otech.com/
- 管理后台：https://biomarket-admin.7otech.com/（admin/biomarket_admin123）
- 安装/分享链接拼接待办：`BIOMARKET_PUBLIC_URL` 默认已指门户域名；门户「开发者入驻」按钮按域名自动指 biomarket-console.7otech.com（VITE_DEV_CONSOLE_URL 可覆盖）

# 启动

```bash
cd biomarket
cp .env.example .env                  # 可选：全部变量有开发默认值，生产按需修改（SMTP/JWT/管理员密码）
docker compose up -d --build          # 首次（构建后端镜像）
docker compose restart biomarket-backend # 改后端代码（代码挂载即生效）
cd frontend && npm run build          # 改门户前端（developer/admin 同理）
```

后端配置统一走 `app/core/config.py`（pydantic-settings）：环境变量优先，本地开发可放 `backend/.env`。

## 数据模型

- **developers**：username（唯一登录名）/nickname/real_name/password_hash/bio/email/website/phone/registered_at/last_login_at/status（1 正常 10 停用）
- **experts**：name/description/tags[]/domain/version/usage_count/developer_id/developer_name/sample_prompts[]/install_url/expert_type（1 专家 2 专家团）/price/status + slug（唯一）+ package_object（MinIO 包）
- **skills**：同专家（无 expert_type）
- **connectors**：同上 + config JSON
- 公共：id/created_at/updated_at；admins 表为管理后台账号（启动种子，env `BIOMARKET_ADMIN_USERNAME/PASSWORD`）

## 关键端点

- 门户：`GET /api/v1/catalog/{experts|skills|connectors}`（q/domain/tag/分页，仅正常状态）、`GET /api/v1/catalog/{kind}/{slug}`
- 下载：`GET /api/v1/download?slug=`（usage_count+1）、`GET /api/v1/skills/{slug}`（hub 元数据兼容）
- 开发者：`POST /developers/register|login`、`GET/PUT /developers/me`、`GET /dev/items`、`POST/PUT/DELETE /dev/{kind}[/{id}]`、`POST /dev/{kind}/{id}/package`（zip ≤50MB）
- 管理：`POST /admin/login`、`GET /admin/{table}`、`PATCH /admin/{table}/{id}/status`、`PUT/DELETE /admin/{table}/{id}`

## 与主平台安装链打通

bioagent 的 `install_skill` / `/experiments/install` 安装链（`services/expert_install.py`）的 hub 地址经 env `SKILL_HUB_BASE` 可覆盖（默认 `https://clawhub.ai`）。指向本市场门户地址后，对话里说「安装技能 <slug>」即从市场下载安装（专家包/技能包自动识别）：

```bash
# 主栈 .env（注意：填门户源地址，不带 /api/v1）
SKILL_HUB_BASE=https://biomarket.7otech.com   # 生产
# 本机联调（主栈容器经宿主回环访问市场门户）
SKILL_HUB_BASE=http://host.docker.internal:5194
```

市场包结构约定同主平台：技能包含 `SKILL.md`；专家包含 `plugin.json`（agents/expertType/members）或 `agents/*.md` 或 `EXPERT.md`。
# biomarket
