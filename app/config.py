from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """从环境变量 / .env 读取企业微信配置。变量名带 WECOM_ 前缀。"""

    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="WECOM_", extra="ignore"
    )

    corp_id: str = ""
    # 自建应用 Secret:用于 微盘 / 文档 / 会议 / 日历 等接口
    app_secret: str = ""
    # 通讯录同步 Secret:读取通讯录用。留空则回退到 app_secret
    # (前提是自建应用已被授予通讯录读取权限)
    contacts_secret: str = ""
    base_url: str = "https://qyapi.weixin.qq.com"

    @property
    def secrets(self) -> dict[str, str]:
        """数据域 -> secret 的映射,供 WeComClient 按需取 token。"""
        return {
            "app": self.app_secret,
            "contacts": self.contacts_secret or self.app_secret,
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
