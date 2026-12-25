import os
from pypdf import PdfReader
from openai import OpenAI
from pydantic import BaseModel, Field

# Configurar o cliente para apontar para a API da xAI (Grok)
client = OpenAI(
    api_key=os.getenv("XAI_API_KEY"),
    base_url="https://x.ai",
)

# 1. Estrutura numérica para permitir cálculos matemáticos rigorosos em Python
class DadosFinanceiros(BaseModel):
    empresa: str
    ano: int
    moeda: str = Field(description="Ex: EUR, USD")
    receita_milhoes: float = Field(description="Receita total em milhões")
    ebitda_milhoes: float = Field(description="EBITDA em milhões")
    divida_liquida_milhoes: float = Field(description="Dívida líquida em milhões")
    principais_riscos: list[str]
    resumo_administracao: str = Field(description="Resumo da mensagem da administração sobre o desempenho e perspetivas futuras")

# 2. Estrutura para a análise de sentimento e evolução interanual
class ComparacaoInteranual(BaseModel):
    evolucao_tom: str = Field(description="Ex: Mais otimista, Mais cauteloso, Neutro/Estável")
    mudancas_estrategicas: list[str]
    novos_riscos_emergentes: list[str]
    sintese_comparativa: str

def extrair_texto_pdf(caminho_pdf: str, max_paginas: int = 15) -> str:
    reader = PdfReader(caminho_pdf)
    texto = ""
    for i in range(min(len(reader.pages), max_paginas)):
        texto += reader.pages[i].extract_text() + "\n"
    return texto

def analisar_relatorio(texto_relatorio: str) -> DadosFinanceiros:
    prompt = f"""
    Atua como um analista financeiro sénior. Extrai os valores financeiros exatos (convertidos para milhões) 
    e resume a mensagem da administração do seguinte Relatório e Contas:
    
    {texto_relatorio[:30000]}
    """
    response = client.beta.chat.completions.parse(
        model="grok-3-beta",
        messages=[{"role": "user", "content": prompt}],
        response_format=DadosFinanceiros,
    )
    return response.choices[0].message.parsed

# 3. Nova função: Cálculo automático de rácios financeiros em Python
def calcular_racios(dados: DadosFinanceiros) -> dict:
    margem_ebitda = (dados.ebitda_milhoes / dados.receita_milhoes * 100) if dados.receita_milhoes else 0.0
    alavancagem = (dados.divida_liquida_milhoes / dados.ebitda_milhoes) if dados.ebitda_milhoes else 0.0
    
    return {
        "margem_ebitda_pct": round(margem_ebitda, 2),
        "divida_liquida_ebitda": round(alavancagem, 2)
    }

# 4. Nova função: Comparação interanual (análise de sentimento e discurso)
def comparar_exercicios(dados_antigo: DadosFinanceiros, dados_atual: DadosFinanceiros) -> ComparacaoInteranual:
    prompt = f"""
    Compara a evolução do desempenho e do discurso da administração da empresa {dados_atual.empresa} 
    entre {dados_antigo.ano} e {dados_atual.ano}. Avalia a mudança de tom (sentimento), prioridades e riscos.

    --- EXERCÍCIO {dados_antigo.ano} ---
    Receita: {dados_antigo.receita_milhoes}M | EBITDA: {dados_antigo.ebitda_milhoes}M | Dívida Líquida: {dados_antigo.divida_liquida_milhoes}M
    Mensagem: {dados_antigo.resumo_administracao}
    Riscos: {', '.join(dados_antigo.principais_riscos)}

    --- EXERCÍCIO {dados_atual.ano} ---
    Receita: {dados_atual.receita_milhoes}M | EBITDA: {dados_atual.ebitda_milhoes}M | Dívida Líquida: {dados_atual.divida_liquida_milhoes}M
    Mensagem: {dados_atual.resumo_administracao}
    Riscos: {', '.join(dados_atual.principais_riscos)}
    """
    response = client.beta.chat.completions.parse(
        model="grok-3-beta",
        messages=[{"role": "user", "content": prompt}],
        response_format=ComparacaoInteranual,
    )
    return response.choices[0].message.parsed

if __name__ == "__main__":
    pdf_2024 = "data/relatorio_2024.pdf"
    pdf_2025 = "data/relatorio_2025.pdf"
    
    if os.path.exists(pdf_2024) and os.path.exists(pdf_2025):
        print("A processar relatórios de 2024 e 2025...")
        dados_24 = analisar_relatorio(extrair_texto_pdf(pdf_2024))
        dados_25 = analisar_relatorio(extrair_texto_pdf(pdf_2025))
        
        racios_24 = calcular_racios(dados_24)
        racios_25 = calcular_racios(dados_25)
        
        print(f"\n=== {dados_25.empresa}: Evolução de Rácios ({dados_24.ano} -> {dados_25.ano}) ===")
        print(f"Margem EBITDA: {racios_24['margem_ebitda_pct']}% -> {racios_25['margem_ebitda_pct']}%")
        print(f"Dívida Líquida / EBITDA: {racios_24['divida_liquida_ebitda']}x -> {racios_25['divida_liquida_ebitda']}x")
        
        print("\nA executar análise comparativa de sentimento da administração...")
        comparacao = comparar_exercicios(dados_24, dados_25)
        print(f"Evolução do Tom: {comparacao.evolucao_tom}")
        print(f"Síntese: {comparacao.sintese_comparativa}")
    else:
        print("Coloca os ficheiros 'relatorio_2024.pdf' e 'relatorio_2025.pdf' na pasta 'data/' para executar a comparação.")
