from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import redis
import json

uri = "mongodb+srv://paula:fatec@cluster0.vff9tgy.mongodb.net/?appName=Cluster0"

client = MongoClient(uri, server_api=ServerApi('1'))

db = client.mercadoLivre

redis_con = redis.Redis(
    host='redis-18262.c308.sa-east-1-1.ec2.cloud.redislabs.com',
    port=18262,
    decode_responses=True,
    username="default",
    password="4l56670aaFEQN2ZnSs9ceyHHaz0XsoGB",
)

##### MONGO -> REDIS ######
def mongo_para_redis():

    produtos = db.produtos.find().limit(3)

    usuarios = db.usuario.find().limit(3)

    vendedores = db.vendedor.find().limit(3)

    for produto in produtos:

        chave = f"produto:{produto['id']}"

        dados = {
            "id": produto["id"],
            "nomeProduto": produto["nomeProduto"],
            "preco": produto["preco"],
            "descricao": produto["descricao"]
        }

        redis_con.set(chave, json.dumps(dados))

        print(f"Produto {produto['id']} enviado ao Redis!")

    for usuario in usuarios:

        chave = f"usuario:{usuario['cpf']}"

        dados = {
            "cpf": usuario["cpf"],
            "nome": usuario["nome"],
            "sobrenome": usuario["sobrenome"],
            "end": usuario["end"]
        }

        redis_con.set(chave, json.dumps(dados))

        print(f"Usuário {usuario['cpf']} enviado ao Redis!")

    for vendedor in vendedores:

        chave = f"vendedor:{vendedor['cpf']}"

        dados = {
            "cpf": vendedor["cpf"],
            "nome": vendedor["nome"],
            "sobrenome": vendedor["sobrenome"],
            "produtos": vendedor["produtos"]
        }

        redis_con.set(chave, json.dumps(dados))

        print(f"Vendedor {vendedor['cpf']} enviado ao Redis!")

###### GET PRODUTOS ######
def read_produtos():

    chaves = redis_con.keys("produto:*")

    if not chaves:
        print("Nenhum produto no Redis")
        return

    for chave in chaves:

        dados = json.loads(redis_con.get(chave))

        print("\n----------------")
        print(f"Chave: {chave}")
        print(f"Nome: {dados['nomeProduto']}")
        print(f"Preço: {dados['preco']}")
        print(f"Descrição: {dados['descricao']}")

###### GET USUÁRIOS ######
def read_usuarios():

    chaves = redis_con.keys("usuario:*")

    if not chaves:
        print("Nenhum usuário no Redis")
        return

    for chave in chaves:

        dados = json.loads(redis_con.get(chave))

        print("\n----------------")
        print(f"Chave: {chave}")
        print(f"CPF: {dados['cpf']}")
        print(f"Nome: {dados['nome']}")
        print(f"Sobrenome: {dados['sobrenome']}")
        print(f"Endereço: {dados['end']}")

###### GET VENDEDOR ######
def read_vendedor():

    chaves = redis_con.keys("vendedor:*")

    if not chaves:
        print("Nenhum vendedor no Redis")
        return

    for chave in chaves:

        dados = json.loads(redis_con.get(chave))

        print("\n----------------")
        print(f"Chave: {chave}")
        print(f"CPF: {dados['cpf']}")
        print(f"Nome: {dados['nome']}")
        print(f"Sobrenome: {dados['sobrenome']}")
        print(f"Produtos: {dados['produtos']}")

