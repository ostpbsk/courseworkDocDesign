variable "aws_region" {
  type    = string
  default = "eu-north-1"
}

variable "project_name" {
  type    = string
  default = "stockroom"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,24}[a-z0-9]$", var.project_name)) && !strcontains(var.project_name, "--")
    error_message = "Use 3 to 26 lowercase letters, digits and single hyphens; start with a letter."
  }
}

variable "allowed_cidr" {
  type        = string
  description = "Public IPv4 address of the machine running Flask, with a /32 mask."

}

variable "db_name" {
  type    = string
  default = "warehouse"

  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9_]{0,63}$", var.db_name))
    error_message = "Database name must start with a letter and contain at most 64 letters, digits or underscores."
  }
}

variable "db_username" {
  type    = string
  default = "warehouse_admin"

  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9_]{0,15}$", var.db_username))
    error_message = "Username must start with a letter and contain at most 16 letters, digits or underscores."
  }
}

variable "db_instance_class" {
  type    = string
  default = "db.t3.micro"
}

variable "allocated_storage" {
  type    = number
  default = 20

  validation {
    condition     = var.allocated_storage >= 20 && floor(var.allocated_storage) == var.allocated_storage
    error_message = "Storage must be an integer of at least 20 GiB."
  }
}
