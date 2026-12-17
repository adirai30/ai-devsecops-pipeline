output "cluster_name" {
  description = "EKS cluster name, used by aws eks update-kubeconfig"
  value       = module.eks.cluster_name
}

output "cluster_endpoint" {
  description = "EKS API endpoint"
  value       = module.eks.cluster_endpoint
}

output "ecr_repository_url" {
  description = "ECR repository for the sample app image"
  value       = aws_ecr_repository.app.repository_url
}

output "devops_server_public_ip" {
  description = "Public IP of the Jenkins and SonarQube server"
  value       = aws_instance.devops_server.public_ip
}

output "jenkins_url" {
  value = "http://${aws_instance.devops_server.public_ip}:8080"
}

output "sonarqube_url" {
  value = "http://${aws_instance.devops_server.public_ip}:9000"
}