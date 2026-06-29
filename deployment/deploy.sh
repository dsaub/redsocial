#!/usr/bin/env bash

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== 1. Compilando el Frontend de Vue usando Nix Flakes ===${NC}"
pushd ../frontend
    nix develop --command pnpm install
    nix develop --command pnpm build
popd

echo -e "${GREEN}=== 2. Aplicando infraestructura con Terraform ===${NC}"
terraform init
terraform apply -auto-approve

echo -e "${BLUE}=== 3. Configurando el Backend (FastAPI) con Ansible ===${NC}"
echo "Esperando a que la instancia EC2 inicie..."
sleep 15
ansible-playbook -i hosts playbook.yml

echo -e "${GREEN}=== 4. Sincronizando el Frontend con el Bucket de S3 ===${NC}"
BUCKET_NAME=$(terraform output -raw bucket_name 2>/dev/null || echo "mi-proyecto-frontend-nix-2026")
aws s3 sync ../frontend/dist s3://$BUCKET_NAME --delete

echo -e "${GREEN}=== ¡Despliegue Completado Exitosamente! ===${NC}"
terraform output url_del_sitio_web