output "bucket_name" {
  description = "Bucket S3 da plataforma (raw, silver, gold, quarentena)"
  value       = null_resource.bucket.triggers["bucket"]
}

output "glue_job_name" {
  description = "Nome do Glue Job de ETL"
  value       = aws_glue_job.etl.name
}

output "glue_crawler_name" {
  description = "Nome do crawler da camada gold"
  value       = aws_glue_crawler.gold.name
}

output "glue_database_name" {
  description = "Banco do Glue Data Catalog consultado no Athena"
  value       = aws_glue_catalog_database.this.name
}
