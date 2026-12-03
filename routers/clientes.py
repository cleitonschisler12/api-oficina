from fastapi import APIRouter, HTTPException
import database as db
import sqlite3
from schemas.clientes import Cliente, ClienteAtualizacao

router = APIRouter(prefix='/clientes',
                   tags=['Clientes'])

@router.get('')
def listar_clientes():
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        cursor.execute('''
        SELECT id, nome
        FROM clientes''')

        clientes = cursor.fetchall()

        lista = []

        for item in clientes:
            lista.append({
                'id': item[0],
                'nome': item[1]
            })

        return lista

    finally:
        conexao.close()

@router.post('', status_code=201)
def cadastrar_cliente(cliente: Cliente):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        cursor.execute('''
        INSERT INTO clientes(nome)
        VALUES (?)''', (cliente.nome,))

        conexao.commit()
        return {'mensagem': 'Cliente cadastrado com sucesso!'}

    except sqlite3.OperationalError as erro:
        conexao.rollback()
        print(f'ERRO NO SQLITE: {erro}')
        raise HTTPException(
            status_code=500,
            detail='Erro ao cadastrar o cliente!'
        )

    finally:
        conexao.close()

@router.get('/{id}')
def buscar_cliente(id: int):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:

        cursor.execute('''
        SELECT id, nome
        FROM clientes
        WHERE id = ?''', (id,))

        cliente = cursor.fetchone()

        if not cliente:
            raise HTTPException(
                status_code=404,
                detail='Cliente não encontrado!'
            )
        
        dic = {'id': cliente[0],
               'nome': cliente[1]}

        return dic

    finally:
        conexao.close()

@router.put('/{id}')
def atualizar_nome(id: int, cliente: Cliente):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        cursor.execute('''
        UPDATE clientes
        SET nome = ?
        WHERE id = ?''', (cliente.nome, id))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail='Nenhum cliente atualizado!'
            )

        conexao.commit()
        return {'mensagem': 'Cliente atualizado com sucesso!'}

    finally:
        conexao.close()
    
@router.patch('/{id}')
def atualizar_parcial(id: int, cliente: ClienteAtualizacao):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:

       cursor.execute('''
       SELECT id
       FROM clientes
       WHERE id = ?''', (id,))

       cli = cursor.fetchone()

       if not cli:
            raise HTTPException(
                status_code=404,
                detail='Cliente não encontrado!')

       dados = cliente.model_dump(exclude_unset=True)

       if not dados:
           raise HTTPException(
            status_code=400,
            detail='Informe pelo menos um campo para atualizar!'           )

       if 'nome' in dados and dados['nome'] is None:
            raise HTTPException(
                status_code=422,
                detail='O nome não pode ser nulo!'
            )

       if 'nome' in dados:
            cursor.execute('''
            UPDATE clientes
            SET nome = ?
            WHERE id = ?''', (dados['nome'], id))

       if 'cidade' in dados:
            cursor.execute('''
            UPDATE clientes
            SET cidade = ?
            WHERE id = ?''', (dados['cidade'], id))

       conexao.commit()
       return {'mensagem': 'Cliente atualizado!',
                'cliente': dados}

    finally:
        conexao.close()   

@router.delete('/{id}')
def deletar_cliente(id: int):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        cursor.execute('''
        DELETE FROM clientes
        WHERE id = ?''', (id,))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail='Cliente não encontrado!'
            )
        conexao.commit()
        return {'mensagem': 'Cliente deletado com sucesso!'}

    finally:
        conexao.close()