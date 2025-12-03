import pandas as pd
import os

def gerar_lista_espera():
    print("--- GERANDO LISTA DE ESPERA PRIORIZADA (CENÁRIO 1400) ---")
    
    # Caminhos
    path_todos = 'geocoding/cenarios/alunos_processados_1400.csv'
    path_alocados = 'geocoding/cenarios/distribuicao_final_1400.csv'
    path_scores = 'geocoding/cenarios/recomendacoes_detalhadas_1400.csv'
    path_saida = 'geocoding/cenarios/lista_espera_priorizada.csv'
    
    # Carregar dados
    if not os.path.exists(path_todos) or not os.path.exists(path_alocados):
        print("Arquivos do cenário 1400 não encontrados. Rode a simulação primeiro.")
        return

    df_todos = pd.read_csv(path_todos)
    df_alocados = pd.read_csv(path_alocados)
    df_scores = pd.read_csv(path_scores)
    
    print(f"Total de Alunos: {len(df_todos)}")
    print(f"Alunos Alocados: {len(df_alocados)}")
    
    # Identificar IDs
    ids_todos = set(df_todos['id_aluno'])
    ids_alocados = set(df_alocados['aluno_id'])
    ids_espera = list(ids_todos - ids_alocados)
    
    print(f"Alunos na Espera: {len(ids_espera)}")
    
    if len(ids_espera) == 0:
        print("Nenhum aluno em espera.")
        return

    # Pegar o melhor score de cada aluno não alocado
    # O arquivo de recomendações tem várias linhas por aluno (uma para cada escola)
    # Vamos pegar a linha com o maior score_total para cada aluno da espera
    
    # Filtrar recomendações apenas dos alunos em espera
    df_espera_scores = df_scores[df_scores['aluno_id'].isin(ids_espera)].copy()
    
    # Pegar a melhor escola (Ranking 1) para mostrar qual seria a preferência dele
    # Ordenar por score decrescente
    df_lista_final = df_espera_scores.sort_values('score_total', ascending=False)
    
    # Manter apenas a melhor opção de cada aluno (remove duplicatas de aluno, mantendo o maior score)
    df_lista_final = df_lista_final.drop_duplicates(subset=['aluno_id'], keep='first')
    
    # Selecionar colunas para o relatório
    cols_export = [
        'aluno_id', 
        'score_total', 
        'escola_nome', 
        'distancia_km', 
        'duracao_minutos'
    ]
    
    # Adicionar dados do aluno (Nota, PCD)
    df_lista_final = pd.merge(df_lista_final, df_todos[['id_aluno', 'nota', 'pcd']], left_on='aluno_id', right_on='id_aluno')
    
    # Reordenar final (Prioridade máxima no topo)
    df_lista_final = df_lista_final.sort_values('score_total', ascending=False)
    
    # Salvar
    df_lista_final.to_csv(path_saida, index=False)
    
    print(f"\nLista de espera gerada com sucesso: {path_saida}")
    print("\nTOP 5 ALUNOS DA LISTA DE ESPERA (PRIORIDADE):")
    print(df_lista_final[['aluno_id', 'score_total', 'pcd', 'nota', 'escola_nome']].head(5).to_string(index=False))

if __name__ == "__main__":
    gerar_lista_espera()

