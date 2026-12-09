output "service_url" {
  description = "Public URL of the instance."
  value       = local.base_url
}

output "mcp_url" {
  description = "MCP endpoint to add as a custom connector."
  value       = "${local.base_url}/mcp"
}
