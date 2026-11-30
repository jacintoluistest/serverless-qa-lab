# This file contains variables for Terraform

variable "aws_region"{
    description = " Región de AWS para el despliegue"
    type        = string
    default     = "us-east-1"
}

variable "project_name"{
    description = "Prefijo para nombrar los archivos del laboratorio"
    type        = string
    default     = "serverless-qa-lab"
}

