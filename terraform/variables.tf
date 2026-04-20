variable "project_id" {
  description = "Project ID"
  type        = string
  default     = "stunning-lambda-484002-v4"
}

variable "region" {
  description = "Region of GCP resources"
  type        = string
  default     = "us-central1"
}

variable "location" {
  description = "Geographic location of the data"
  type        = string
  default     = "US"
}

variable "bq_dataset_id" {
  description = "BigQuery Dataset name for storing processed data"
  type        = string
  default     = "github_stars_analytics"
}

variable "gcs_bucket_name" {
  description = "Name of the GCS bucket. Must be globally unique."
  type        = string
  default     = "github-stars-raw-data-484002" 
}

variable "gcs_storage_class" {
  description = "Storage class type for your bucket"
  type        = string
  default     = "STANDARD"
}