"""命令行联调脚本:验证凭证能换到 token,并试拉一次通讯录部门列表。

用法:
    python -m scripts.smoke_test
依赖 .env 中已配置 WECOM_CORP_ID / WECOM_APP_SECRET(及可选 WECOM_CONTACTS_SECRET)。
"""

import asyncio

from app.client import WeComClient, WeComError
from app.config import get_settings


async def main() -> None:
    settings = get_settings()
    if not settings.corp_id or not settings.app_secret:
        print("× 未配置 WECOM_CORP_ID / WECOM_APP_SECRET,请先复制 .env.example 为 .env 并填写")
        return

    client = WeComClient(settings)
    try:
        token = await client._get_token(settings.secrets["app"])
        print(f"√ 取到 access_token(app),长度 {len(token)}")

        try:
            data = await client.get("/cgi-bin/department/list", secret_key="contacts")
            depts = data.get("department", [])
            print(f"√ 通讯录部门数:{len(depts)}")
            for d in depts[:5]:
                print(f"  - [{d.get('id')}] {d.get('name')}")
        except WeComError as e:
            print(f"! 通讯录读取失败(可能缺少权限):errcode={e.errcode} {e.errmsg}")
    except WeComError as e:
        print(f"× 换取 token 失败:errcode={e.errcode} {e.errmsg}")
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
