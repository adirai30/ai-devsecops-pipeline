resource "aws_ecr_repository" "app" {
  name                 = "${var.project_name}-sample-app"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }

  force_delete = true # lets terraform destroy remove the repo even if images exist
}