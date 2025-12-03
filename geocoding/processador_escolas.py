#!/usr/bin/env python3
"""
Processador de Escolas - Sistema Modular
Processa arquivo Escolas.csv e prepara dados para alocação
"""

import pandas as pd
import requests
import time
from typing import Dict, List

class ProcessadorEscolas:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api/geocode/json"
        self.delay = 0.1
        
    def parse_coordinates(self, coord_str: str) -> tuple:
        """Extrai latitude e longitude de uma string de coordenadas"""
        try:
            # Remove parênteses e espaços, divide por vírgula
            clean_str = coord_str.strip('()').replace(' ', '')
            lat, lon = clean_str.split(',')
            return float(lat), float(lon)
        except:
            raise ValueError(f"Formato de coordenadas inválido: {coord_str}")
    
    def reverse_geocode(self, latitude: float, longitude: float, max_retries: int = 3) -> Dict:
        """Converte coordenadas em endereço usando Google Maps API"""
        for attempt in range(max_retries):
            try:
                params = {
                    'latlng': f"{latitude},{longitude}",
                    'key': self.api_key,
                    'language': 'pt-BR'
                }
                
                response = requests.get(self.base_url, params=params, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                
                if data['status'] == 'OK' and data['results']:
                    result = data['results'][0]
                    return {
                        'latitude': latitude,
                        'longitude': longitude,
                        'formatted_address': result['formatted_address'],
                        'status': 'success'
                    }
                else:
                    return {
                        'latitude': latitude,
                        'longitude': longitude,
                        'formatted_address': None,
                        'status': 'not_found'
                    }
                    
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    time.sleep(self.delay * (attempt + 1))
                else:
                    return {
                        'latitude': latitude,
                        'longitude': longitude,
                        'formatted_address': None,
                        'status': 'request_error'
                    }
        
        time.sleep(self.delay)
    
    def corrigir_coordenada(self, coord: str) -> float:
        """
        Corrige coordenadas com pontos extras (formato Excel)
        Ex: -2.243.134.122.987.150 -> -22.431341
        """
        try:
            # Remove todos os pontos e converte para float
            coord_limpa = str(coord).replace('.', '')
            
            # Remove o sinal negativo temporariamente
            negativo = coord_limpa.startswith('-')
            if negativo:
                coord_limpa = coord_limpa[1:]
            
            # Se tem muitos dígitos, pega os primeiros 8
            if len(coord_limpa) > 8:
                coord_limpa = coord_limpa[:8]
            
            # Reconstrói como decimal: primeiros 2 dígitos antes do ponto
            parte_inteira = coord_limpa[:2]
            parte_decimal = coord_limpa[2:]
            
            # Limita parte decimal a 6 dígitos
            if len(parte_decimal) > 6:
                parte_decimal = parte_decimal[:6]
            
            coord_final = f"{'-' if negativo else ''}{parte_inteira}.{parte_decimal}"
            return float(coord_final)
        except:
            try:
                return float(str(coord).replace('.', ''))
            except:
                raise ValueError(f"Não foi possível corrigir coordenada: {coord}")
    
    def processar_escolas_csv(self, arquivo_csv: str) -> pd.DataFrame:
        """
        Processa arquivo Escolas.csv e prepara dados para alocação
        
        Formato esperado:
        Formato 1: nome, endereco_original, latitude, longitude, 6, 7, 8, 9, EJA, Total
        Formato 2: Nome, Coordenadas (formato antigo para compatibilidade)
        """
        print("=" * 60)
        print("PROCESSADOR DE ESCOLAS")
        print("=" * 60)
        
        # Carregar dados
        df = pd.read_csv(arquivo_csv)
        print(f"Arquivo carregado: {arquivo_csv}")
        print(f"Total de escolas: {len(df)}")
        
        # Detectar formato do arquivo
        formato_novo = 'nome' in df.columns and 'latitude' in df.columns and 'Total' in df.columns
        formato_antigo = 'Nome' in df.columns and 'Coordenadas ' in df.columns
        
        if not formato_novo and not formato_antigo:
            raise ValueError("Formato de arquivo não reconhecido. Use o formato novo (nome, latitude, longitude, Total) ou antigo (Nome, Coordenadas)")
        
        # Processar cada escola
        escolas_processadas = []
        
        for idx, row in df.iterrows():
            if formato_novo:
                nome_escola = row['nome']
                lat_str = str(row['latitude'])
                lon_str = str(row['longitude'])
                
                # Corrigir coordenadas se necessário
                try:
                    lat = self.corrigir_coordenada(lat_str)
                    lon = self.corrigir_coordenada(lon_str)
                except ValueError as e:
                    print(f"Erro nas coordenadas da escola {nome_escola}: {e}")
                    continue
                
                # Obter capacidade total (coluna 'Total')
                capacidade_total = int(row['Total']) if pd.notna(row['Total']) else 500
                
                # Obter vagas por série (opcional, para relatórios futuros)
                vagas_6 = int(row['6']) if '6' in row and pd.notna(row['6']) else 0
                vagas_7 = int(row['7']) if '7' in row and pd.notna(row['7']) else 0
                vagas_8 = int(row['8']) if '8' in row and pd.notna(row['8']) else 0
                vagas_9 = int(row['9']) if '9' in row and pd.notna(row['9']) else 0
                vagas_eja = int(row['EJA']) if 'EJA' in row and pd.notna(row['EJA']) else 0
                
                # Endereço original (se disponível)
                endereco_original = row.get('endereco_original', '')
            else:
                # Formato antigo para compatibilidade
                nome_escola = row['Nome']
                coordenadas = row['Coordenadas ']
                
                # Parse das coordenadas
                try:
                    lat, lon = self.parse_coordinates(coordenadas)
                except ValueError as e:
                    print(f"Erro nas coordenadas da escola {nome_escola}: {e}")
                    continue
                
                capacidade_total = 500  # Padrão
                vagas_6 = vagas_7 = vagas_8 = vagas_9 = vagas_eja = 0
                endereco_original = ''
            
            print(f"Processando escola: {nome_escola}")
            
            # Geocoding reverso
            geocoding_result = self.reverse_geocode(lat, lon)
            
            # Criar registro da escola
            escola_data = {
                'escola_id': idx + 1,
                'nome_escola': nome_escola,
                'latitude': lat,
                'longitude': lon,
                'endereco': geocoding_result['formatted_address'],
                'endereco_original': endereco_original,
                'status_geocoding': geocoding_result['status'],
                'capacidade_total': capacidade_total,
                'vagas_disponiveis': capacidade_total,  # Inicialmente todas disponíveis
                # Vagas por série (para relatórios futuros)
                'vagas_6': vagas_6,
                'vagas_7': vagas_7,
                'vagas_8': vagas_8,
                'vagas_9': vagas_9,
                'vagas_eja': vagas_eja
            }
            
            escolas_processadas.append(escola_data)
        
        # Converter para DataFrame
        escolas_df = pd.DataFrame(escolas_processadas)
        
        # Estatísticas
        print("\n" + "=" * 60)
        print("ESTATÍSTICAS FINAIS")
        print("=" * 60)
        print(f"Total de escolas: {len(escolas_df)}")
        print(f"Geocoding bem-sucedido: {len(escolas_df[escolas_df['status_geocoding'] == 'success'])}")
        print(f"Erros de geocoding: {len(escolas_df[escolas_df['status_geocoding'] != 'success'])}")
        
        print(f"\nESCOLAS PROCESSADAS:")
        for idx, row in escolas_df.iterrows():
            print(f"  {row['escola_id']}. {row['nome_escola']}")
            print(f"     Endereço: {row['endereco']}")
            print(f"     Capacidade Total: {row['capacidade_total']} alunos")
            if row['vagas_6'] > 0 or row['vagas_7'] > 0:
                print(f"     Vagas por série: 6º={row['vagas_6']}, 7º={row['vagas_7']}, 8º={row['vagas_8']}, 9º={row['vagas_9']}, EJA={row['vagas_eja']}")
        
        return escolas_df
    
    def configurar_capacidade_escolas(self, escolas_df: pd.DataFrame, config_capacidade: Dict[str, int] = None) -> pd.DataFrame:
        """
        Configura a capacidade de cada escola (opcional, para sobrescrever valores do CSV)
        
        Args:
            escolas_df: DataFrame com as escolas
            config_capacidade: Dict com nome da escola -> capacidade
        """
        if config_capacidade:
            for nome_escola, capacidade in config_capacidade.items():
                mask = escolas_df['nome_escola'] == nome_escola
                if mask.any():
                    escolas_df.loc[mask, 'capacidade_total'] = capacidade
                    escolas_df.loc[mask, 'vagas_disponiveis'] = capacidade
                    print(f"Capacidade da {nome_escola} configurada para {capacidade} alunos")
        else:
            # Se não há configuração manual, as capacidades já vêm do CSV
            print("Usando capacidades do arquivo CSV")
        
        return escolas_df
    
    def adicionar_escola(self, escolas_df: pd.DataFrame, nome: str, latitude: float, longitude: float, 
                         capacidade_total: int, endereco_original: str = "", 
                         vagas_6: int = 0, vagas_7: int = 0, vagas_8: int = 0, vagas_9: int = 0, vagas_eja: int = 0) -> pd.DataFrame:
        """
        Adiciona uma nova escola ao DataFrame
        
        Args:
            escolas_df: DataFrame existente
            nome: Nome da escola
            latitude: Latitude
            longitude: Longitude
            capacidade_total: Capacidade total de alunos
            endereco_original: Endereço original (opcional)
            vagas_6, vagas_7, vagas_8, vagas_9, vagas_eja: Vagas por série (opcional)
        """
        # Obter próximo ID
        novo_id = escolas_df['escola_id'].max() + 1 if len(escolas_df) > 0 else 1
        
        # Geocoding reverso
        geocoding_result = self.reverse_geocode(latitude, longitude)
        
        # Criar nova escola
        nova_escola = {
            'escola_id': novo_id,
            'nome_escola': nome,
            'latitude': latitude,
            'longitude': longitude,
            'endereco': geocoding_result['formatted_address'],
            'endereco_original': endereco_original,
            'status_geocoding': geocoding_result['status'],
            'capacidade_total': capacidade_total,
            'vagas_disponiveis': capacidade_total,
            'vagas_6': vagas_6,
            'vagas_7': vagas_7,
            'vagas_8': vagas_8,
            'vagas_9': vagas_9,
            'vagas_eja': vagas_eja
        }
        
        # Adicionar ao DataFrame
        nova_escola_df = pd.DataFrame([nova_escola])
        escolas_df = pd.concat([escolas_df, nova_escola_df], ignore_index=True)
        
        print(f"Escola '{nome}' adicionada com sucesso (ID: {novo_id})")
        return escolas_df

def main():
    """Função principal para teste"""
    # Usar a chave da API que já foi testada
    API_KEY = "AIzaSyDFyl5SNJwrCdxNs33UzT1m-FV1gkORjtc"
    
    processador = ProcessadorEscolas(API_KEY)
    
    # Processar escolas
    try:
        escolas_df = processador.processar_escolas_csv('Escolas.csv')
        
        # Configurar capacidades específicas (opcional)
        config_capacidade = {
            'CE Roger Malhardes': 1200,
            'CE Rose Dalmaso': 400
        }
        escolas_df = processador.configurar_capacidade_escolas(escolas_df, config_capacidade)
        
        # Salvar resultado
        escolas_df.to_csv('escolas_processadas.csv', index=False)
        print(f"\nResultado salvo em: escolas_processadas.csv")
        
    except FileNotFoundError:
        print("Arquivo 'Escolas.csv' não encontrado.")
        print("Formato esperado:")
        print("Nome da Escola,Coordenadas ")
        print("CE Roger Malhardes,(-22.431341, -42.960244)")
        print("CE Rose Dalmaso,(-22.427957, -42.968969)")

if __name__ == "__main__":
    main()
