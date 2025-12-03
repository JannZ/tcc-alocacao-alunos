#!/usr/bin/env python3
"""
Sistema de Alocação - Sistema Modular
Aloca alunos nas escolas baseado em critérios de proximidade, inclusão e desempenho
"""

import pandas as pd
import requests
import time
from typing import Dict, List, Tuple
import numpy as np

class SistemaAlocacao:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.distance_matrix_url = "https://maps.googleapis.com/maps/api/distancematrix/json"
        self.delay = 0.1
        
        # Pesos dos critérios
        self.peso_proximidade = 0.40  # 40%
        self.peso_inclusao = 0.25      # 25%
        self.peso_desempenho = 0.20    # 20%
        self.peso_otimizacao = 0.15     # 15%
    
    def calcular_distancia_google_maps(self, endereco_origem: str, endereco_destino: str, max_retries: int = 3) -> Dict:
        """Calcula distância real usando Google Maps Distance Matrix API"""
        for attempt in range(max_retries):
            try:
                params = {
                    'origins': endereco_origem,
                    'destinations': endereco_destino,
                    'key': self.api_key,
                    'mode': 'walking',  # Modo de transporte: walking, driving, transit
                    'units': 'metric',
                    'language': 'pt-BR'
                }
                
                response = requests.get(self.distance_matrix_url, params=params, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                
                if data['status'] == 'OK' and data['rows']:
                    row = data['rows'][0]
                    if row['elements'] and row['elements'][0]['status'] == 'OK':
                        element = row['elements'][0]
                        
                        distancia_texto = element['distance']['text']
                        distancia_valor = element['distance']['value']  # em metros
                        duracao_texto = element['duration']['text']
                        duracao_valor = element['duration']['value']  # em segundos
                        
                        return {
                            'distancia_km': distancia_valor / 1000,  # converter para km
                            'distancia_texto': distancia_texto,
                            'duracao_minutos': duracao_valor / 60,  # converter para minutos
                            'duracao_texto': duracao_texto,
                            'status': 'success'
                        }
                    else:
                        return {
                            'distancia_km': float('inf'),
                            'distancia_texto': 'N/A',
                            'duracao_minutos': float('inf'),
                            'duracao_texto': 'N/A',
                            'status': 'api_error'
                        }
                else:
                    return {
                        'distancia_km': float('inf'),
                        'distancia_texto': 'N/A',
                        'duracao_minutos': float('inf'),
                        'duracao_texto': 'N/A',
                        'status': f"api_error_{data['status']}"
                    }
                    
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    time.sleep(self.delay * (attempt + 1))
                else:
                    return {
                        'distancia_km': float('inf'),
                        'distancia_texto': 'N/A',
                        'duracao_minutos': float('inf'),
                        'duracao_texto': 'N/A',
                        'status': 'request_error'
                    }
        
        time.sleep(self.delay)
    
    def calcular_score_proximidade(self, distancia_km: float) -> float:
        """Calcula score de proximidade (quanto menor a distância, maior o score)"""
        if distancia_km == float('inf'):
            return 0.0
        
        # Score máximo para distância 0, decresce exponencialmente
        max_score = 1.0
        decay_factor = 2.0  # Fator de decaimento
        
        score = max_score * np.exp(-decay_factor * distancia_km)
        return min(score, max_score)
    
    def calcular_score_inclusao(self, aluno_pcd: int, escola_acessivel: bool = True) -> float:
        """Calcula score de inclusão (PCD tem prioridade em escolas acessíveis)"""
        if aluno_pcd == 1 and escola_acessivel:
            return 1.0  # Score máximo para PCD em escola acessível
        elif aluno_pcd == 1 and not escola_acessivel:
            return 0.3  # Score reduzido para PCD em escola não acessível
        else:
            return 0.5  # Score neutro para não PCD
    
    def calcular_score_desempenho(self, nota_aluno: float, nota_minima: float = 0, nota_maxima: float = 10) -> float:
        """Calcula score de desempenho baseado na nota do aluno"""
        # Normalizar nota entre 0 e 1
        nota_normalizada = (nota_aluno - nota_minima) / (nota_maxima - nota_minima)
        nota_normalizada = max(0, min(1, nota_normalizada))  # Clamp entre 0 e 1
        
        return nota_normalizada
    
    def calcular_score_otimizacao(self, vagas_disponiveis: int, capacidade_total: int) -> float:
        """Calcula score de otimização (prefere escolas com mais vagas)"""
        if capacidade_total == 0:
            return 0.0
        
        taxa_ocupacao = vagas_disponiveis / capacidade_total
        return taxa_ocupacao
    
    def calcular_score_total(self, aluno: Dict, escola: Dict, distancia_info: Dict) -> float:
        """Calcula score total combinando todos os critérios"""
        
        # Score de proximidade
        score_prox = self.calcular_score_proximidade(distancia_info['distancia_km'])
        
        # Score de inclusão (assumindo que todas as escolas são acessíveis por enquanto)
        score_inclusao = self.calcular_score_inclusao(aluno['pcd'], escola_acessivel=True)
        
        # Score de desempenho
        score_desempenho = self.calcular_score_desempenho(aluno['nota'])
        
        # Score de otimização
        score_otimizacao = self.calcular_score_otimizacao(escola['vagas_disponiveis'], escola['capacidade_total'])
        
        # Score total ponderado
        score_total = (
            self.peso_proximidade * score_prox +
            self.peso_inclusao * score_inclusao +
            self.peso_desempenho * score_desempenho +
            self.peso_otimizacao * score_otimizacao
        )
        
        return score_total
    
    def processar_recomendacoes(self, alunos_df: pd.DataFrame, escolas_df: pd.DataFrame) -> pd.DataFrame:
        """Processa recomendações para todos os alunos"""
        print("=" * 60)
        print("SISTEMA DE ALOCAÇÃO")
        print("=" * 60)
        print("Critérios implementados:")
        print(f"- Proximidade geográfica ({self.peso_proximidade*100:.0f}%)")
        print(f"- Inclusão e acessibilidade ({self.peso_inclusao*100:.0f}%)")
        print(f"- Desempenho acadêmico ({self.peso_desempenho*100:.0f}%)")
        print(f"- Estratégia de otimização ({self.peso_otimizacao*100:.0f}%)")
        print("=" * 60)
        
        recomendacoes = []
        total_combinacoes = len(alunos_df) * len(escolas_df)
        combinacao_atual = 0
        
        print(f"Iniciando processamento de {total_combinacoes} combinações...")
        
        for idx_aluno, aluno in alunos_df.iterrows():
            if idx_aluno % 100 == 0:
                print(f"Processando aluno {idx_aluno + 1}/{len(alunos_df)}")
            
            for idx_escola, escola in escolas_df.iterrows():
                combinacao_atual += 1
                
                # Calcular distância usando Google Maps
                distancia_info = self.calcular_distancia_google_maps(
                    aluno['endereco'], 
                    escola['endereco']
                )
                
                # Calcular score total
                score_total = self.calcular_score_total(aluno, escola, distancia_info)
                
                # Criar recomendação
                recomendacao = {
                    'aluno_id': aluno['id_aluno'],
                    'escola_id': escola['escola_id'],
                    'escola_nome': escola['nome_escola'],
                    'distancia_km': distancia_info['distancia_km'],
                    'distancia_texto': distancia_info['distancia_texto'],
                    'duracao_minutos': distancia_info['duracao_minutos'],
                    'duracao_texto': distancia_info['duracao_texto'],
                    'score_total': score_total,
                    'status_api': distancia_info['status']
                }
                
                recomendacoes.append(recomendacao)
        
        # Converter para DataFrame
        recomendacoes_df = pd.DataFrame(recomendacoes)
        
        # Ordenar por aluno e score (maior score primeiro)
        recomendacoes_df = recomendacoes_df.sort_values(['aluno_id', 'score_total'], ascending=[True, False])
        
        # Adicionar ranking para cada aluno
        recomendacoes_df['ranking'] = recomendacoes_df.groupby('aluno_id').cumcount() + 1
        
        return recomendacoes_df
    
    def gerar_distribuicao_final(self, recomendacoes_df: pd.DataFrame, escolas_df: pd.DataFrame) -> pd.DataFrame:
        """Gera distribuição final dos alunos nas escolas"""
        print("\nGerando distribuição final...")
        
        # Inicializar contadores de vagas
        escolas_df = escolas_df.copy()
        escolas_df['vagas_ocupadas'] = 0
        
        distribuicao_final = []
        
        # Processar alunos em ordem de melhor score
        for aluno_id in recomendacoes_df['aluno_id'].unique():
            # Pegar a melhor recomendação para este aluno
            melhor_recomendacao = recomendacoes_df[
                (recomendacoes_df['aluno_id'] == aluno_id) & 
                (recomendacoes_df['ranking'] == 1)
            ].iloc[0]
            
            escola_id = melhor_recomendacao['escola_id']
            
            # Verificar se há vagas disponíveis
            escola_idx = escolas_df[escolas_df['escola_id'] == escola_id].index[0]
            
            if escolas_df.loc[escola_idx, 'vagas_ocupadas'] < escolas_df.loc[escola_idx, 'capacidade_total']:
                # Alocar aluno
                escolas_df.loc[escola_idx, 'vagas_ocupadas'] += 1
                
                distribuicao_final.append({
                    'aluno_id': aluno_id,
                    'escola_atribuida': melhor_recomendacao['escola_nome'],
                    'escola_id': escola_id,
                    'distancia_km': melhor_recomendacao['distancia_km'],
                    'distancia_texto': melhor_recomendacao['distancia_texto'],
                    'duracao_minutos': melhor_recomendacao['duracao_minutos'],
                    'duracao_texto': melhor_recomendacao['duracao_texto'],
                    'score_total': melhor_recomendacao['score_total']
                })
            else:
                # Escola lotada, tentar próxima melhor opção
                segunda_opcao = recomendacoes_df[
                    (recomendacoes_df['aluno_id'] == aluno_id) & 
                    (recomendacoes_df['ranking'] == 2)
                ]
                
                if not segunda_opcao.empty:
                    segunda_opcao = segunda_opcao.iloc[0]
                    escola_id_2 = segunda_opcao['escola_id']
                    escola_idx_2 = escolas_df[escolas_df['escola_id'] == escola_id_2].index[0]
                    
                    if escolas_df.loc[escola_idx_2, 'vagas_ocupadas'] < escolas_df.loc[escola_idx_2, 'capacidade_total']:
                        escolas_df.loc[escola_idx_2, 'vagas_ocupadas'] += 1
                        
                        distribuicao_final.append({
                            'aluno_id': aluno_id,
                            'escola_atribuida': segunda_opcao['escola_nome'],
                            'escola_id': escola_id_2,
                            'distancia_km': segunda_opcao['distancia_km'],
                            'distancia_texto': segunda_opcao['distancia_texto'],
                            'duracao_minutos': segunda_opcao['duracao_minutos'],
                            'duracao_texto': segunda_opcao['duracao_texto'],
                            'score_total': segunda_opcao['score_total']
                        })
        
        distribuicao_df = pd.DataFrame(distribuicao_final)
        
        # Identificar alunos não alocados (Lista de Espera)
        if not distribuicao_df.empty:
            alocados_ids = distribuicao_df['aluno_id'].unique()
            todos_ids = recomendacoes_df['aluno_id'].unique()
            nao_alocados_ids = list(set(todos_ids) - set(alocados_ids))
            
            if nao_alocados_ids:
                print(f"\nATENÇÃO: {len(nao_alocados_ids)} alunos não foram alocados e entraram na Lista de Espera.")
                
                # Criar DataFrame da Lista de Espera
                # Pegar a melhor recomendação (Rank 1) para mostrar na lista de espera como referência
                lista_espera = recomendacoes_df[
                    (recomendacoes_df['aluno_id'].isin(nao_alocados_ids)) &
                    (recomendacoes_df['ranking'] == 1)
                ].copy()
                
                lista_espera['status'] = 'Lista de Espera'
                
                # Retornar também a lista de espera
                return distribuicao_df, escolas_df, lista_espera
        
        return distribuicao_df, escolas_df, pd.DataFrame()
        print("\n" + "=" * 60)
        print("ESTATÍSTICAS DA DISTRIBUIÇÃO")
        print("=" * 60)
        
        print("\nDistribuição por escola:")
        for idx, escola in escolas_df.iterrows():
            print(f"  {escola['nome_escola']}: {escola['vagas_ocupadas']} alunos")
        
        if not distribuicao_df.empty:
            print(f"\nDistância média: {distribuicao_df['distancia_km'].mean():.2f} km")
            print(f"Distância máxima: {distribuicao_df['distancia_km'].max():.2f} km")
            print(f"Duração média: {distribuicao_df['duracao_minutos'].mean():.1f} minutos")
            print(f"Duração máxima: {distribuicao_df['duracao_minutos'].max():.1f} minutos")
            print(f"Score médio: {distribuicao_df['score_total'].mean():.3f}")
            print(f"Score mínimo: {distribuicao_df['score_total'].min():.3f}")
        
        # Se a lista de espera não foi calculada antes (caso de sucesso total), retornar vazia
        return distribuicao_df, escolas_df, pd.DataFrame()

def main():
    """Função principal para teste"""
    # Usar a chave da API que já foi testada
    API_KEY = "AIzaSyDFyl5SNJwrCdxNs33UzT1m-FV1gkORjtc"
    
    sistema = SistemaAlocacao(API_KEY)
    
    # Carregar dados processados
    try:
        alunos_df = pd.read_csv('alunos_processados.csv')
        escolas_df = pd.read_csv('escolas_processadas.csv')
        
        # Processar recomendações
        recomendacoes_df = sistema.processar_recomendacoes(alunos_df, escolas_df)
        
        # Gerar distribuição final
        distribuicao_df, escolas_final_df = sistema.gerar_distribuicao_final(recomendacoes_df, escolas_df)
        
        # Salvar resultados
        recomendacoes_df.to_csv('recomendacoes_detalhadas.csv', index=False)
        distribuicao_df.to_csv('distribuicao_final.csv', index=False)
        escolas_final_df.to_csv('escolas_final.csv', index=False)
        
        print(f"\nArquivos gerados:")
        print(f"- recomendacoes_detalhadas.csv: Todas as recomendações")
        print(f"- distribuicao_final.csv: Distribuição final dos alunos")
        print(f"- escolas_final.csv: Status final das escolas")
        
    except FileNotFoundError as e:
        print(f"Arquivo não encontrado: {e}")
        print("Execute primeiro os processadores de alunos e escolas.")

if __name__ == "__main__":
    main()
