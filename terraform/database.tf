resource "random_password" "database" {
  length  = 32
  special = false
}

resource "aws_db_parameter_group" "mysql" {
  name   = "${var.project_name}-mysql84"
  family = "mysql8.4"

  parameter {
    name         = "require_secure_transport"
    value        = "1"
    apply_method = "immediate"
  }
}

resource "aws_db_instance" "warehouse" {
  identifier                    = "${var.project_name}-mysql"
  engine                        = "mysql"
  engine_version                = "8.4"
  instance_class                = var.db_instance_class
  allocated_storage             = var.allocated_storage
  storage_type                  = "gp3"
  storage_encrypted             = true
  db_name                       = var.db_name
  username                      = var.db_username
  password                      = random_password.database.result
  port                          = 3306
  publicly_accessible           = true
  db_subnet_group_name          = aws_db_subnet_group.warehouse.name
  vpc_security_group_ids        = [aws_security_group.database.id]
  parameter_group_name          = aws_db_parameter_group.mysql.name
  multi_az                      = false
  deletion_protection           = false
  skip_final_snapshot           = true
  delete_automated_backups      = true
  performance_insights_enabled  = false

  depends_on = [aws_vpc_security_group_ingress_rule.mysql]

  tags = { Name = "${var.project_name}-mysql" }
}
