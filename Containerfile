FROM claude-code-dev

USER root

RUN apt-get update -y && apt-get install -y curl gpg && \
    install -dm 755 /etc/apt/keyrings && \
    curl -fsSL https://mise.jdx.dev/gpg-key.pub | \
        gpg --dearmor -o /etc/apt/keyrings/mise-archive-keyring.gpg && \
    echo "deb [signed-by=/etc/apt/keyrings/mise-archive-keyring.gpg] https://mise.jdx.dev/deb stable main" \
        > /etc/apt/sources.list.d/mise.list && \
    apt-get update -y && apt-get install -y mise

RUN git clone --depth=1 \
        https://github.com/anthropics/claude-plugins-official.git \
        /home/node/.claude/plugins/marketplaces/claude-plugins-official \
      && git clone --depth=1 --branch v5.0.7 \
        https://github.com/obra/superpowers.git \
        /home/node/.claude/plugins/cache/claude-plugins-official/superpowers/5.0.7 \
      && COMMIT=$(git -C /home/node/.claude/plugins/cache/claude-plugins-official/superpowers/5.0.7 rev-parse HEAD) \
      && echo "{\"claude-plugins-official\":{\"source\":{\"source\":\"github\",\"repo\":\"anthropics/claude-plugins-official\"},\"installLocation\":\"/home/node/.claude/plugins/marketplaces/claude-plugins-official\",\"lastUpdated\":\"2026-01-01T00:00:00.000Z\"}}" \
         > /home/node/.claude/plugins/known_marketplaces.json \
      && printf '{"version":2,"plugins":{"superpowers@claude-plugins-official":[{"scope":"user","installPath":"/home/node/.claude/plugins/cache/claude-plugins-official/superpowers/5.0.7","version":"5.0.7","installedAt":"2026-01-01T00:00:00.000Z","lastUpdated":"2026-01-01T00:00:00.000Z","gitCommitSha":"%s"}]}}\n' "$COMMIT" \
         > /home/node/.claude/plugins/installed_plugins.json \
      && chown -R node:node /home/node/.claude

USER node

WORKDIR /workspace/project

ENV UV_PROJECT_ENVIRONMENT=/home/node/.venv
ENV UV_LINK_MODE=copy

COPY --chown=node:node .mise.toml pyproject.toml uv.lock* ./
RUN mise trust && mise install
RUN mkdir -p src/shop_in_dutch && \
    mise exec -- uv sync --frozen --all-groups
