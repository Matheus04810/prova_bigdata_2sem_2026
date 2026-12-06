variable "region" {
  description = "Região AWS (o Learner Lab só funciona em us-east-1)"
  type        = string
  default     = "us-east-1"
}

variable "project" {
  description = "Prefixo dos nomes dos recursos"
  type        = string
  default     = "mercadofacil"
}

variable "lab_role_arn" {
  description = "ARN da LabRole do Learner Lab (arn:aws:iam::<conta>:role/LabRole)"
  type        = string
}

variable "bucket_name" {
  description = "Nome do bucket S3 (único globalmente), por exemplo mercadofacil-ra6325135"
  type        = string
}

variable "glue_database_name" {
  description = "Nome do banco no Glue Data Catalog"
  type        = string
  default     = "mercadofacil"
}

variable "glue_worker_type" {
  description = "Tipo de worker do Glue Job (G.1X = 1 DPU, 4 vCPU e 16 GB)"
  type        = string
  default     = "G.1X"
}

variable "glue_number_of_workers" {
  description = "Número de workers do Glue Job (mínimo 2 para G.1X)"
  type        = number
  default     = 2
}
