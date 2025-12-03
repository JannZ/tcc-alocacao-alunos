import pandas as pd
import os

# Dados extraídos da execução anterior
dados_cenarios = [
    {
        "id": "525",
        "titulo": "Cenário 1: Subdemanda (525 Alunos)",
        "metricas": {
            "Total de Alunos": "525",
            "Média das Notas": "7.02",
            "Desvio Padrão": "1.47",
            "Alunos PCD": "27 (5.1%)",
            "Capacidade da Rede": "~1050 vagas",
            "Taxa de Ocupação Prevista": "50%"
        }
    },
    {
        "id": "1050",
        "titulo": "Cenário 2: Demanda Equilibrada (1050 Alunos)",
        "metricas": {
            "Total de Alunos": "1050",
            "Média das Notas": "6.98",
            "Desvio Padrão": "1.38",
            "Alunos PCD": "49 (4.7%)",
            "Capacidade da Rede": "~1050 vagas",
            "Taxa de Ocupação Prevista": "100%"
        }
    },
    {
        "id": "1400",
        "titulo": "Cenário 3: Superdemanda (1400 Alunos)",
        "metricas": {
            "Total de Alunos": "1400",
            "Média das Notas": "6.96",
            "Desvio Padrão": "1.48",
            "Alunos PCD": "75 (5.4%)",
            "Capacidade da Rede": "~1050 vagas",
            "Taxa de Ocupação Prevista": "133%"
        }
    }
]

html_content = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório de Cenários - TCC Alocação</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 40px; background-color: #f5f5f5; }
        .container { max-width: 900px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; margin-bottom: 30px; border-bottom: 2px solid #eee; padding-bottom: 15px; }
        h2 { color: #34495e; margin-top: 30px; font-size: 1.4em; }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; margin-bottom: 30px; }
        th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f8f9fa; color: #2c3e50; font-weight: 600; }
        tr:hover { background-color: #f1f1f1; }
        .tag-cenario { display: inline-block; padding: 5px 10px; border-radius: 4px; font-size: 0.9em; color: white; font-weight: bold; }
        .c-525 { background-color: #27ae60; }
        .c-1050 { background-color: #2980b9; }
        .c-1400 { background-color: #c0392b; }
        .footer { text-align: center; margin-top: 40px; color: #7f8c8d; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Caracterização dos Cenários de Teste</h1>
        <p>Dados estatísticos gerados para a validação do algoritmo de alocação.</p>

"""

for cenario in dados_cenarios:
    cor_class = f"c-{cenario['id']}"
    html_content += f"""
        <div class="cenario-block">
            <h2><span class="tag-cenario {cor_class}">{cenario['id']}</span> {cenario['titulo']}</h2>
            <table>
                <thead>
                    <tr>
                        <th>Métrica</th>
                        <th>Valor</th>
                    </tr>
                </thead>
                <tbody>
    """
    
    for chave, valor in cenario['metricas'].items():
        html_content += f"""
                    <tr>
                        <td>{chave}</td>
                        <td>{valor}</td>
                    </tr>
        """
    
    html_content += """
                </tbody>
            </table>
        </div>
    """

html_content += """
        <div class="footer">
            <p>Relatório gerado automaticamente pelo sistema de simulação.</p>
        </div>
    </div>
</body>
</html>
"""

# Salvar arquivo
caminho_saida = 'geocoding/cenarios/relatorio_cenarios.html'
with open(caminho_saida, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"Relatório HTML gerado com sucesso em: {caminho_saida}")
