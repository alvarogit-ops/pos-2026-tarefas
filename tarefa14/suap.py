import requests

username = str(input("Digite sua matrícula: "))
password = str(input("Digite sua senha: "))


#deixar dados em um login
login = {
    "username": username,
    "password": password
}

#pegar o token      
url = ""

#a requisição é post
response = requests.get(url, json=login)
data_response = response.json()
token = [data_response[]]
print(response)
print(token)


#puxar o boletim