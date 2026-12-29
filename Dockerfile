# syntax=docker/dockerfile:1.7@sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e

ARG PYTHON_IMAGE=python:3.12-slim-bookworm@sha256:d50fb7611f86d04a3b0471b46d7557818d88983fc3136726336b2a4c657aa30b
ARG UV_IMAGE=ghcr.io/astral-sh/uv:0.11.23@sha256:d0a0a753ab981624b49c97abc98821c1c09f4ca69d1ef5cee69c501be3d88479

FROM ${UV_IMAGE} AS uv

FROM ${PYTHON_IMAGE} AS build-base

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

COPY --from=uv /uv /uvx /usr/local/bin/
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src
COPY .agents/skills ./.agents/skills
COPY prompts ./prompts

FROM build-base AS cli-builder
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --no-group docs

FROM build-base AS generator-builder
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --no-group docs --extra mcp

FROM build-base AS trino-builder
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --no-group docs --extra mcp --extra trino

FROM ${PYTHON_IMAGE} AS runtime-base

# The pinned base predates these Bookworm security updates. Fail the build
# if a fixed package cannot be installed; keep the scanner enabled.
RUN apt-get update \
    && apt-get -o Acquire::Retries=0 install -y --no-install-recommends --only-upgrade \
        apt=2.6.2 libapt-pkg6.0=2.6.2 \
        libpcre2-8-0=10.42-1+deb12u2 perl-base=5.36.0-7+deb12u4 \
        libssl3=3.0.22-1~deb12u2 openssl=3.0.22-1~deb12u2 \
        libpam-modules=1.5.2-6+deb12u3 libpam-modules-bin=1.5.2-6+deb12u3 \
        libpam-runtime=1.5.2-6+deb12u3 libpam0g=1.5.2-6+deb12u3 \
        login=1:4.13.1+dfsg1-0+deb12u1 passwd=1:4.13.1+dfsg1-0+deb12u1 \
        libzstd1=1.5.4+dfsg2-5+deb12u1 \
        zlib1g=1:1.2.13.dfsg-1+deb12u1 \
        bsdutils=1:2.38.1-5+deb12u4 \
        libblkid1=2.38.1-5+deb12u4 \
        libmount1=2.38.1-5+deb12u4 \
        libsmartcols1=2.38.1-5+deb12u4 \
        libuuid1=2.38.1-5+deb12u4 \
        mount=2.38.1-5+deb12u4 \
        util-linux=2.38.1-5+deb12u4 \
        util-linux-extra=2.38.1-5+deb12u4 \
        libc-bin=2.36-9+deb12u15 \
        libc6=2.36-9+deb12u15 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' apt)" ge 2.6.2 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libapt-pkg6.0)" ge 2.6.2 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libpcre2-8-0)" ge 10.42-1+deb12u2 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' perl-base)" ge 5.36.0-7+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libssl3)" ge 3.0.22-1~deb12u2 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' openssl)" ge 3.0.22-1~deb12u2 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libpam-modules)" ge 1.5.2-6+deb12u3 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libpam-modules-bin)" ge 1.5.2-6+deb12u3 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libpam-runtime)" ge 1.5.2-6+deb12u3 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libpam0g)" ge 1.5.2-6+deb12u3 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' login)" ge 1:4.13.1+dfsg1-0+deb12u1 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' passwd)" ge 1:4.13.1+dfsg1-0+deb12u1 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libzstd1)" ge 1.5.4+dfsg2-5+deb12u1 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' zlib1g)" ge 1:1.2.13.dfsg-1+deb12u1 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' bsdutils)" ge 1:2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libblkid1)" ge 2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libmount1)" ge 2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libsmartcols1)" ge 2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libuuid1)" ge 2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' mount)" ge 2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' util-linux)" ge 2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' util-linux-extra)" ge 2.38.1-5+deb12u4 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libc-bin)" ge 2.36-9+deb12u15 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libc6)" ge 2.36-9+deb12u15 \
    && rm -rf /var/lib/apt/lists/*

ARG APP_VERSION
ARG VCS_REF=unknown
ARG SOURCE_URL=https://github.com/wa-pis/agent-paranoid-android

RUN test -n "${APP_VERSION}"

LABEL org.opencontainers.image.title="Agent Paranoid Android" \
      org.opencontainers.image.description="Safety-first synthetic test data generation agent" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.source="${SOURCE_URL}" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.version="${APP_VERSION}"

ENV HOME=/home/agent \
    PATH=/app/.venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN groupadd --gid 65532 agent \
    && useradd --no-log-init --uid 65532 --gid 65532 \
        --home-dir /home/agent --create-home --shell /usr/sbin/nologin agent \
    && install -d -o 65532 -g 65532 -m 0700 /workspace /audit

WORKDIR /workspace
USER 65532:65532
STOPSIGNAL SIGTERM

FROM runtime-base AS cli
COPY --from=cli-builder --chown=65532:65532 /app/.venv /app/.venv
ENV TEST_DATA_AGENT_CONTAINER_TARGET=cli
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD ["python", "-m", "test_data_agent.container_health", "cli"]
ENTRYPOINT ["test-data-agent"]

FROM runtime-base AS generator-mcp
COPY --from=generator-builder --chown=65532:65532 /app/.venv /app/.venv
ENV TEST_DATA_AGENT_CONTAINER_TARGET=generator-mcp \
    TEST_DATA_AGENT_WORKSPACE_ROOT=/workspace
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD ["python", "-m", "test_data_agent.container_health", "generator-mcp"]
ENTRYPOINT ["test-data-agent-mcp-generator"]

FROM runtime-base AS trino-mcp
COPY --from=trino-builder --chown=65532:65532 /app/.venv /app/.venv
ENV TEST_DATA_AGENT_CONTAINER_TARGET=trino-mcp
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD ["python", "-m", "test_data_agent.container_health", "trino-mcp"]
ENTRYPOINT ["test-data-agent-mcp-trino"]
