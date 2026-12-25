import os
from pypdf import PdfReader
from openai import OpenAI
from pydantic import BaseModel

# Configurar o cliente para apontar para a API da xAI (Grok)
client = OpenAI(
    api_key=os.getenv("XAI_API_KEY"),
    base_url="https://x.ai",
)

# Definir a estrutura exata dos dados que queremos extrair
class AnaliseFinanceira(BaseModel):
    empresa: str
    periodo: str
    receita_total: str
    ebitda: str
    divida_liquida: str
    principais_riscos: list[str]
    resumo_executivo: str

def extrair_texto_pdf(caminho_pdf: str, max_paginas: int = 15) -> str:
    reader = PdfReader(caminho_pdf)
    texto = ""
    # Lê apenas as primeiras páginas para poupar tokens no teste inicial
    for i in range(min(len(reader.pages), max_paginas)):
        texto += reader.pages[i].extract_text() + "\n"
    return texto

def analisar_relatorio(texto_relatorio: str):
    prompt = f"""
    Actua como um analista financeiro sénior. Analisa o seguinte excerto de um Relatório e Contas 
    e extrai as métricas financeiras principais e os riscos identificados.
    
    Texto do relatório:
    {texto_relatorio[:30000]} 
    """
    
    response = client.beta.chat.completions.parse(
        model="grok-3-beta", # Ou o modelo mais recente disponível na tua conta
        messages=[{"role": "user", "content": prompt}],
        response_format=AnaliseFinanceira,
    )
    return response.choices[0].message.parsed

if __name__ == "__main__":
    # Substitui pelo nome de um relatório real (ex: EDP, Galp, Jerónimo Martins ou SEC 10-K)
    caminho = "data/relatorio_exemplo.pdf"
    
    if os.path.exists(caminho):
        print("A extrair texto do PDF...")
        texto = extrair_texto_pdf(caminho)
        
        print("A analisar indicadores com o Grok...")
        resultado = analisar_relatorio(texto)
        
        print(f"\n--- Análise: {resultado.empresa} ({resultado.periodo}) ---")
        print(f"Receita: {resultado.receita_total} | EBITDA: {resultado.ebitda} | Dívida Líquida: {resultado.divida_liquida}")
        print(f"\nResumo: {resultado.resumo_executivo}")
        print("\nRiscos Identificados:")
        for risco in resultado.principais_riscos:
            print(f"- {risco}")
    else:
        print(f"Coloca um ficheiro PDF em '{caminho}' para testar.")
