terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "5.19.0"
    }
  }
}

provider "google" {
  credentials = file("../key.json") 
  project     = var.project_id
  region      = var.region
}

resource "google_storage_bucket" "raw_data_bucket" {
  name          = var.gcs_bucket_name
  location      = var.location
  storage_class = var.gcs_storage_class
  force_destroy = true 

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "Delete"
    }
  }
}

resource "google_bigquery_dataset" "stg_dataset" {
  dataset_id = var.bq_dataset_id
  location   = var.location
  
  default_table_expiration_ms = 30 * 24 * 60 * 60 * 1000 
}