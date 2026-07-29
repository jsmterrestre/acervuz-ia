output "public_ip" {
  description = "IP público da EC2 — aponte o registro A do domínio para este IP"
  value       = aws_eip.this.public_ip
}

output "ssh_command" {
  description = "Comando SSH pronto pra conectar"
  value       = "ssh ec2-user@${aws_eip.this.public_ip}"
}

output "dns_record_instructions" {
  description = "Instrução pra criar o registro DNS no Registro.br"
  value       = "Crie no Registro.br: A   www   ${aws_eip.this.public_ip}   (TTL 300)"
}

output "instance_id" {
  description = "ID da instância (útil pra SSM Session Manager)"
  value       = aws_instance.this.id
}
