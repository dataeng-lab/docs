#!/usr/bin/env bash
# Deploy a template to a resource group with a parameter file,
# override one parameter on the command line, and save the result.
set -euo pipefail

RESOURCE_GROUP="test-rg"

az deployment group create \
    --resource-group "$RESOURCE_GROUP" \
    --template-file samples/example.json \
    --parameters @samples/example.parameters-dev.json \
    --parameters storageSKU=Standard_GRS \
    > result_output.json
