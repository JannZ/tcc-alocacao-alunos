#!/usr/bin/env python3
"""
Sistema de Alocação de Alunos - Script Principal
Sistema modular que processa alunos e escolas e gera alocação final
"""

import os
import sys
import pandas as pd
from processador_alunos import ProcessadorAlunos
from processador_escolas import ProcessadorEscolas
from sistema_alocacao import SistemaAlocacao

class SistemaAlocacaoCompleto:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.processador_alunos = ProcessadorAlunos(api_key)
        self.processador_escolas = ProcessadorEscolas(api_key)
        self.sistema_alocacao = SistemaAlocacao(api_key)
    
    def executar_processo_completo(self, arquivo_alunos: str, arquivo_escolas: str, config_capacidade: dict = None):
        """
        Executa o processo completo de alocação
        
        Args:
            arquivo_alunos: Caminho para arquivo CSV com dados dos alunos
            arquivo_escolas: Caminho para arquivo CSV com dados das escolas
            config_capacidade: Dict com capacidades específicas das escolas
        """
        print("=" * 80)
        print("SISTEMA DE ALOCAÇÃO DE ALUNOS - PROCESSO COMPLETO")
        print("=" * 80)
        
        # Etapa 1: Processar alunos
        print("\nETAPA 1: PROCESSANDO ALUNOS")
        print("-" * 50)
        alunos_df = self.processador_alunos.processar_alunos_csv(arquivo_alunos)
        alunos_df.to_csv('alunos_processados.csv', index=False)
        print("Alunos processados e salvos em 'alunos_processados.csv'")
        
        # Etapa 2: Processar escolas
        print("\nETAPA 2: PROCESSANDO ESCOLAS")
        print("-" * 50)
        escolas_df = self.processador_escolas.processar_escolas_csv(arquivo_escolas)
        
        # Configurar capacidades se fornecidas
        if config_capacidade:
            escolas_df = self.processador_escolas.configurar_capacidade_escolas(escolas_df, config_capacidade)
        
        escolas_df.to_csv('escolas_processadas.csv', index=False)
        print("Escolas processadas e salvas em 'escolas_processadas.csv'")
        
        # Etapa 3: Gerar alocação
        print("\nETAPA 3: GERANDO ALOCAÇÃO")
        print("-" * 50)
        recomendacoes_df = self.sistema_alocacao.processar_recomendacoes(alunos_df, escolas_df)
        distribuicao_df, escolas_final_df, lista_espera_df = self.sistema_alocacao.gerar_distribuicao_final(recomendacoes_df, escolas_df)
        
        # Salvar resultados
        recomendacoes_df.to_csv('recomendacoes_detalhadas.csv', index=False)
        distribuicao_df.to_csv('distribuicao_final.csv', index=False)
        escolas_final_df.to_csv('escolas_final.csv', index=False)
        
        if not lista_espera_df.empty:
            lista_espera_df.to_csv('lista_espera.csv', index=False)
            print(f"Lista de espera salva em 'lista_espera.csv' ({len(lista_espera_df)} alunos)")
        
        print("\nAlocação gerada com sucesso!")
        
        # Etapa 4: Relatório final
        print("\nETAPA 4: RELATÓRIO FINAL")
        print("-" * 50)
        self.gerar_relatorio_final(alunos_df, escolas_final_df, distribuicao_df)
        
        return {
            'alunos': alunos_df,
            'escolas': escolas_final_df,
            'recomendacoes': recomendacoes_df,
            'distribuicao': distribuicao_df
        }
    
    def gerar_relatorio_final(self, alunos_df: pd.DataFrame, escolas_df: pd.DataFrame, distribuicao_df: pd.DataFrame):
        """Gera relatório final com estatísticas"""
        print("\nESTATÍSTICAS FINAIS")
        print("=" * 60)
        
        # Estatísticas gerais
        print(f"Total de alunos: {len(alunos_df)}")
        print(f"Total de escolas: {len(escolas_df)}")
        print(f"Alunos alocados: {len(distribuicao_df)}")
        
        # Distribuição por escola
        print(f"\nDISTRIBUIÇÃO POR ESCOLA:")
        for idx, escola in escolas_df.iterrows():
            ocupacao_percentual = (escola['vagas_ocupadas'] / escola['capacidade_total']) * 100
            print(f"  {escola['nome_escola']}: {escola['vagas_ocupadas']}/{escola['capacidade_total']} alunos ({ocupacao_percentual:.1f}%)")
        
        # Estatísticas de distância e tempo
        if not distribuicao_df.empty:
            print(f"\nESTATÍSTICAS DE DESLOCAMENTO:")
            print(f"  Distância média: {distribuicao_df['distancia_km'].mean():.2f} km")
            print(f"  Distância máxima: {distribuicao_df['distancia_km'].max():.2f} km")
            print(f"  Tempo médio: {distribuicao_df['duracao_minutos'].mean():.1f} minutos")
            print(f"  Tempo máximo: {distribuicao_df['duracao_minutos'].max():.1f} minutos")
            
            # Alunos com tempo > 20 minutos
            alunos_longos = distribuicao_df[distribuicao_df['duracao_minutos'] > 20]
            print(f"  Alunos com tempo > 20 min: {len(alunos_longos)} ({len(alunos_longos)/len(distribuicao_df)*100:.1f}%)")
        
        # Estatísticas PCD
        alunos_pcd = alunos_df[alunos_df['pcd'] == 1]
        print(f"\nESTATÍSTICAS PCD:")
        print(f"  Total PCD: {len(alunos_pcd)} alunos ({len(alunos_pcd)/len(alunos_df)*100:.1f}%)")
        
        # Estatísticas de notas
        print(f"\nESTATÍSTICAS DE NOTAS:")
        print(f"  Média geral: {alunos_df['nota'].mean():.2f}")
        print(f"  Desvio padrão: {alunos_df['nota'].std():.2f}")
        print(f"  Nota mínima: {alunos_df['nota'].min():.2f}")
        print(f"  Nota máxima: {alunos_df['nota'].max():.2f}")
        
        print(f"\nARQUIVOS GERADOS:")
        print(f"  - alunos_processados.csv: Dados dos alunos com endereços")
        print(f"  - escolas_processadas.csv: Dados das escolas")
        print(f"  - recomendacoes_detalhadas.csv: Todas as recomendações")
        print(f"  - distribuicao_final.csv: Alocação final dos alunos")
        print(f"  - escolas_final.csv: Status final das escolas")

