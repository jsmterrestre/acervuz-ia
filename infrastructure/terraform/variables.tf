variable "aws_region" {
  description = "Região AWS para o deploy da demo"
  type        = string
  default     = "sa-east-1"
}

variable "project" {
  description = "Nome curto do projeto (usado em prefixos de recursos)"
  type        = string
  default     = "acervuz"
}

variable "instance_type" {
  description = "Tipo da EC2 (t3.large = 2 vCPU / 8GB, ~US$70/mês em sa-east-1)"
  type        = string
  default     = "t3.large"
}

variable "root_volume_size_gb" {
  description = "Tamanho do disco raiz em GB (acervo demo + índice OpenSearch)"
  type        = number
  default     = 50
}

variable "ssh_public_key" {
  description = "Chave pública SSH para acessar a EC2 (conteúdo do ~/.ssh/id_rsa.pub local)"
  type        = string
}

variable "ssh_allowed_cidrs" {
  description = "CIDRs liberados pra SSH (porta 22). Use seu IP/32 pra segurança."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "domain_name" {
  description = "Domínio que apontará pra esta EC2 (registro A criado manualmente no Registro.br)"
  type        = string
  default     = "acervuz.ia.br"
}
