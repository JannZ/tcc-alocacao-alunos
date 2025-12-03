#!/usr/bin/env python3
"""
Processador de Alunos - Sistema Modular
Processa planilha de alunos com formato simples: ID, Coordenadas, Nota, PCD
"""

import pandas as pd
import numpy as np
import random
from typing import Dict, List, Tuple
import requests
import time

class ProcessadorAlunos:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api/geocode/json"
        self.delay = 0.1  # Delay entre requisições
        
    def parse_coordinates(self, coord_str: str) -> Tuple[float, float]:
        """Extrai latitude e longitude de uma string de coordenadas"""
        try:
            # Remove parênteses e espaços, divide por vírgula
            clean_str = coord_str.strip('()').replace(' ', '')
            lat, lon = clean_str.split(',')
            return float(lat), float(lon)
        except:
            raise ValueError(f"Formato de coordenadas inválido: {coord_str}")
    
    def corrigir_coordenada(self, coord: str) -> float:
        """
        Corrige coordenadas com pontos extras (formato Excel mal formatado)
        Ex: -2.243.134.122.987.150 -> -22.431341
        Ex: -22.427.956.735.266.600 -> -22.427956
        
        Latitude esperada: -22.xxxxxx (Teresópolis fica perto de -22.4)
        Longitude esperada: -42.xxxxxx ou -43.xxxxxx (Teresópolis fica perto de -42.9)
        """
        try:
            coord_str = str(coord).strip()
            
            # Remove sinal negativo temporariamente
            negativo = coord_str.startswith('-')
            if negativo:
                coord_str = coord_str[1:]
            
            # Remove todos os pontos
            coord_limpa = coord_str.replace('.', '')
            
            # Se tem muitos dígitos (>10), assume formatação incorreta
            # Ex: -2.243.134... tem pontos extras que precisam ser removidos
            if len(coord_limpa) > 10:
                # Para Teresópolis:
                # Latitude: começa com 22xxxxxx (8 dígitos)
                # Longitude: começa com 42xxxxxx ou 43xxxxxx (8 dígitos)
                
                # Pega os primeiros 8 dígitos significativos
                coord_limpa = coord_limpa[:8]
            
            # Reconstrói no formato decimal correto
            # Primeiros 2 dígitos = parte inteira (22 ou 42/43)
            # Restante = parte decimal
            if len(coord_limpa) >= 2:
                parte_inteira = coord_limpa[:2]
                parte_decimal = coord_limpa[2:] if len(coord_limpa) > 2 else "0"
                
                # Limita parte decimal a 6 dígitos (precisão suficiente)
                if len(parte_decimal) > 6:
                    parte_decimal = parte_decimal[:6]
                
                # Reconstrói
                coord_final = f"{'-' if negativo else ''}{parte_inteira}.{parte_decimal}"
                resultado = float(coord_final)
                
                return resultado
            else:
                raise ValueError(f"Coordenada muito curta: {coord_limpa}")
                
        except (ValueError, IndexError) as e:
            # Tenta método alternativo: converter diretamente removendo pontos
            try:
                coord_alt = str(coord).replace('.', '')
                # Se ainda tem muitos dígitos, assume formato 22xxxxxx e divide
                if len(coord_alt) > 8:
                    parte_inteira = coord_alt[:2]
                    parte_decimal = coord_alt[2:8]
                    resultado = float(f"{'-' if str(coord).startswith('-') else ''}{parte_inteira}.{parte_decimal}")
                    return resultado
                else:
                    return float(coord_alt) if coord_alt else float(coord)
            except:
                raise ValueError(f"Não foi possível corrigir coordenada: {coord}. Erro original: {e}")
    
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
    
    def processar_alunos_csv(self, arquivo_csv: str) -> pd.DataFrame:
        """
        Processa arquivo CSV de alunos com formato:
        Formato 1: ID, Coordenadas, Nota, PCD
        Formato 2: ID, latitude, longitude, Nota, PCD
        """
        print("=" * 60)
        print("PROCESSADOR DE ALUNOS")
        print("=" * 60)
        
        # Carregar dados
        df = pd.read_csv(arquivo_csv)
        print(f"Arquivo carregado: {arquivo_csv}")
        print(f"Total de alunos: {len(df)}")
        
        # Detectar formato do arquivo
        tem_coordenadas_combinadas = 'Coordenadas' in df.columns
        tem_latitude_longitude = 'latitude' in df.columns and 'longitude' in df.columns
        
        if not tem_coordenadas_combinadas and not tem_latitude_longitude:
            raise ValueError("Arquivo deve ter 'Coordenadas' OU 'latitude' e 'longitude'")
        
        # Verificar colunas obrigatórias
        if tem_coordenadas_combinadas:
            colunas_obrigatorias = ['ID', 'Coordenadas', 'Nota', 'PCD']
        else:
            colunas_obrigatorias = ['ID', 'latitude', 'longitude', 'Nota', 'PCD']
        
        for col in colunas_obrigatorias:
            if col not in df.columns:
                raise ValueError(f"Coluna obrigatória '{col}' não encontrada no arquivo")
        
        # Processar cada aluno
        alunos_processados = []
        
        for idx, row in df.iterrows():
            aluno_id = row['ID']
            nota = row['Nota']
            pcd = row['PCD']
            
            if (idx + 1) % 100 == 0 or idx == 0:
                print(f"Processando aluno {idx + 1}/{len(df)}")
            
            # Parse das coordenadas baseado no formato
            try:
                if tem_coordenadas_combinadas:
                    coordenadas = row['Coordenadas']
                    lat, lon = self.parse_coordinates(coordenadas)
                else:
                    # Formato com latitude e longitude separados
                    lat_str = str(row['latitude'])
                    lon_str = str(row['longitude'])
                    
                    # Corrigir coordenadas se tiverem pontos extras
                    lat = self.corrigir_coordenada(lat_str)
                    lon = self.corrigir_coordenada(lon_str)
            except (ValueError, KeyError) as e:
                print(f"Erro nas coordenadas do aluno {aluno_id}: {e}")
                continue
            
            # Geocoding reverso
            geocoding_result = self.reverse_geocode(lat, lon)
            
            # Criar registro do aluno
            aluno_data = {
                'id_aluno': aluno_id,
                'latitude': lat,
                'longitude': lon,
                'nota': nota,
                'pcd': pcd,
                'endereco': geocoding_result['formatted_address'],
                'status_geocoding': geocoding_result['status']
            }
            
            alunos_processados.append(aluno_data)
        
        # Converter para DataFrame
        alunos_df = pd.DataFrame(alunos_processados)
        
        # Estatísticas
        print("\n" + "=" * 60)
        print("ESTATÍSTICAS FINAIS")
        print("=" * 60)
        print(f"Total de alunos: {len(alunos_df)}")
        
        if len(alunos_df) > 0:
            print(f"Geocoding bem-sucedido: {len(alunos_df[alunos_df['status_geocoding'] == 'success'])}")
            print(f"Erros de geocoding: {len(alunos_df[alunos_df['status_geocoding'] != 'success'])}")
            
            # Estatísticas das notas
            print(f"\nESTATÍSTICAS DAS NOTAS:")
            print(f"   Média: {alunos_df['nota'].mean():.2f}")
            print(f"   Desvio padrão: {alunos_df['nota'].std():.2f}")
            
            # Estatísticas PCD
            pcd_count = alunos_df['pcd'].sum()
            print(f"\nESTATÍSTICAS PCD:")
            print(f"   Total PCD: {pcd_count} alunos")
            print(f"   Percentual PCD: {pcd_count/len(alunos_df)*100:.1f}%")
            print(f"   Não PCD: {len(alunos_df) - pcd_count} alunos")
        else:
            print("Nenhum aluno foi processado com sucesso.")
        
        return alunos_df

def main():
    """Função principal para teste"""
    # Usar a chave da API que já foi testada
    API_KEY = "AIzaSyDFyl5SNJwrCdxNs33UzT1m-FV1gkORjtc"
    
    processador = ProcessadorAlunos(API_KEY)
    
    # Processar alunos (assumindo que existe um arquivo 'alunos_simples.csv')
    try:
        alunos_df = processador.processar_alunos_csv('alunos_simples.csv')
        
        # Salvar resultado
        alunos_df.to_csv('alunos_processados.csv', index=False)
        print(f"\nResultado salvo em: alunos_processados.csv")
        
    except FileNotFoundError:
        print("Arquivo 'alunos_simples.csv' não encontrado.")
        print("Formato esperado:")
        print("ID,Coordenadas,Nota,PCD")
        print("1,(-22.431341, -42.960244),7.5,0")
        print("2,(-22.427957, -42.968969),8.2,1")

if __name__ == "__main__":
    main()
