variable "project_id" {
  description = "Google Cloud project that hosts the public instance."
  type        = string
}

variable "billing_account" {
  description = "Billing account ID linked to the project (gcloud billing accounts list), used for the budget."
  type        = string
}

variable "region" {
  description = "Region for Cloud Run and the image cache. Zurich by default."
  type        = string
  default     = "europe-west6"
}

variable "image" {
  description = "Container image on ghcr.io, pulled through an Artifact Registry remote repository."
  type        = string
  # Deploys pass the exact image by digest; this default only serves manual applies.
  default = "patrickemoore/mensa-mcp:main"
}

variable "budget_amount" {
  description = "Hard monthly limit in the billing account's currency. Emails at 50 and 90 percent; at 100 percent the service unlinks billing, which stops the project."
  type        = number
  default     = 5
}
