data "aws_availability_zones" "available" {
  state = "available"

  filter {
    name   = "zone-type"
    values = ["availability-zone"]
  }
}

resource "aws_vpc" "warehouse" {
  cidr_block           = "10.42.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = { Name = "${var.project_name}-vpc" }
}

resource "aws_internet_gateway" "warehouse" {
  vpc_id = aws_vpc.warehouse.id
  tags   = { Name = "${var.project_name}-igw" }
}

resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.warehouse.id
  cidr_block              = cidrsubnet(aws_vpc.warehouse.cidr_block, 8, count.index)
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = false

  tags = { Name = "${var.project_name}-public-${count.index + 1}" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.warehouse.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.warehouse.id
  }

  tags = { Name = "${var.project_name}-public-rt" }
}

resource "aws_route_table_association" "public" {
  count          = 2
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_security_group" "database" {
  name        = "${var.project_name}-database"
  description = "MySQL access from the authorized workstation"
  vpc_id      = aws_vpc.warehouse.id

  tags = { Name = "${var.project_name}-database" }
}

resource "aws_vpc_security_group_ingress_rule" "mysql" {
  security_group_id = aws_security_group.database.id
  cidr_ipv4         = var.allowed_cidr
  from_port         = 3306
  to_port           = 3306
  ip_protocol       = "tcp"
  description       = "Authorized workstation public IPv4 address"
}

resource "aws_db_subnet_group" "warehouse" {
  name       = "${var.project_name}-subnets"
  subnet_ids = aws_subnet.public[*].id

  depends_on = [aws_route_table_association.public]
}
