# Como Adicionar Novas Escolas ao Sistema

## Método 1: Adicionar diretamente no CSV (Recomendado)

### Formato do arquivo `Escolas.csv`:
```csv
nome,endereco_original,latitude,longitude,6,7,8,9,EJA,Total
CE Roger Malhardes,"Rua São Pedro, s/nº – Bairro São Pedro",-22.427588,-42.966366,237,211,156,100,118,822
CE Rose Dalmaso,"Rua Palmira Mª de Oliveira, 131 – Bairro São Pedro",-22.430737,-42.966152,74,78,66,52,0,270
Nova Escola,"Rua Exemplo, 123",-22.431341,-42.960244,50,50,50,50,20,220
```

### Explicação das colunas:
- **nome**: Nome completo da escola
- **endereco_original**: Endereço descritivo (opcional, pode deixar vazio)
- **latitude**: Coordenada de latitude (formato decimal: -22.xxxxxx)
- **longitude**: Coordenada de longitude (formato decimal: -42.xxxxxx)
- **6, 7, 8, 9**: Número de vagas por série (6º, 7º, 8º, 9º ano)
- **EJA**: Vagas para Educação de Jovens e Adultos
- **Total**: Capacidade total de alunos (soma de todas as séries)

### Passos:
1. Abra o arquivo `Escolas.csv`
2. Adicione uma nova linha com os dados da escola
3. Salve o arquivo
4. Execute o sistema: `python sistema_completo.py`

O sistema irá:
- ✅ Detectar automaticamente a nova escola
- ✅ Fazer geocoding reverso para obter o endereço completo
- ✅ Processar todas as informações
- ✅ Incluir na alocação de alunos

---

## Método 2: Usar a função Python programaticamente

Se preferir adicionar escolas via código Python:

```python
from processador_escolas import ProcessadorEscolas
import pandas as pd

# Configurar API
API_KEY = "sua_chave_api"
processador = ProcessadorEscolas(API_KEY)

# Carregar escolas existentes
escolas_df = processador.processar_escolas_csv('Escolas.csv')

# Adicionar nova escola
escolas_df = processador.adicionar_escola(
    escolas_df,
    nome="Nova Escola Municipal",
    latitude=-22.431341,
    longitude=-42.960244,
    capacidade_total=500,
    endereco_original="Rua Exemplo, 123 - Teresópolis",
    vagas_6=100,
    vagas_7=100,
    vagas_8=100,
    vagas_9=100,
    vagas_eja=100
)

# Salvar escolas atualizadas
escolas_df.to_csv('Escolas.csv', index=False)
```

---

## Método 3: Remover escolas

Para remover uma escola, basta deletar a linha correspondente no arquivo `Escolas.csv`.

---

## Notas Importantes:

1. **Coordenadas**: Use formato decimal (ex: -22.427588) não formato com pontos extras
2. **Capacidade Total**: Deve ser igual à soma das vagas por série, ou pode ser diferente se necessário
3. **Geocoding Automático**: O sistema automaticamente converte coordenadas em endereços completos usando a API do Google Maps
4. **ID Automático**: Os IDs das escolas são gerados automaticamente, não é necessário definir manualmente

---

## Exemplo Completo de Adição:

1. Obtenha as coordenadas da escola (Google Maps, GPS, etc.)
   - Exemplo: -22.431341, -42.960244

2. Determine as vagas por série:
   - 6º ano: 100 vagas
   - 7º ano: 100 vagas
   - 8º ano: 100 vagas
   - 9º ano: 100 vagas
   - EJA: 50 vagas
   - Total: 450 vagas

3. Adicione no CSV:
```csv
nome,endereco_original,latitude,longitude,6,7,8,9,EJA,Total
Nova Escola,"Rua Nova, 456",-22.431341,-42.960244,100,100,100,100,50,450
```

4. Execute o sistema!
