terraform {
  required_version = ">= 1.11"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 8.12"
    }
  }

  # State lives in a versioned GCS bucket in the project; pass it at init time:
  # tofu init -backend-config=bucket=PROJECT_ID-tofu-state
  backend "gcs" {
    prefix = "mensa-mcp"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region

  # The budget API needs a quota project when called with user credentials.
  billing_project       = var.project_id
  user_project_override = true
}
