# Stockroom - Warehouse Management System

This is a university project for warehouse management. The system allows users to manage products, suppliers, stock movements and documents. It also generates reports and notifications when product stock is low.

## Technologies

- Frontend: Vue 3, Vite, Vue Router
- Backend: Python, Flask, SQLAlchemy, REST API, JWT
- Database: MySQL (AWS RDS)
- Infrastructure: Terraform, AWS Secrets Manager

## Project structure

```text
warehouse-system/
  backend/      Flask backend
  frontend/     Vue frontend
  terraform/    AWS infrastructure
  docs/         Documentation and UML diagrams
  README.md
```

Each frontend page has its own Vue and CSS file.

## How to run the project

### 1. Requirements

Install Python 3.11+, Node.js 22+, npm, Terraform 1.6+ and the AWS CLI. Run the commands in Bash (WSL or Git Bash) from the project root.

### 2. Create the database

Configure your AWS credentials and go to the Terraform folder:

```bash
aws configure
cd terraform
terraform init
terraform plan
terraform apply
```

Type `yes` to confirm. Terraform will create the MySQL database and a secret with the database credentials. The default AWS region is `eu-north-1`.

### 3. Set up the backend

```bash
cd ../backend
python -m pip install -r requirements.txt
touch .env
mkdir -p certs
curl -fL https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem -o certs/global-bundle.pem
```

Open AWS Secrets Manager, select `stockroom/mysql` and click **Retrieve secret value**. Copy the database credentials into `backend/.env`.

```dotenv
DB_HOST=your-rds-endpoint
DB_PORT=3306
DB_NAME=warehouse
DB_USER=warehouse_admin
DB_PASSWORD=your-password
DB_SSL_CA=certs/global-bundle.pem
JWT_SECRET=your-jwt-secret
```

Use the actual database values from AWS. `DB_HOST` should contain only the RDS hostname, without `https://` or a port.

Generate a random JWT secret with `python -c "import secrets; print(secrets.token_hex(32))"` and replace `your-jwt-secret` with the result. Flask requires at least 32 characters. Keep `backend/.env` and `terraform/terraform.tfvars` out of Git.


If your public IP changes, update `allowed_cidr` and run `terraform apply` again.

### 4. Run the backend

Run these commands inside the `backend` folder:

```bash
python -m flask --app run init-db
python -m flask --app run create-admin --username admin
python -m flask --app run run
```

The first command creates the database tables. The second creates an admin account and asks for a password (10-128 characters, no leading or trailing spaces). The last command starts the Flask server.

Backend: http://127.0.0.1:5000

### 5. Run the frontend

Open a second Bash terminal in the root folder:

```bash
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173 in your browser and log in with the admin account created earlier.

## Design patterns

The project uses four GoF design patterns. They are located in `backend/app/patterns/`.

- **Strategy** - handles different stock operations: incoming stock, shipments and write-offs.
- **Observer** - creates notifications when stock is low.
- **Factory Method** - creates different types of warehouse documents.
- **Template Method** - provides a common structure for generating reports.


## Delete AWS resources

AWS resources can cost money even when the application is not running. To delete them, back up any data you need and run:

```bash
cd terraform
terraform destroy
```

Type `yes` to confirm. This deletes the database and the other AWS resources. The current configuration does not create a final database snapshot or keep the secret for recovery. Do not delete the Terraform state before running this command.
