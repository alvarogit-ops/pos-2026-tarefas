import zeep

wsdl_url = "https://www.dataaccess.com/webservicesserver/NumberConversion.wso?WSDL"

client = zeep.Client(wsdl=wsdl_url)

numero = int(input("Digite um número inteiro (ex. 223);"))

result = client.service.NumberToWords(ubiNum=numero)
print(f"O número {numero} digitado por extenso em inglês é: {result}")