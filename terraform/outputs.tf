output "aws_region" {
  value = var.aws_region
}

output "database_host" {
  value = aws_db_instance.warehouse.address
}

output "database_port" {
  value = aws_db_instance.warehouse.port
}

output "secret_name" {
  value = aws_secretsmanager_secret.database.name
}

output "secret_arn" {
  value = aws_secretsmanager_secret.database.arn
}
