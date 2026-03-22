FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# Install uv for dependency and task management.
USER vscode
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

ENV PATH="/home/vscode/.cargo/bin:${PATH}"
