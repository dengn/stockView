# 企业微信数据打通 PoC

用最小成本验证「打通企业微信里的各种数据」。基于 **FastAPI + httpx**,核心是一套统一的鉴权与调用内核:

> `corpid + secret` 换 `access_token`(自动缓存、提前刷新、失效重试)→ 带 token 调用各域服务端接口。

把这层做扎实后,接入任何一类数据都只是加一个 endpoint;此外还提供一个**通用网关**,可直接调用任意企业微信服务端接口,无需改代码。

## 已打通的数据域

| 数据域 | 路由前缀 | 示例接口 | 所需凭证 / 权限 |
| --- | --- | --- | --- |
| 通用网关 | `/wecom/call` | 调用任意 `/cgi-bin/*` 接口 | 按 `secret_key` 选择 |
| 通讯录 | `/contacts` | 部门、成员、标签 | 通讯录同步 secret,或自建应用的通讯录读取权限 |
| 微盘 | `/wedrive` | 空间信息、文件列表 | 自建应用 + 微盘权限 |
| 文档 | `/wedoc` | 文档基础信息、在线文档内容 | 自建应用 + 文档权限 |
| 会议 | `/meeting` | 成员会议列表、会议详情 | 自建应用 + 会议权限 |
| 日历日程 | `/calendar` | 日历、日程、按日历取日程 | 自建应用 + 日历权限 |

所有接口的交互式文档见运行后的 `http://localhost:8000/docs`。

## 快速开始

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env        # 填入真实 corpid / secret

# 命令行联调:验证能换到 token 并试拉部门列表
python -m scripts.smoke_test

# 启动服务,浏览器打开 http://localhost:8000/docs
uvicorn app.main:app --reload
```

`GET /healthz` 可自检配置是否就绪。

## 通用网关用法

内核已托管 token,调用方只需给出业务路径与参数即可命中任意接口:

```sh
curl -X POST http://localhost:8000/wecom/call \
  -H 'Content-Type: application/json' \
  -d '{
        "method": "GET",
        "path": "/cgi-bin/department/list",
        "secret_key": "contacts"
      }'
```

POST 类接口把请求体放进 `body`,例如取日历下日程:

```sh
curl -X POST http://localhost:8000/wecom/call \
  -H 'Content-Type: application/json' \
  -d '{
        "path": "/cgi-bin/oa/schedule/get_by_calendar",
        "body": {"cal_id": "<日历ID>", "offset": 0, "limit": 100}
      }'
```

## 凭证与 secret 说明

- `WECOM_APP_SECRET`:自建应用 Secret,用于微盘/文档/会议/日历等接口。
- `WECOM_CONTACTS_SECRET`:通讯录同步 Secret;留空则回退到 `APP_SECRET`(前提是自建应用已被授予通讯录读取权限)。
- token 按 secret 分别缓存,所以两套 secret 互不影响、可并存。

## 设计要点

- **token 管理**:按 secret 缓存,过期前 5 分钟提前刷新;命中 `40014/42001`(token 失效)时强制刷新并重试一次;并发请求用按 secret 的锁 + 双重检查,避免重复换取。
- **错误透传**:企业微信返回 `errcode != 0` 时抛 `WeComError`,统一转成 HTTP 502 并带上原始 `errcode/errmsg`,联调时能直接看到上游报错。
- **网关防护**:通用网关限制 `path` 必须以 `/cgi-bin/` 开头,避免被用来请求企业微信以外的主机。

## 注意事项

- 这是 PoC,FastAPI 侧未加访问鉴权,请勿直接暴露公网;`.env` 已被 gitignore,切勿提交真实凭证。
- 部分接口字段以企业微信官方文档为准(如 `wedrive`/`wedoc` 的参数随版本调整);若内置 endpoint 与最新文档不符,可直接用 `/wecom/call` 通用网关调用。
- 通讯录 `user/list` 在部分企业已被收敛,若返回权限错误,可改用 `/cgi-bin/user/list_id` 配合 `/cgi-bin/user/get`(走通用网关即可)。
```
