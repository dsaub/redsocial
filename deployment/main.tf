terraform {
    required_providers {
      aws = {
        source = "hashicorp/aws"
        version = "~> 5.0"
      }
      local = {
        source = "hashicorp/local"
        version = "~> 2.0"
      }
    }
}

provider "aws" {
    region = "eu-west-3"
}

resource "aws_security_group" "backend_sg" {
    name = "rhel-fastapi-sg"
    description = "Permitir SSH y trafico de FastAPI desde CloudFront"

    ingress {
        from_port = 22
        to_port = 22
        protocol = "tcp"
        cidr_blocks = ["0.0.0.0/0"]
    }

    ingress {
        from_port = 8080
        to_port = 8080
        protocol = "tcp"
        cidr_blocks = ["0.0.0.0/0"]
    }

    egress {
        from_port = 0
        to_port = 0
        protocol = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }
}

resource "aws_instance" "backend_server" {
    ami = "ami-053312ebd37a9224d"
    instance_type = "t2.micro"
    key_name = "ssh_laptop"
    vpc_security_group_ids = [aws_security_group.backend_sg.id]
    tags = {
        Name = "FastAPI-Backend-AmazonLinux"
    }
}

resource "aws_s3_bucket" "frontend_bucket" {
    bucket = "redsocial-dsaub-frontend"
    force_destroy = true
}

# Origin Access Control (OAC) para CloudFront
resource "aws_cloudfront_origin_access_control" "oac" {
  name                              = "frontend-s3-oac"
  description                       = "Acceso seguro OAC para S3"
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

# Distribución de CloudFront con DOBLE ORIGEN (S3 + EC2)
resource "aws_cloudfront_distribution" "cdn" {
  enabled             = true
  is_ipv6_enabled     = true
  default_root_object = "index.html"

  # ORIGEN 1: Frontend (S3)
  origin {
    domain_name              = aws_s3_bucket.frontend_bucket.bucket_regional_domain_name
    origin_id                = "S3-Frontend"
    origin_access_control_id = aws_cloudfront_origin_access_control.oac.id
  }

  # ORIGEN 2: Backend FastAPI (EC2 Amazon Linux)
  origin {
    domain_name = aws_instance.backend_server.public_ip
    origin_id   = "EC2-FastAPI-Backend"

    custom_origin_config {
      http_port                = 8080
      https_port               = 443
      origin_protocol_policy   = "http-only"
      origin_ssl_protocols     = ["TLSv1.2"]
    }
  }

  # Por defecto: sirve el contenido estático desde el S3
  default_cache_behavior {
    allowed_methods        = ["GET", "HEAD"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = "S3-Frontend"
    viewer_protocol_policy = "redirect-to-https"

    forwarded_values {
      query_string = false
      cookies {
        forward = "none"
      }
    }
  }

  # Si la ruta es /api/* redirige dinámicamente a la EC2 sin problemas de CORS
  ordered_cache_behavior {
    path_pattern           = "/api/*"
    allowed_methods        = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = "EC2-FastAPI-Backend"
    viewer_protocol_policy = "redirect-to-https"

    min_ttl                = 0
    default_ttl            = 0
    max_ttl                = 0

    forwarded_values {
      query_string = true
      headers      = ["*"]
      cookies {
        forward = "all"
      }
    }
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
  }
}

# Política del Bucket S3 para CloudFront
resource "aws_s3_bucket_policy" "cloudfront_s3_access" {
  bucket = aws_s3_bucket.frontend_bucket.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "AllowCloudFrontServicePrincipal"
        Effect    = "Allow"
        Principal = {
          Service = "cloudfront.amazonaws.com"
        }
        Action   = "s3:GetObject"
        Resource = "${aws_s3_bucket.frontend_bucket.arn}/*"
        Condition = {
          StringEquals = {
            "AWS:SourceArn" = aws_cloudfront_distribution.cdn.arn
          }
        }
      }
    ]
  })
}

# ==========================================
# 3. AUTOMATIZACIÓN DE INVENTARIO (ANSIBLE)
# ==========================================

resource "local_file" "ansible_inventory" {
  content  = <<EOT
[backend]
${aws_instance.backend_server.public_ip} ansible_user=ec2-user ansible_ssh_private_key_file=~/.ssh/ssh_laptop.pem
EOT
  filename = "${path.module}/hosts"
}

# ==========================================
# 4. OUTPUTS
# ==========================================

output "url_del_sitio_web" {
  value       = "https://${aws_cloudfront_distribution.cdn.domain_name}"
}

output "url_de_la_api_docs" {
  value       = "https://${aws_cloudfront_distribution.cdn.domain_name}/api/docs"
}

output "backend_ip" {
    value = aws_instance.backend_server.public_ip
}