REPO=$PWD
(cd / && git config --file $REPO/.git/config core.worktree ..)
git config --global --add safe.directory $REPO
git config core.fileMode false
git config core.autocrlf input
git config credential.useHtttpPath true
git config core.editor "code --wait"

git config --global user.name "${GIT_USER_NAME}"
git config --global user.email "${GIT_USER_EMAIL}"
gh auth login --with-token "${GITHUB_ACCESS_TOKEN}"

if ! command -v uv &> /dev/null
then
    pip install --user uv
fi

export UV_LINK_MODE=copy
uv venv .venv --clear
source .venv/bin/activate

uv pip install --upgrade pip setuptools wheel
uv sync
uv pip install pre-commit
pre-commit install --install-hooks

PYTHON_PATH="$REPO/.venv/bin/python"
mkdir -p .vscode
cat <<EOF > .vscode/settings.json
{
    "python.defaultInterpreterPath": "${PYTHON_PATH}"
}
EOF

PYTHONPATH_EXPORT="export PYTHONPATH=\"$REPO/src\${PYTHONPATH:+:\${PYTHONPATH}}\""
if ! grep -qF "PYTHONPATH=\"$REPO/src" ~/.bashrc 2>/dev/null; then
    echo "$PYTHONPATH_EXPORT" >> ~/.bashrc
fi
