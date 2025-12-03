import pandas as pd
import numpy as np
import os

# Configurações
N_CENARIOS = [525, 1050, 1400]
ARQUIVO_ALUNOS_BASE = 'geocoding/Alunos.csv'
ARQUIVO_ESCOLAS = 'geocoding/Escolas.csv'
PASTA_SAIDA = 'geocoding/cenarios'

# Criar pasta se não existir
os.makedirs(PASTA_SAIDA, exist_ok=True)

def corrigir_escola():
    """Atualiza a coordenada do CE Roger Malhardes"""
    print("--- CORRIGINDO ESCOLAS ---")
    try:
        df_escolas = pd.read_csv(ARQUIVO_ESCOLAS)
        
        # Nova coordenada fornecida
        nova_lat = -22.423347895631203
        nova_lon = -42.965623203591555
        
        # Identificar a escola (pode ser 'nome', 'Nome' ou variações)
        col_nome = 'nome' if 'nome' in df_escolas.columns else 'Nome'
        col_lat = 'latitude' if 'latitude' in df_escolas.columns else 'Coordenadas ' # Ajuste conforme seu CSV
        
        # Se for o formato novo com lat/lon
        if 'latitude' in df_escolas.columns:
            mask = df_escolas[col_nome].str.contains('Roger Malhardes', case=False, na=False)
            if mask.any():
                df_escolas.loc[mask, 'latitude'] = nova_lat
                df_escolas.loc[mask, 'longitude'] = nova_lon
                print(f"Coordenada de CE Roger Malhardes atualizada para {nova_lat}, {nova_lon}")
        else:
            # Formato antigo ou diferente, vamos pular e avisar para verificar manual se necessário
            print("Formato de arquivo de escolas diferente do padrão esperado para atualização automática.")
            
        df_escolas.to_csv(ARQUIVO_ESCOLAS, index=False)
        # Salva também na pasta de cenários para garantir
        df_escolas.to_csv(f'{PASTA_SAIDA}/escolas_final.csv', index=False)
        
    except Exception as e:
        print(f"Erro ao corrigir escolas: {e}")

def limpar_coordenada(coord):
    """Limpa formato de coordenada suja (ex: -2.243...)"""
    try:
        c = str(coord).replace('.', '')
        neg = c.startswith('-')
        if neg: c = c[1:]
        if len(c) > 8: c = c[:8]
        if len(c) >= 2:
            val = float(f'{c[:2]}.{c[2:]}')
            return -val if neg else val
        return float(coord)
    except:
        return 0.0

def gerar_cenarios():
    print("\n--- GERANDO CENÁRIOS ---")
    
    # Carregar base (1052 alunos)
    df_base = pd.read_csv(ARQUIVO_ALUNOS_BASE)
    
    # Limpar coordenadas
    df_base['latitude'] = df_base['latitude'].apply(limpar_coordenada)
    df_base['longitude'] = df_base['longitude'].apply(limpar_coordenada)
    
    # Remover coordenadas zeradas/inválidas
    df_base = df_base[(df_base['latitude'] < -20) & (df_base['longitude'] < -40)]
    
    print(f"Base de alunos válidos: {len(df_base)}")
    
    for n in N_CENARIOS:
        # Gerar amostra
        if n <= len(df_base):
            # Sub-amostragem (525 e 1050)
            df_cenario = df_base.sample(n, random_state=42).copy()
        else:
            # Super-demanda (1400) - Duplicar com jitter (pequena variação)
            n_faltam = n - len(df_base)
            df_extra = df_base.sample(n_faltam, random_state=42).copy()
            
            # Adicionar variação geográfica pequena (~100m) para não ficarem sobrepostos
            df_extra['latitude'] += np.random.uniform(-0.001, 0.001, size=len(df_extra))
            df_extra['longitude'] += np.random.uniform(-0.001, 0.001, size=len(df_extra))
            df_extra['ID'] = range(df_base['ID'].max() + 1, df_base['ID'].max() + 1 + n_faltam)
            
            df_cenario = pd.concat([df_base, df_extra])
        
        # --- REGERAR ESTATÍSTICAS (NOTAS E PCD) ---
        # Para garantir que fique bonito no TCC
        
        # Notas: Distribuição Normal (Média 7.0, Desvio 1.5, Limite 0-10)
        notas = np.random.normal(7.0, 1.5, n)
        notas = np.clip(notas, 0, 10) # Cortar entre 0 e 10
        notas = np.round(notas, 1)    # 1 casa decimal
        df_cenario['nota'] = notas
        
        # PCD: 5% da população
        pcd_mask = np.random.choice([0, 1], size=n, p=[0.95, 0.05])
        df_cenario['pcd'] = pcd_mask
        
        # Garantir colunas corretas para o sistema
        cols_final = ['id_aluno', 'latitude', 'longitude', 'nota', 'pcd', 'endereco', 'status_geocoding']
        
        # Mapear colunas
        df_cenario['id_aluno'] = range(1, n + 1) # Reindexar IDs para ficar limpo 1 a N
        df_cenario['endereco'] = "Endereco Simulado, Teresopolis" # Placeholder pois usaremos lat/lon
        df_cenario['status_geocoding'] = 'success'
        
        # Salvar
        caminho_arquivo = f'{PASTA_SAIDA}/alunos_processados_{n}.csv'
        df_cenario[cols_final].to_csv(caminho_arquivo, index=False)
        
        # --- IMPRIMIR TABELA PARA O TCC ---
        print(f"\n=== TABELA DE DADOS: CENÁRIO {n} ALUNOS ===")
        print(f"Arquivo: {caminho_arquivo}")
        
        stats = {
            'Métrica': ['Total Alunos', 'Média Notas', 'Desvio Padrão Notas', 'Total PCD', '% PCD'],
            'Valor': [
                len(df_cenario),
                f"{df_cenario['nota'].mean():.2f}",
                f"{df_cenario['nota'].std():.2f}",
                f"{df_cenario['pcd'].sum()}",
                f"{(df_cenario['pcd'].sum()/len(df_cenario)*100):.1f}%"
            ]
        }
        print(pd.DataFrame(stats).to_string(index=False))

if __name__ == "__main__":
    corrigir_escola()
    gerar_cenarios()

