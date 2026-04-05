FROM claude-code-dev

USER root

RUN apt-get update -y && apt-get install -y curl gpg && \
    install -dm 755 /etc/apt/keyrings && \
    curl -fsSL https://mise.jdx.dev/gpg-key.pub | \
        gpg --dearmor -o /etc/apt/keyrings/mise-archive-keyring.gpg && \
    echo "deb [signed-by=/etc/apt/keyrings/mise-archive-keyring.gpg] https://mise.jdx.dev/deb stable main" \
        > /etc/apt/sources.list.d/mise.list && \
    apt-get update -y && apt-get install -y mise

USER node

WORKDIR /workspace/project

ENV UV_PROJECT_ENVIRONMENT=/home/node/.venv
ENV UV_LINK_MODE=copy

COPY --chown=node:node .mise.toml pyproject.toml uv.lock* ./
RUN mise trust && mise install
RUN mkdir -p src/shop_in_dutch && \
    mise exec -- uv sync --frozen --all-groups