def main():
    """Função principal"""
    print("Sistema de Alocação de Alunos")
    print("=" * 50)
    
    # Configuração da API
    API_KEY = "AIzaSyDFyl5SNJwrCdxNs33UzT1m-FV1gkORjtc"
    
    # Arquivos de entrada (tenta usar Alunos.csv primeiro, depois alunos_simples.csv)
    arquivo_alunos = None
    if os.path.exists("Alunos.csv"):
        arquivo_alunos = "Alunos.csv"
        print("Usando arquivo: Alunos.csv (formato: ID, latitude, longitude, Nota, PCD)")
    elif os.path.exists("alunos_simples.csv"):
        arquivo_alunos = "alunos_simples.csv"
        print("Usando arquivo: alunos_simples.csv (formato: ID, Coordenadas, Nota, PCD)")
    else:
        print("Nenhum arquivo de alunos encontrado!")
        print("\nFormatos aceitos:")
        print("1. Alunos.csv: ID,latitude,longitude,Nota,PCD")
        print("2. alunos_simples.csv: ID,Coordenadas,Nota,PCD")
        return
    
    # Arquivo de escolas
    arquivo_escolas = "Escolas.csv"
    
    # Configuração de capacidades (opcional - apenas se quiser sobrescrever valores do CSV)
    config_capacidade = None  # None significa usar valores do CSV
    
    # Se quiser sobrescrever capacidades específicas, descomente e ajuste:
    # config_capacidade = {
    #     'CE Roger Malhardes': 1200,
    #     'CE Rose Dalmaso': 400
    # }
    
    # Verificar se o arquivo de escolas existe
    if not os.path.exists(arquivo_escolas):
        print(f"Arquivo de escolas não encontrado: {arquivo_escolas}")
        print("\nFormato esperado do arquivo Escolas.csv:")
        print("nome,endereco_original,latitude,longitude,6,7,8,9,EJA,Total")
        print("CE Roger Malhardes,Rua São Pedro...,-22.4275,-42.9663,237,211,156,100,118,822")
        return
    
    # Executar processo completo
    try:
        sistema = SistemaAlocacaoCompleto(API_KEY)
        resultados = sistema.executar_processo_completo(
            arquivo_alunos, 
            arquivo_escolas, 
            config_capacidade
        )
        
        print("\nPROCESSO CONCLUÍDO COM SUCESSO!")
        
    except Exception as e:
        print(f"Erro durante a execução: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
