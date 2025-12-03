# Sistema de Alocação de Alunos - TCC

Este repositório contém o código-fonte e os dados utilizados no Trabalho de Conclusão de Curso sobre **Otimização de Alocação Escolar Utilizando Geoprocessamento**.

## 📋 Sobre o Projeto

O sistema automatiza a distribuição de alunos em escolas públicas, utilizando critérios multicritério:
1.  **Proximidade Geográfica:** Cálculo de distância real de caminhada (Google Maps API).
2.  **Inclusão:** Prioridade para alunos PCD em escolas acessíveis.
3.  **Desempenho:** Critério de desempate acadêmico.
4.  **Otimização:** Balanceamento de carga entre escolas.

## 🚀 Como Executar

### Pré-requisitos
*   Python 3.8+
*   Conta no Google Cloud Platform (para API Key do Maps)

### Instalação

1.  Clone o repositório
2.  Instale as dependências:
    ```bash
    pip install -r requirements.txt
    ```

### Executando a Simulação

Para rodar os 3 cenários de teste (Subdemanda, Equilíbrio e Superdemanda):

```bash
python geocoding/rodar_cenarios_completo.py
```

Isso irá gerar:
*   Arquivos CSV com a distribuição final na pasta `geocoding/cenarios/`.
*   Um relatório HTML consolidado: `relatorio_distribuicao.html`.

## 📂 Estrutura de Arquivos

*   `geocoding/`: Códigos fonte do sistema.
    *   `sistema_alocacao.py`: Núcleo lógico do algoritmo.
    *   `processador_alunos.py` / `processador_escolas.py`: Módulos de ETL.
    *   `rodar_cenarios_completo.py`: Script orquestrador da simulação.
*   `geocoding/cenarios/`: Dados de entrada e saída dos testes.

## ⚠️ Nota sobre API Key

O sistema requer uma chave válida da **Google Distance Matrix API**. Configure-a nos scripts principais antes de executar.

---
*Desenvolvido como requisito para obtenção de grau de Bacharel.*

