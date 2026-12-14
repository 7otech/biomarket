# BioAgent 应用市场后端镜像：精简依赖镜像（代码经卷挂载，改代码 restart 即生效）
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 阿里云 PyPI 镜像主源 + 官方兜底重试（与主项目 Dockerfile 同风格）
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ || true

WORKDIR /app

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    || pip install --no-cache-dir -i https://pypi.org/simple -r /tmp/requirements.txt

# curl 供 healthcheck 使用
RUN (sed -i 's|deb.debian.org|mirrors.aliyun.com|g' /etc/apt/sources.list.d/debian.sources 2>/dev/null || true) \
    && (apt-get update && apt-get install -y --no-install-recommends curl \
        || (sed -i 's|mirrors.aliyun.com|deb.debian.org|g' /etc/apt/sources.list.d/debian.sources; apt-get update && apt-get install -y --no-install-recommends curl)) \
    && rm -rf /var/lib/apt/lists/*

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
