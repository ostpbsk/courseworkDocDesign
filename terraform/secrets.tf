resource "aws_secretsmanager_secret" "database" {
  name                    = "${var.project_name}/mysql"
  description             = "Database connection settings for Stockroom Flask backend"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "database" {
  secret_id = aws_secretsmanager_secret.database.id
  secret_string = jsonencode({
    DB_HOST     = aws_db_instance.warehouse.address
    DB_PORT     = aws_db_instance.warehouse.port
    DB_NAME     = aws_db_instance.warehouse.db_name
    DB_USER     = aws_db_instance.warehouse.username
    DB_PASSWORD = random_password.database.result
  })
}
