$rg = 'test-rg'
$storageName = 'amrtestmassistorage'
$storageSKU = 'Standard_GRS'

New-AzResourceGroup -Name $rg -Location eastus -Force
New-AzResourceGroupDeployment `
    -Name 'new-storage' `
    -ResourceGroupName $rg `
    -TemplateFile 'example.json' `
    -storageName $storageName `
    -storageSKU $storageSKU
