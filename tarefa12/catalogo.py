import requests
from xml.dom.minidom import parseString

url = "http://webservices.oorsprong.org/websamples.countryinfo/CountryInfoService.wso"



headers = {
    'Content-Type': 'text/xml; charset=utf-8'
}

opcao = 0
while opcao != 3:
    opcao = int(input("Digite uma opção. \n 1 - Ver o nome do país pela sigla \n 2 - Ver a capital do país \n" \
    " 3 - Ver a moeda do país \n 4 - Sair \n Sua opção:  "))

    if opcao == 1:
        sigla = input("Digite a sigla do país, por exemplo: BR, US, AR: ").upper()


        payload = f"""<?xml version="1.0" encoding="utf-8"?>
        <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
        <soap:Body>
            <CountryName xmlns="http://www.oorsprong.org/websamples.countryinfo">
            <sCountryISOCode>{sigla}</sCountryISOCode>
            </CountryName>
        </soap:Body>
        </soap:Envelope>"""

        resposta = requests.post(url, headers=headers, data=payload)

        dom = parseString(resposta.text)

        nome_pais = dom.getElementsByTagName('m:CountryNameResult')[0].firstChild.nodeValue

        print(f"O nome oficial do país é {nome_pais}")
    elif opcao == 2:
        sigla = input("Digite a sigla do país, por exemplo: BR, US, AR: ").upper()

        payload = f"""<?xml version="1.0" encoding="utf-8"?>
        <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
          <soap:Body>
            <CapitalCity xmlns="http://www.oorsprong.org/websamples.countryinfo">
              <sCountryISOCode>{sigla}</sCountryISOCode>
            </CapitalCity>
          </soap:Body>
        </soap:Envelope>"""

        
        resposta = requests.post(url, headers=headers, data=payload)

        dom = parseString(resposta.text)

        capital = dom.getElementsByTagName('m:CapitalCityResult')[0].firstChild.nodeValue
        print(f"A capital desse país é: {capital}")

    elif opcao == 3:
         sigla = input("Digite a sigla do país, por exemplo: BR, US, AR: ").upper()

         payload = f"""<?xml version="1.0" encoding="utf-8"?>
         <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
         <soap:Body>
            <CountryCurrency xmlns="http://www.oorsprong.org/websamples.countryinfo">
            <sCountryISOCode>{sigla}</sCountryISOCode>
            </CountryCurrency>
         </soap:Body>
         </soap:Envelope>"""

         resposta = requests.post(url, headers=headers, data=payload)

         dom = parseString(resposta.text)
         nome_moeda = dom.getElementsByTagName('m:sName')[0].firstChild.nodeValue
         print(f"A moeda desse país é: {nome_moeda}")
        
    
    elif opcao == 4:
        print("Saindo do sistema...")
        break
    
    else:
        print("Vixe, opção inválida.")



 
response = requests.request("POST", url, headers=headers, data=payload)


print(response.text)
print(response)


