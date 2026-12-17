"""Cria uma amostra inteiramente sintética para a demonstração pública do app.

Nenhuma linha de assinante é copiada, amostrada ou transformada. O CSV publicado é
gerado do zero, com perfis fictícios e identificadores A-xxx sem correspondência real.
Os pesos do modelo e o corte de WhatsApp continuam sendo os do modelo treinado.
Executar da raiz, depois de pontuar.py: python src/app/amostra.py
"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[0] / 'modelo'))
from base import ATRIBUTOS, PROC
from pontuar import faixa, situacao

DEMO = AQUI / 'demonstracao'
N = 135
SEMENTE = 20261217
PERSONAS = ['Treino em ambiente fechado', 'Frequentes ao ar livre',
            'Esporádicos ao ar livre', 'Novos', 'Novo em setembro', 'Sem treino']
OBJETIVOS = ['saude', 'estetica', 'performance', 'social', 'mente']


class Gerador:
    """Gerador determinístico simples, reproduzível sem IDs reais."""
    def __init__(self, semente):
        self.estado = semente

    def numero(self):
        self.estado = (1664525 * self.estado + 1013904223) % (2 ** 32)
        return self.estado / (2 ** 32)

    def inteiro(self, minimo, maximo):
        return minimo + int(self.numero() * (maximo - minimo + 1))


def gerar_sinteticos(n=N, semente=SEMENTE):
    g, linhas = Gerador(semente), []
    for i in range(n):
        plano = 'anual' if g.numero() < 0.42 else 'mensal'
        dias = g.inteiro(6, 12) * 5 if plano == 'anual' else g.inteiro(13, 72) * 5
        anual_janela = int(plano == 'anual' and 30 <= dias <= 60)
        renovacao_desligada = int(g.numero() < 0.08)
        atual, anterior = g.inteiro(0, 5), g.inteiro(0, 5)
        sem_treino = int(atual + anterior == 0)
        objetivo = OBJETIVOS[i % len(OBJETIVOS)]
        canal = ['canal_app_store', 'canal_google_play', 'canal_web_cartao'][i % 3]
        idade = [25, 35, 45, 55, 65][i % 5]
        tempo = g.inteiro(1, 36) * 30
        row = {
            'codigo': f'A-{i + 1:03d}', 'origem_dados': 'SINTÉTICO',
            'plano': plano, 'persona': PERSONAS[i % len(PERSONAS)], 'objetivo': objetivo,
            'plano_anual': int(plano == 'anual'), 'anual_renova_60d': anual_janela,
            'dias_ate_renovacao': dias, 'tempo_casa_dias': tempo,
            'treinos_30d': atual, 'treinos_31_60d': anterior,
            'queda_treinos': (anterior - atual) / (atual + anterior + 2),
            'dias_sem_treinar': 60 if sem_treino else g.inteiro(0, 30),
            'sem_treino_60d': sem_treino,
            'parcela_ar_livre': 0.5 if sem_treino else [0, .25, .5, .75, 1][g.inteiro(0, 4)],
            'sessoes_app_mes': g.inteiro(0, 6) * 5,
            'renovacao_desligada': renovacao_desligada,
            'recusas_90d': int(g.numero() < .08), 'carencia_90d': int(g.numero() < .02),
            'canal_app_store': int(canal == 'canal_app_store'),
            'canal_google_play': int(canal == 'canal_google_play'),
            'canal_web_cartao': int(canal == 'canal_web_cartao'),
            'tickets_90d': int(g.numero() < .12), 'idade': idade,
        }
        for tema in OBJETIVOS:
            row[f'objetivo_{tema}'] = int(objetivo == tema)
        linhas.append(row)
    return pd.DataFrame(linhas)[['codigo', 'origem_dados', 'plano', 'persona', 'objetivo'] + ATRIBUTOS]


def executar():
    DEMO.mkdir(exist_ok=True)
    modelo = joblib.load(PROC / 'modelo.joblib')['modelo']
    score = pd.read_parquet(PROC / 'score_3009.parquet')
    corte = float(score[score.canal_contato.eq('WhatsApp')].score.min())
    amostra = gerar_sinteticos()
    amostra.to_csv(DEMO / 'amostra.csv', index=False, float_format='%.4f')
    json.dump({'_leia': 'Pesos da regressão logística. A amostra CSV é inteiramente sintética.',
               'atributos': ATRIBUTOS, 'media': modelo[0].mean_.tolist(),
               'escala': modelo[0].scale_.tolist(), 'pesos': modelo[-1].coef_[0].tolist(),
               'intercepto': float(modelo[-1].intercept_[0]), 'corte_whatsapp': corte},
              (DEMO / 'modelo.json').open('w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'amostra sintética: {len(amostra)} linhas | corte WhatsApp: {corte:.4f}')


if __name__ == '__main__':
    executar()
