from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
import pandas as pd
import os
import uvicorn

# aqui a gente carrega o dataset, se nao achar o arquivo vai avisar
caminho_arquivo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados", "racas_de_cachorro.csv")
try:
    dados = pd.read_csv(caminho_arquivo)  # pandas faz a magica
    seus_dados = dados.to_dict(orient="records")  # transformando em lista de dicts pq é mais facil de usar
except FileNotFoundError:
    seus_dados = []
    print(f"Atenção: Não achei o arquivo '{caminho_arquivo}'. Confere se o caminho ta certo.")  # tipo um aviso mesmo

# criando a aplicação FastAPI
app = FastAPI(title="API de Raças de Cães")  # titulo que aparece no docs

@app.get("/")
def home():
    """endpoint basico que mostra infos da api"""
    conteudo = {
        "projeto": "API de Raças de Cães",
        "autor": "Maria Luiza Ratto",
        "descricao": "API pra servir dados de raças de cães pelo mundo.",  # ops escrevi "pra" hehe
        "total_registros": len(seus_dados)
    }
    return JSONResponse(content=jsonable_encoder(conteudo))  # json bonitinho

@app.get("/dados")
def listar_dados():
    """mostra todos os dados de raças de cães, cuidado se for mt grande"""
    if not seus_dados:
        return {"erro": "Dados não disponíveis."}
    return JSONResponse(content=jsonable_encoder(seus_dados))

@app.get("/buscar")
def buscar_com_filtros(nome: str = None, tipo: str = None, limite: int = 10):
    """Busca raças com filtro de nome ou tipo, e da pra limitar quantos resultados"""
    if not seus_dados:
        return {"erro": "Dados não disponíveis."}

    df = pd.DataFrame(seus_dados)  # pandas de novo, pq é facim de filtrar
    resultados = df.copy()

    if nome:
        resultados = resultados[resultados['Name'].str.contains(nome, case=False, na=False)]  # case insensitive
    if tipo:
        resultados = resultados[resultados['Type'].str.contains(tipo, case=False, na=False)]

    resultados = resultados.head(limite)  # limita a quantidade de resultados
    return JSONResponse(content=jsonable_encoder({
        "filtros": {"nome": nome, "tipo": tipo, "limite": limite},
        "resultados": resultados.to_dict(orient='records'),
        "total": len(resultados)
    }))

# endpoint bonus (+0,05), tipo extra
@app.get("/amigaveis_criancas")
def amigaveis_criancas(limite: int = 5):
    """
    retorna as raças mais amigaveis com crianças, legal pra quem tem filhos ou sobrinhos
    """
    if not seus_dados:
        return {"erro": "Dados não disponíveis."}

    df = pd.DataFrame(seus_dados)
    df_filtrado = df[df['Good with Children'].str.lower() == "yes"]  # só os sim
    df_filtrado = df_filtrado.head(limite)

    # devolve json bonitinho
    return JSONResponse(content=jsonable_encoder({
        "descricao": f"As {limite} raças mais amigáveis com crianças",
        "resultados": df_filtrado.to_dict(orient='records')
    }))

# pra rodar direto com python main.py
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)  # reload auto recarrega qdo muda algo
