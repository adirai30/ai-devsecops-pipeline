module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 20.24"

  cluster_name    = local.cluster_name
  cluster_version = var.cluster_version

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  # Public endpoint so kubectl works from your laptop.
  # The endpoint is still protected by IAM authentication.
  cluster_endpoint_public_access = true

  # Give the IAM identity running Terraform admin access to the cluster
  enable_cluster_creator_admin_permissions = true

  # Let the EKS control plane send logs to CloudWatch
  cluster_enabled_log_types = ["api", "audit", "authenticator"]

  eks_managed_node_groups = {
    default = {
      instance_types = ["t3.medium"]
      min_size       = 1
      max_size       = 2
      desired_size   = 2
    }
  }
}