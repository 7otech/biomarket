"""邮件服务：SMTP SSL 465（腾讯企业邮），配置走 app.core.config.settings。

用途：开发者注册欢迎信、忘记密码验证码、管理员重置开发者密码通知、
后台「邮件配置」页测试发送、系统错误告警（ERROR_NOTIFY_TO）。

smtplib 为同步阻塞库：async 端点一律用 send_mail_async（线程池执行，不阻塞事件循环）。
"""

from __future__ import annotations

import logging
import smtplib
from email.header import Header
from email.mime.text import MIMEText

from starlette.concurrency import run_in_threadpool

from app.core.config import settings

logger = logging.getLogger(__name__)


def smtp_config_dict() -> dict:
    """配置展示（密码脱敏）。"""
    return {
        "host": settings.smtp_host,
        "port": settings.smtp_port,
        "user": settings.smtp_user,
        "from": settings.smtp_from or settings.smtp_user,
        "notify_to": settings.error_notify_to,
        "password_set": bool(settings.smtp_pass),
        "enabled": bool(settings.smtp_host and settings.smtp_user and settings.smtp_pass),
    }


def send_mail(to: str | list[str], subject: str, text: str) -> bool:
    """发送纯文本邮件（同步）；失败记日志返回 False（best-effort，不阻断业务）。"""
    if not (settings.smtp_host and settings.smtp_user and settings.smtp_pass):
        logger.warning("SMTP 未配置完整，跳过发信: %s", subject)
        return False
    sender = settings.smtp_from or settings.smtp_user
    recipients = [to] if isinstance(to, str) else list(to)
    msg = MIMEText(text, "plain", "utf-8")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    try:
        with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, timeout=20) as smtp:
            smtp.login(settings.smtp_user, settings.smtp_pass)
            smtp.sendmail(sender, recipients, msg.as_string())
        logger.info("mail sent: %s → %s", subject, recipients)
        return True
    except Exception:
        logger.error("mail send failed: %s → %s", subject, recipients, exc_info=True)
        return False


async def send_mail_async(to: str | list[str], subject: str, text: str) -> bool:
    """async 端点专用：线程池发信，不阻塞事件循环。"""
    return await run_in_threadpool(send_mail, to, subject, text)
