#!/usr/bin/env bash
# Destrói tudo (o bucket é esvaziado e removido pelo provisioner). Rode ao FIM de cada sessão.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../infra"
terraform destroy -auto-approve
date
