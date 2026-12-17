variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "us-west-2"
}

variable "project_name" {
  description = "Prefix for resource names"
  type        = string
  default     = "devsecops"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "cluster_version" {
  description = "Kubernetes version for EKS"
  type        = string
  default     = "1.35"
}

variable "jenkins_instance_type" {
  description = "EC2 instance type for Jenkins and SonarQube"
  type        = string
  default     = "t3.medium"
}

variable "allowed_cidr" {
  description = "Your public IP in CIDR form, used to restrict access to Jenkins and SonarQube. Example: 203.0.113.10/32"
  type        = string
}