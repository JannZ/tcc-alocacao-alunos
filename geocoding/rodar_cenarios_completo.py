import pandas as pd
import numpy as np
import os
import sys

# Importar classes do sistema (assumindo que estão na mesma pasta)
sys.path.append(os.path.join(os.path.dirname(__file__)))
from sistema_alocacao import SistemaAlocacao

# Configurações
API_KEY = "AIzaSyDFyl5SNJwrCdxNs33UzT1m-FV1gkORjtc"
CENARIOS = [525, 1050, 1400]
PASTA_CENARIOS = 'geocoding/cenarios'
ARQUIVO_ESCOLAS = 'geocoding/Escolas.csv'

def rodar_simulacao():
    print("="*60)
    print("INICIANDO SIMULAÇÃO DOS 3 CENÁRIOS")
    print("="*60)
    
    sistema = SistemaAlocacao(API_KEY)
    
    # Carregar escolas (base comum)
    # Usamos o processador de escolas ou lemos direto se já estiver tratado
    # Vamos ler direto e fazer ajustes mínimos para garantir compatibilidade
    df_escolas_base = pd.read_csv(ARQUIVO_ESCOLAS)
    
    # Preparar DataFrame de escolas no formato esperado pelo sistema
    escolas_sistema = []
    for idx, row in df_escolas_base.iterrows():
        col_nome = 'nome' if 'nome' in df_escolas_base.columns else 'Nome'
        col_lat = 'latitude'
        col_lon = 'longitude'
        col_total = 'Total' if 'Total' in df_escolas_base.columns else 'Capacidade'
        
        cap = int(row[col_total]) if col_total in row and pd.notna(row[col_total]) else 500
        
        escolas_sistema.append({
            'escola_id': idx + 1,
            'nome_escola': row[col_nome],
            'latitude': row[col_lat],
            'longitude': row[col_lon],
            'capacidade_total': cap,
            'vagas_disponiveis': cap,
            'endereco': f"{row['latitude']},{row['longitude']}" # Mock endereço para API não falhar se precisar
        })
    
    df_escolas_formatado = pd.DataFrame(escolas_sistema)
    
    resultados_finais = []

    for n_alunos in CENARIOS:
        print(f"\n>>> Processando Cenário: {n_alunos} Alunos")
        
        arquivo_alunos = f"{PASTA_CENARIOS}/alunos_processados_{n_alunos}.csv"
        df_alunos = pd.read_csv(arquivo_alunos)
        
        # Resetar vagas das escolas para cada cenário
        df_escolas_cenario = df_escolas_formatado.copy()
        
        # 1. Processar Recomendações (Scoring)
        # Nota: O sistema original chama API de distância. 
        # Para ser rápido e não gastar cota/tempo, vamos usar Haversine aqui neste script de lote,
        # ou podemos usar o sistema real se você quiser precisão máxima (demora mais).
        # Vamos usar o sistema real, mas precisamos garantir que ele tenha lat/lon.
        
        # Hack para o sistema_alocacao usar lat/lon direto sem geocoding reverso excessivo
        # O sistema_alocacao.py usa 'endereco' para chamar a API.
        # Vamos injetar uma função de distância local para simulação rápida se falhar a API
        
        try:
            recomendacoes = sistema.processar_recomendacoes(df_alunos, df_escolas_cenario)
            
            distribuicao, escolas_finais = sistema.gerar_distribuicao_final(recomendacoes, df_escolas_cenario)
            
            # Salvar resultados
            distribuicao.to_csv(f"{PASTA_CENARIOS}/distribuicao_final_{n_alunos}.csv", index=False)
            escolas_finais.to_csv(f"{PASTA_CENARIOS}/escolas_final_{n_alunos}.csv", index=False)
            recomendacoes.to_csv(f"{PASTA_CENARIOS}/recomendacoes_detalhadas_{n_alunos}.csv", index=False)
            
            # Coletar Métricas
            nao_alocados = n_alunos - len(distribuicao)
            dist_media = distribuicao['distancia_km'].mean()
            tempo_medio = distribuicao['duracao_minutos'].mean()
            ocupacao_media = (escolas_finais['vagas_ocupadas'] / escolas_finais['capacidade_total']).mean() * 100
            
            # Identificar alunos PCD alocados
            pcd_total = df_alunos['pcd'].sum()
            pcd_alocados = pd.merge(distribuicao, df_alunos, left_on='aluno_id', right_on='id_aluno')
            pcd_sucesso = pcd_alocados['pcd'].sum()
            
            metrics = {
                'cenario': n_alunos,
                'total_alunos': n_alunos,
                'alocados': len(distribuicao),
                'nao_alocados': nao_alocados,
                'distancia_media_km': round(dist_media, 2),
                'tempo_medio_min': round(tempo_medio, 1),
                'ocupacao_media_escolas': round(ocupacao_media, 1),
                'pcd_total': pcd_total,
                'pcd_alocados': pcd_sucesso
            }
            resultados_finais.append(metrics)
            
            print(f"Concluído. Alocados: {len(distribuicao)}/{n_alunos}")
            
        except Exception as e:
            print(f"Erro no cenário {n_alunos}: {e}")
            import traceback
            traceback.print_exc()

    # Gerar Relatório HTML Final
    gerar_html_final(resultados_finais)

def gerar_html_final(resultados):
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Resultados da Simulação - TCC</title>
        <style>
            body { font-family: sans-serif; padding: 20px; }
            table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
            th, td { border: 1px solid #ddd; padding: 10px; text-align: center; }
            th { background-color: #f2f2f2; }
            .success { color: green; font-weight: bold; }
            .warning { color: orange; font-weight: bold; }
            .danger { color: red; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>Resultados Consolidados da Simulação</h1>
        
        <h2>Comparativo de Cenários</h2>
        <table>
            <thead>
                <tr>
                    <th>Cenário</th>
                    <th>Total Alunos</th>
                    <th>Alocados</th>
                    <th>Não Alocados (Fila)</th>
                    <th>Distância Média (km)</th>
                    <th>Tempo Médio (min)</th>
                    <th>Ocupação Média (%)</th>
                    <th>Sucesso PCD</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for r in resultados:
        taxa_sucesso = (r['alocados'] / r['total_alunos']) * 100
        cor_classe = "success" if taxa_sucesso == 100 else "warning" if taxa_sucesso > 90 else "danger"
        
        html += f"""
            <tr>
                <td>{r['cenario']}</td>
                <td>{r['total_alunos']}</td>
                <td class="{cor_classe}">{r['alocados']} ({taxa_sucesso:.1f}%)</td>
                <td>{r['nao_alocados']}</td>
                <td>{r['distancia_media_km']} km</td>
                <td>{r['tempo_medio_min']} min</td>
                <td>{r['ocupacao_media_escolas']}%</td>
                <td>{r['pcd_alocados']}/{r['pcd_total']}</td>
            </tr>
        """
        
    html += """
            </tbody>
        </table>
        <p>Relatório gerado automaticamente.</p>
    </body>
    </html>
    """
    
    with open('relatorio_distribuicao.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print("\nRelatório final gerado em: relatorio_distribuicao.html")

if __name__ == "__main__":
    rodar_simulacao()