###### UPDATE PRODUTO ######
def update_produto():

    id_produto = input("ID do produto: ")

    chave = f"produto:{id_produto}"

    if not redis_con.exists(chave):
        print("Produto não existe no Redis!")
        return

    dados = json.loads(redis_con.get(chave))

    novo_preco = input("Novo preço: ")
    nova_descricao = input("Nova descrição: ")

    if novo_preco:
        dados["preco"] = novo_preco

    if nova_descricao:
        dados["descricao"] = nova_descricao

    redis_con.set(chave, json.dumps(dados))

    vendedores = redis_con.keys("vendedor:*")

    for chave_vendedor in vendedores:

        vendedor = json.loads(redis_con.get(chave_vendedor))

        produtos = vendedor.get("produtos", [])

        alterado = False

        for produto in produtos:

            if str(produto.get("id")) == str(id_produto):

                produto["preco"] = dados["preco"]
                produto["descricao"] = dados["descricao"]

                alterado = True

        if alterado:

            vendedor["produtos"] = produtos

            redis_con.set(chave_vendedor, json.dumps(vendedor))

            print(f"Produto atualizado dentro de {chave_vendedor}")

    print("\nProduto atualizado no Redis!")

###### UPDATE USUÁRIO ######
def update_usuario():

    cpf = input("CPF do usuário: ")

    chave = f"usuario:{cpf}"

    if not redis_con.exists(chave):
        print("Usuário não existe no Redis!")
        return

    dados = json.loads(redis_con.get(chave))

    novoNome = input("Novo nome: ")
    novoSobrenome = input("Novo sobrenome: ")

    if novoNome:
        dados["nome"] = novoNome

    if novoSobrenome:
        dados["sobrenome"] = novoSobrenome

    enderecos = dados.get("end", [])

    if len(enderecos) > 0:

        endereco = enderecos[0]

        print("\nENDEREÇO ATUAL")
        print(endereco)

        alterar = input("Deseja alterar endereço? (S/N): ")

        if alterar.upper() == 'S':

            rua = input("Nova rua: ")
            num = input("Novo número: ")
            bairro = input("Novo bairro: ")
            cidade = input("Nova cidade: ")
            estado = input("Novo estado: ")
            cep = input("Novo CEP: ")

            if rua:
                endereco["rua"] = rua

            if num:
                endereco["num"] = num

            if bairro:
                endereco["bairro"] = bairro

            if cidade:
                endereco["cidade"] = cidade

            if estado:
                endereco["estado"] = estado

            if cep:
                endereco["cep"] = cep

            dados["end"][0] = endereco

    redis_con.set(chave, json.dumps(dados))

    print("\nUsuário atualizado no Redis!")

##### UPDATE VENDEDOR ##### 
def update_vendedor():

    cpf = input("CPF do vendedor: ")

    chave = f"vendedor:{cpf}"

    if not redis_con.exists(chave):
        print("Vendedor não encontrado!")
        return

    vendedor = json.loads(redis_con.get(chave))

    produtos = vendedor.get("produtos", [])

    if not produtos:
        print("Vendedor não possui produtos!")
        return

    print("\nPRODUTOS")

    for i, p in enumerate(produtos):

        print(f"{i} - {p.get('nomeProduto')}")

    indice = int(input("Escolha um produto: "))

    if indice < 0 or indice >= len(produtos):
        print("Produto inválido!")
        return

    produto = produtos[indice]

    novo_preco = input("Novo preço: ")

    if novo_preco:
        produto["preco"] = novo_preco

    produtos[indice] = produto

    vendedor["produtos"] = produtos

    redis_con.set(chave, json.dumps(vendedor))

    chave_produto = f"produto:{produto['id']}"

    if redis_con.exists(chave_produto):

        prod_principal = json.loads(redis_con.get(chave_produto))

        prod_principal["preco"] = produto["preco"]

        redis_con.set(chave_produto, json.dumps(prod_principal))

    print("\nProduto do vendedor atualizado!")

