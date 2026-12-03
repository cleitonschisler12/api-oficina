from fastapi import APIRouter, HTTPException, Query
from schemas.veiculos import Veiculo
import database as db
import sqlite3
import math

router = APIRouter(prefix='/veiculos',
                   tags=['Veículos'])

@router.post('', status_code=201)
def cadastrar_veiculos(veiculo: Veiculo):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        cursor.execute('''
        INSERT INTO veiculos(modelo, cliente_id)
        VALUES (?, ?)''', (veiculo.modelo, veiculo.cliente_id))

        conexao.commit()
        return {'mensagem': 'Veículo cadastrado com sucesso!'}

    except sqlite3.IntegrityError:
        conexao.rollback()
        raise HTTPException(status_code=400,
                            detail='Erro ao adicionar veículo!')

    finally:
        conexao.close()

@router.get('')
def listar_veiculos(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100)):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        offset = (pagina - 1) * limite

        cursor.execute('SELECT COUNT(*) FROM veiculos')

        total_veiculos = cursor.fetchone()[0]

        total_paginas = math.ceil(total_veiculos / limite)

        cursor.execute('''
        SELECT veiculos.id, veiculos.modelo, clientes.nome
        FROM veiculos
        INNER JOIN clientes
        ON veiculos.cliente_id = clientes.id
        ORDER BY veiculos.id
        LIMIT ?
        OFFSET ?''', (limite, offset))

        lista = cursor.fetchall()

        veiculos = []

        for item in lista:
            veiculos.append({'id': item[0],
                             'modelo': item[1],
                             'proprietario': item[2]})
        escrita = {'pagina': pagina,
                    'limite': limite,
                    'total_paginas': total_paginas,
                    'total_veiculos': total_veiculos,
                    'veiculos': veiculos}
        return escrita

    finally:
        conexao.close()

@router.get('/buscar')
def buscar_modelo(modelo: str):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        model = f'%{modelo.strip().upper()}%'

        cursor.execute('''
        SELECT veiculos.id, veiculos.modelo, clientes.nome
        FROM veiculos
        INNER JOIN clientes
        ON veiculos.cliente_id = clientes.id
        WHERE UPPER(veiculos.modelo) LIKE ?''', (model,))

        veiculos = cursor.fetchall()

        lista = []

        for item in veiculos:
            lista.append({'id': item[0],
                          'modelo': item[1],
                          'proprietario': item[2]})
        return lista

    finally:
        conexao.close()

@router.get('/filtrar')
def filtrar_veiculos(modelo: str | None = None, 
                     proprietario: str | None = None,
                     pagina: int = Query(default = 1, ge=1),
                     limite: int = Query(default = 10, ge=1, le=100)):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        condicoes = []
        parametros = []

        if modelo is not None:
            condicoes.append('UPPER(veiculos.modelo) LIKE ?')
            parametros.append(f'%{modelo.strip().upper()}%')

        if proprietario is not None:
            condicoes.append('UPPER(clientes.nome) LIKE ?')
            parametros.append(f'%{proprietario.strip().upper()}%')

        filtros = ' AND ' .join(condicoes)

        sql = ('''
        SELECT COUNT(*)
        FROM veiculos
        INNER JOIN clientes
        ON veiculos.cliente_id = clientes.id
        ''')
        if condicoes:
            sql += ' WHERE ' + filtros

        cursor.execute(sql, parametros)

        total_veiculos = cursor.fetchone()[0]

        offset = (pagina - 1) * limite
        total_paginas = math.ceil(total_veiculos / limite)

        sql += ' ORDER BY veiculos.id LIMIT ? OFFSET ?'
        cursor.execute(sql, parametros + [limite, offset])

        veiculos = cursor.fetchall()

        lista = []

        for item in veiculos:
            lista.append({'id': item[0],
                          'modelo': item[1],
                          'proprietario': item[2]})

        return lista

    finally:
        conexao.close()

@router.get('/{id}')
def buscar_veiculos(id: int):
    conexao = db.conectar_banco()
    cursor = conexao.cursor()

    try:
        cursor.execute('''
        SELECT veiculos.id, veiculos.modelo, clientes.nome
        FROM veiculos
        INNER JOIN clientes
        ON clientes.id = veiculos.cliente_id
        WHERE veiculos.id = ?''', (id,))

        lista = cursor.fetchone()

        if not lista:
            raise HTTPException(status_code=404,
                                detail='VEÍCULO NÃO ENCONTRADO!')

        return {'id': lista[0],
                'modelo': lista[1],
                'proprietario': lista[2]}

    finally:
        conexao.close()
