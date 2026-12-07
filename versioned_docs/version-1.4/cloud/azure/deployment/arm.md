# Azure Resource Manager

## Concepts

- Offers multiple deployment interfaces
- Centralized layer
- Secured with Azure AD

## Format

- Parameters
- Variables
- Resources
- Outputs: returns output from template execution
- Functions

## Tools to use

- Template deployment
- VS Code
  - Azure Resource Manager Tools
  - ARM Template Viewer

## Deployment

- PowerShell
  - Connect to account `Connect-AzAccount`
  - Run the script `ps-deploy.ps1`

- Cloud Shell
- Template deployment

## Parametrization

- Expression: dynamically executed code
- Parameters:
  - Provide input values
  - Can be provided within the template file or in a separate parameter file
- Variables: calculated values, centralization of all calculated values

## Copy

- Duplicate a resource multiple times using one template

## Links

- [Azure git](https://github.com/Azure/azure-quickstart-templates)
