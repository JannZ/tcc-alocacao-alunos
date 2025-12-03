# Sistema de Alocação de Alunos - Manual de Uso

## 📋 Visão Geral

Sistema modular para alocação automática de alunos em escolas baseado em critérios de:
- **Proximidade geográfica** (40%)
- **Inclusão e acessibilidade** (25%) 
- **Desempenho acadêmico** (20%)
- **Otimização de distribuição** (15%)

## 🚀 Como Usar

### 1. Preparar os Arquivos

#### Arquivo de Alunos (`alunos_simples.csv`)
Formato obrigatório:
```csv
ID,Coordenadas,Nota,PCD
1,(-22.431341, -42.960244),7.5,0
2,(-22.427957, -42.968969),8.2,1
3,(-22.431248, -42.965073),6.8,0
```

**Colunas:**
- `ID`: Identificador único do aluno
- `Coordenadas`: Latitude e longitude no formato `(lat, lon)`
- `Nota`: Nota acadêmica do aluno (0-10)
- `PCD`: 1 se for PCD, 0 se não for

#### Arquivo de Escolas (`Escolas.csv`)
Formato obrigatório:
```csv
Nome da Escola,Coordenadas 
CE Roger Malhardes,(-22.431341, -42.960244)
CE Rose Dalmaso,(-22.427957, -42.968969)
```

**Colunas:**
- `Nome da Escola`: Nome completo da escola
- `Coordenadas `: Latitude e longitude no formato `(lat, lon)`

### 2. Executar o Sistema

```bash
python sistema_completo.py
```

### 3. Arquivos Gerados

O sistema gera os seguintes arquivos:

- **`alunos_processados.csv`**: Alunos com endereços geocodificados
- **`escolas_processadas.csv`**: Escolas com endereços e capacidades
- **`recomendacoes_detalhadas.csv`**: Todas as recomendações aluno-escola
- **`distribuicao_final.csv`**: Alocação final dos alunos
- **`escolas_final.csv`**: Status final das escolas

## 🔧 Configurações

### Capacidades das Escolas
No arquivo `sistema_completo.py`, você pode configurar as capacidades:

```python
config_capacidade = {
    'CE Roger Malhardes': 1200,
    'CE Rose Dalmaso': 400
}
```

### Pesos dos Critérios
No arquivo `sistema_alocacao.py`, você pode ajustar os pesos:

```python
self.peso_proximidade = 0.40  # 40%
self.peso_inclusao = 0.25      # 25%
self.peso_desempenho = 0.20    # 20%
self.peso_otimizacao = 0.15     # 15%
```

## 📊 Interpretando os Resultados

### `distribuicao_final.csv`
Contém a alocação final com:
- `aluno_id`: ID do aluno
- `escola_atribuida`: Escola onde foi alocado
- `distancia_km`: Distância em quilômetros
- `duracao_minutos`: Tempo de caminhada em minutos
- `score_total`: Score final da alocação

### `recomendacoes_detalhadas.csv`
Contém todas as combinações aluno-escola com:
- `ranking`: Posição da recomendação (1 = melhor)
- `score_total`: Score calculado
- `distancia_texto`: Distância formatada
- `duracao_texto`: Duração formatada

## 🔍 Exemplo de Uso

1. **Criar arquivo de alunos** com formato correto
2. **Verificar arquivo Escolas.csv** existe
3. **Executar**: `python sistema_completo.py`
4. **Analisar resultados** nos arquivos gerados

## ⚠️ Requisitos

- Python 3.7+
- Chave da API do Google Maps
- Arquivos CSV no formato correto
- Conexão com internet (para geocoding)

## 🆘 Solução de Problemas

### Erro de arquivo não encontrado
- Verifique se os arquivos estão na pasta correta
- Confirme os nomes dos arquivos

### Erro de formato de coordenadas
- Use formato: `(latitude, longitude)`
- Exemplo: `(-22.431341, -42.960244)`

### Erro de API
- Verifique se a chave da API está correta
- Confirme se as APIs estão habilitadas no Google Cloud

## 📈 Estatísticas Geradas

O sistema gera automaticamente:
- Distribuição por escola
- Tempos médios e máximos de deslocamento
- Estatísticas de alunos PCD
- Estatísticas de notas
- Taxa de ocupação das escolas
