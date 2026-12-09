#!/usr/bin/env bash
# Applies infra/ to one project: bash scripts/deploy.sh PROJECT_ID [IMAGE]
# Needs gcloud and tofu signed in with rights on the project and its billing account
# (CI and the Ops workflow get them from scripts/gcp-bootstrap.sh).
set -euo pipefail
P=$1
IMAGE=${2:-patrickemoore/mensa-mcp:main}
BA=$(gcloud billing projects describe "$P" --format='value(billingAccountName)')
BA=${BA#billingAccounts/}
if [[ -z $BA ]]; then
  echo "::error::Billing is not linked to $P (the budget cap may have fired); relink it first."
  exit 1
fi
[[ -n ${GITHUB_ACTIONS:-} ]] && echo "::add-mask::$BA"
cd "$(dirname "$0")/../infra"
tofu init -input=false -lockfile=readonly -backend-config="bucket=$P-tofu-state"
tofu apply -input=false -auto-approve \
  -var "project_id=$P" -var "billing_account=$BA" -var "image=$IMAGE"
