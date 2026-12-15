"""邮件服务：SMTP SSL 465（腾讯企业邮），环境变量驱动。

用途：开发者注册欢迎信、忘记密码验证码、管理员重置开发者密码通知、
后台「邮件配置」页测试发送、系统错误告警（ERROR_NOTIFY_TO）。
"""

from __future__ import annotations

import logging
import os
import smtplib
from email.header import Header
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)

SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.exmail.qq.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "465"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
SMTP_FROM = os.environ.get("SMTP_FROM", SMTP_USER)
ERROR_NOTIFY_TO = os.environ.get("ERROR_NOTIFY_TO", "")


def smtp_config_dict() -> dict:
    """配置展示（密码脱敏）。"""
    return {
        "host": SMTP_HOST,
        "port": SMTP_PORT,
        "user": SMTP_USER,
        "from": SMTP_FROM,
        "notify_to": ERROR_NOTIFY_TO,
        "password_set": bool(SMTP_PASS),
        "enabled": bool(SMTP_HOST and SMTP_USER and SMTP_PASS),
    }


def send_mail(to: str | list[str], subject: str, text: str) -> bool:
    """发送纯文本邮件；失败记日志返回 False（best-effort，不阻断业务）。"""
    if not (SMTP_HOST and SMTP_USER and SMTP_PASS):
        logger.warning("SMTP 未配置完整，跳过发信: %s", subject)
        return False
    recipients = [to] if isinstance(to, str) else list(to)
    msg = MIMEText(text, "plain", "utf-8")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = SMTP_FROM
    msg["To"] = ", ".join(recipients)
    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20) as smtp:
            smtp.login(SMTP_USER, SMTP_PASS)
            smtp.sendmail(SMTP_FROM, recipients, msg.as_string())
        logger.info("mail sent: %s → %s", subject, recipients)
        return True
    except Exception:
        logger.error("mail send failed: %s → %s", subject, recipients, exc_info=True)
        return False
