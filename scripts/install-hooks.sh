#!/usr/bin/env bash
# Установить git-хук pre-commit с домашним каталогом внутри проекта.
#
# Зачем: pre-commit по умолчанию держит окружения хуков в `~/.cache/pre-commit`.
# В агентских песочницах домашний кеш бывает доступен только на чтение, и
# коммит падает с `Read-only file system: /home/<user>/.cache/pre-commit`
# ещё до проверок. Тогда агент либо обходит хук (`--no-verify`), либо
# останавливается — оба варианта плохи.
#
# Решение: хук сам выставляет `PRE_COMMIT_HOME` в `<repo>/.cache/pre-commit`.
# Каталог в .gitignore, окружения переустанавливаются при первом коммите.
#
#   scripts/install-hooks.sh            — поставить/обновить хук
#   scripts/install-hooks.sh --check    — только сказать, что стоит сейчас
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HOOK="$ROOT/.git/hooks/pre-commit"
CACHE="$ROOT/.cache/pre-commit"

if [ "${1:-}" = "--check" ]; then
  if [ -f "$HOOK" ] && grep -q "PRE_COMMIT_HOME" "$HOOK"; then
    echo "hooks: установлены (PRE_COMMIT_HOME внутри проекта)"
  elif [ -f "$HOOK" ]; then
    echo "hooks: стоят стандартные pre-commit (кеш в ~/.cache) — запустите make hooks"
  else
    echo "hooks: не установлены"
  fi
  exit 0
fi

mkdir -p "$ROOT/.git/hooks" "$CACHE"
cat > "$HOOK" <<'HOOK_BODY'
#!/usr/bin/env bash
# Установлен scripts/install-hooks.sh: pre-commit с кешем внутри проекта.
# Переустановить: make hooks. Удалить: rm .git/hooks/pre-commit
ROOT="$(git rev-parse --show-toplevel)"
export PRE_COMMIT_HOME="$ROOT/.cache/pre-commit"
if [ -x "$ROOT/.venv/bin/python" ]; then
  exec "$ROOT/.venv/bin/python" -m pre_commit run --hook-stage pre-commit "$@"
fi
exec python3 -m pre_commit run --hook-stage pre-commit "$@"
HOOK_BODY
chmod +x "$HOOK"
echo "hooks: установлены, PRE_COMMIT_HOME=$CACHE"