##### PRODUTO -> VENDEDOR #####
def produto_vendedor():

    cpf = input("CPF do vendedor: ")

    chave_vendedor = f"vendedor:{cpf}"

    if not redis_con.exists(chave_vendedor):
        print("Vendedor não encontrado!")
        return

    id_produto = input("ID do produto: ")

    chave_produto = f"produto:{id_produto}"

    if not redis_con.exists(chave_produto):
        print("Produto não encontrado!")
        return

    vendedor = json.loads(redis_con.get(chave_vendedor))

    produto = json.loads(redis_con.get(chave_produto))

    produtos = vendedor.get("produtos", [])

    # Verifica se produto já existe
    for p in produtos:

        if str(p.get("id")) == str(id_produto):
            print("Produto já está ligado ao vendedor!")
            return

    # Adiciona produto
    produtos.append({
        "id": produto["id"],
        "nomeProduto": produto["nomeProduto"],
        "preco": produto["preco"],
        "descricao": produto["descricao"]
    })

    vendedor["produtos"] = produtos

    redis_con.set(chave_vendedor, json.dumps(vendedor))

    print("\nProduto ligado ao vendedor com sucesso!")

###### REDIS -> MONGO ######
def redis_para_mongo():

    chaves = redis_con.keys("produto:*")

    for chave in chaves:

        dados = json.loads(redis_con.get(chave))

        db.produtos.update_one(
            {"id": dados["id"]},
            {
                "$set": {
                    "nomeProduto": dados["nomeProduto"],
                    "preco": dados["preco"],
                    "descricao": dados["descricao"]
                }
            }
        )

        print(f"Produto {dados['id']} devolvido ao MongoDB!")

    chavesUsuarios = redis_con.keys("usuario:*")

    for chave in chavesUsuarios:

        dados = json.loads(redis_con.get(chave))

        db.usuario.update_one(
            {"cpf": dados["cpf"]},
            {
                "$set": {
                    "nome": dados["nome"],
                    "sobrenome": dados["sobrenome"],
                    "end": dados["end"]
                }
            }
        )

        print(f"Usuário {dados['cpf']} devolvido ao MongoDB!")

    chavesVendedores = redis_con.keys("vendedor:*")

    for chave in chavesVendedores:

        dados = json.loads(redis_con.get(chave))

        db.vendedor.update_one(
            {"cpf": dados["cpf"]},
            {
                "$set": {
                    "nome": dados["nome"],
                    "sobrenome": dados["sobrenome"],
                    "produtos": dados["produtos"]
                }
            }
        )

        print(f"Vendedor {dados['cpf']} devolvido ao MongoDB!")

opc = ''
key = ''
key2 = ''
key3 = ''

while opc != '5':

    print("\n===== REDIS =====")
    print("1 - Mongo -> Redis")
    print("2 - Mostrar Redis")
    print("3 - Atualizar Redis")
    print("4 - Redis -> Mongo")
    print("5 - Sair")

    opc = input("Escolha uma opção: ")

    if opc == '1':
        mongo_para_redis()

    elif opc == '2':
        while key != '4':
            print("1 - Mostrar Usuários")
            print("2 - Mostrar Produtos")
            print("3 - Mostrar Vendedores")
            print("4 - Sair")

            key = ''

            key = input("Escolha uma opção: ")

            if key == '1':
                read_usuarios()
            elif key == '2':
                read_produtos()
            elif key == '3':
                read_vendedor()

    elif opc == '3':
        while key2 != '4':
            print("1 - Update Usuários")
            print("2 - Update Produtos")
            print("3 - Update Vendedor")
            print("4 - Sair")

            key2 = ''
            key3 = ''

            key2 = input("Escolha uma opção: ")

            if key2 == '1':
                update_usuario()
            elif key2 == '2':
                while key3 != '3':
                    print("1 - Update Produto")
                    print("2 - Ligar produto a um vendedor")
                    print("3 - Sair")

                    key3 = input("Escolha uma opção: ")
                    
                    if key3 == '1':
                        update_produto()
                    elif key3 == '2':
                        produto_vendedor()
            elif key2 == '3':
                update_vendedor()
            
    elif opc == '4':
        redis_para_mongo()

print("\nFim do programa!")