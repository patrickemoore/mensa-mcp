#!/usr/bin/env bash
# One-time setup of the Google Cloud project for the public mensa-mcp instance.
# Run it in Cloud Shell (https://shell.cloud.google.com) as the billing account admin:
#   bash gcp-bootstrap.sh PROJECT_ID [BILLING_ACCOUNT_ID]
# It creates the project if needed, links billing (your first open billing account by
# default), makes the OpenTofu state bucket, and lets GitHub Actions in this repository
# deploy: CI on pushes to main, and manual runs of the Ops workflow. Nothing else can
# use that access. Undo: delete the project (gcloud projects delete PROJECT_ID).
set -euo pipefail
P=$1
BA=${2:-$(gcloud billing accounts list --filter=open=true --format='value(name)' --limit=1)}
BA=${BA#billingAccounts/}
REPO=patrickemoore/mensa-mcp
POOL=mensa-mcp-ops
SA="mensa-mcp-ops@$P.iam.gserviceaccount.com"

gcloud projects describe "$P" >/dev/null 2>&1 || gcloud projects create "$P" --name="mensa-mcp"
gcloud billing projects link "$P" --billing-account="$BA" >/dev/null
N=$(gcloud projects describe "$P" --format='value(projectNumber)')
gcloud services enable cloudresourcemanager.googleapis.com serviceusage.googleapis.com \
  storage.googleapis.com iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com \
  cloudbilling.googleapis.com --project="$P"

# Google Workspace organizations often restrict IAM grants to their own domain, which
# refuses the grant that lets Cloud Billing publish budget updates. Allow it in this
# project only; this fails harmlessly for personal accounts without an organization.
if gcloud projects describe "$P" --format='value(parent.type)' | grep -q organization; then
  gcloud services enable orgpolicy.googleapis.com --project="$P"
  printf 'name: projects/%s/policies/iam.allowedPolicyMemberDomains\nspec:\n  rules:\n  - allowAll: true\n' \
    "$P" > /tmp/drs.yaml
  gcloud org-policies set-policy /tmp/drs.yaml --billing-project="$P" ||
    echo "Could not relax domain restricted sharing; the budget may need an org admin."
fi

# State bucket in us-central1, inside the always-free Cloud Storage tier.
B="gs://$P-tofu-state"
gcloud storage buckets describe "$B" >/dev/null 2>&1 ||
  gcloud storage buckets create "$B" --project="$P" --location=us-central1 \
    --uniform-bucket-level-access --public-access-prevention
gcloud storage buckets update "$B" --versioning >/dev/null

gcloud iam workload-identity-pools describe "$POOL" --location=global --project="$P" >/dev/null 2>&1 || {
  gcloud iam workload-identity-pools create "$POOL" --location=global --project="$P"
  gcloud iam workload-identity-pools providers create-oidc github \
    --location=global --workload-identity-pool="$POOL" --project="$P" \
    --issuer-uri=https://token.actions.githubusercontent.com \
    --attribute-mapping=google.subject=assertion.sub,attribute.repository=assertion.repository \
    --attribute-condition="assertion.repository=='$REPO' && ((assertion.event_name=='workflow_dispatch' && assertion.job_workflow_ref.startsWith('$REPO/.github/workflows/ops.yml@')) || (assertion.event_name=='push' && assertion.ref=='refs/heads/main' && assertion.job_workflow_ref.startsWith('$REPO/.github/workflows/ci.yml@')))"
}
gcloud iam service-accounts describe "$SA" --project="$P" >/dev/null 2>&1 ||
  gcloud iam service-accounts create mensa-mcp-ops --project="$P" --display-name="mensa-mcp deploys"
gcloud iam service-accounts add-iam-policy-binding "$SA" --project="$P" --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/$N/locations/global/workloadIdentityPools/$POOL/attribute.repository/$REPO" >/dev/null
gcloud projects add-iam-policy-binding "$P" --member="serviceAccount:$SA" \
  --role=roles/owner --condition=None >/dev/null
# Budgets live on the billing account; billing.user lets a deploy relink billing
# after the cap has unlinked it.
for r in billing.user billing.costsManager; do
  gcloud billing accounts add-iam-policy-binding "$BA" --member="serviceAccount:$SA" --role="roles/$r" >/dev/null
done
echo "Done. Project $P, number $N"
