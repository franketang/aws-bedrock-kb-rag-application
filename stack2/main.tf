terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

provider "aws" {
  region = "us-west-2"
}

data "aws_rds_cluster" "aurora" {
  cluster_identifier = "my-aurora-serverless"
}

data "aws_secretsmanager_secret" "db_secret" {
  name = "aurora-bedrock-db-secret"
}

data "aws_s3_bucket" "kb_bucket" {
  bucket = "bedrock-kb-docs-franc"
}

module "bedrock_kb" {
  source = "../modules/bedrock_kb"

  knowledge_base_name        = "my-bedrock-kb"
  knowledge_base_description = "KB connected to Aurora Serverless"

  aurora_arn        = data.aws_rds_cluster.aurora.arn
  aurora_endpoint   = data.aws_rds_cluster.aurora.endpoint
  aurora_db_name    = "myapp"
  aurora_table_name = "bedrock_kb"

  aurora_username   = "dbadmin"
  aurora_secret_arn = data.aws_secretsmanager_secret.db_secret.arn

  aurora_verctor_field      = "embedding"
  aurora_text_field        = "chunks"
  aurora_metadata_field    = "metadata"
  aurora_primary_key_field = "id"

  s3_bucket_arn = data.aws_s3_bucket.kb_bucket.arn
}
