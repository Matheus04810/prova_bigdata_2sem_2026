# Bucket criado pela AWS CLI: o recurso aws_s3_bucket é bloqueado por SCP no Learner Lab.
# No destroy o bucket é esvaziado e removido (aws s3 rb --force).
resource "null_resource" "bucket" {
  triggers = {
    bucket = var.bucket_name
    region = var.region
  }

  provisioner "local-exec" {
    command = "aws s3api create-bucket --bucket ${self.triggers.bucket} --region ${self.triggers.region} && aws s3api put-public-access-block --bucket ${self.triggers.bucket} --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
  }

  provisioner "local-exec" {
    when    = destroy
    command = "aws s3 rb s3://${self.triggers.bucket} --force"
  }
}

resource "aws_s3_object" "job_script" {
  bucket = var.bucket_name
  key    = "scripts/etl_glue.py"
  source = "${path.module}/../job/etl_glue.py"
  etag   = filemd5("${path.module}/../job/etl_glue.py")

  depends_on = [null_resource.bucket]
}

resource "aws_glue_catalog_database" "this" {
  name        = var.glue_database_name
  description = "Catálogo da MercadoFacil (tabelas da camada gold)"
}

resource "aws_glue_job" "etl" {
  name              = "${var.project}-etl"
  role_arn          = var.lab_role_arn
  glue_version      = "4.0"
  worker_type       = var.glue_worker_type
  number_of_workers = var.glue_number_of_workers
  timeout           = 120

  command {
    name            = "glueetl"
    script_location = "s3://${var.bucket_name}/scripts/etl_glue.py"
    python_version  = "3"
  }

  default_arguments = {
    "--bucket"       = var.bucket_name
    "--job-language" = "python"
    "--TempDir"      = "s3://${var.bucket_name}/tmp/"
  }

  depends_on = [aws_s3_object.job_script]
}

resource "aws_glue_crawler" "gold" {
  name          = "${var.project}-gold-crawler"
  role          = var.lab_role_arn
  database_name = aws_glue_catalog_database.this.name

  s3_target {
    path = "s3://${var.bucket_name}/gold/"
  }

  depends_on = [null_resource.bucket]
}
