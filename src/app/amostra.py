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

DEMO = AQUI / 'demonstracao'
N = 135
SEMENTE = 20261217
PERSONAS = ['Treino em ambiente fechado', 'Frequentes ao ar livre',
            'Esporádicos ao ar livre', 'Novos', 'Novo em setembro', 'Sem treino']
# 'Novo em setembro' é só um subtipo interno do gerador (menos de 30 dias de casa).
# Na base real, quem entrou em setembro é classificado como Novos (classificar_3009.py),
# então o rótulo publicado na amostra é 'Novos': são cinco personas, como no deck.
ROTULO = {'Novo em setembro': 'Novos'}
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


# situação do contrato por posição dentro de cada persona (23 posições x 6 personas >= 135 linhas):
# ML mensal com renovação ligada, MD mensal desligada, AJ anual que renova em até 60 dias, AF anual fora da janela,
# AD anual com renovação desligada. Cobre todas as decisões da regra com cerca de 40 contatos.
SITUACOES = ['ML'] * 6 + ['MD'] * 2 + ['AJ'] * 3 + ['AF'] * 9 + ['AD'] * 3
# comportamento coerente com cada persona: (treinos no mês, parcela ao ar livre, aberturas do app, dias sem treinar)
PERFIL = {
    'Treino em ambiente fechado': ((8, 16), (0, 0, .25), (10, 30), (0, 5)),
    'Frequentes ao ar livre': ((8, 16), (.75, 1, 1), (10, 30), (0, 5)),
    'Esporádicos ao ar livre': ((1, 5), (.75, 1, 1), (0, 10), (5, 25)),
    'Novos': ((3, 10), (0, .25, .5, .75, 1), (5, 20), (0, 15)),
    'Novo em setembro': ((0, 8), (0, .25, .5, .75, 1), (0, 20), (0, 15)),
    'Sem treino': ((0, 0), (.5,), (0, 5), (60, 60)),
}


def gerar_sinteticos(n=N, semente=SEMENTE):
    """Perfis fictícios coerentes com a persona: quem é Sem treino não treina; parte dos Novos tem menos de 30 dias."""
    g, linhas = Gerador(semente), []
    for i in range(n):
        persona, sit = PERSONAS[i % len(PERSONAS)], SITUACOES[(i // len(PERSONAS)) % len(SITUACOES)]
        (tmin, tmax), livre, (amin, amax), (dmin, dmax) = PERFIL[persona]
        novo = persona == 'Novo em setembro'
        if novo:
            tempo = g.inteiro(1, 29)
            sit = {'AJ': 'AF'}.get(sit, sit)  # quem assinou em setembro não renova o anual em 60 dias
        else:
            tempo = g.inteiro(2, 8) * 30 if persona == 'Novos' else g.inteiro(9, 36) * 30
        plano = 'mensal' if sit[0] == 'M' else 'anual'
        if plano == 'mensal':
            dias = g.inteiro(1, 6) * 5
        elif sit == 'AJ':
            dias = g.inteiro(6, 12) * 5
        elif novo:
            dias = (365 - tempo) // 5 * 5
        else:
            dias = g.inteiro(13, 72) * 5 if sit == 'AF' else g.inteiro(1, 72) * 5
        atual = g.inteiro(tmin, tmax)
        anterior = 0 if novo else g.inteiro(tmin, tmax)
        sem_treino = int(atual + anterior == 0)
        if sem_treino:
            sem_dias = 60 if not novo else tempo
        else:
            sem_dias = g.inteiro(dmin, dmax) if atual else max(30, g.inteiro(dmin, dmax))
        objetivo = OBJETIVOS[i % len(OBJETIVOS)]
        canal = ['canal_app_store', 'canal_google_play', 'canal_web_cartao'][i % 3]
        row = {
            'codigo': f'A-{i + 1:03d}', 'origem_dados': 'SINTÉTICO',
            'plano': plano, 'persona': ROTULO.get(persona, persona), 'objetivo': objetivo,
            'plano_anual': int(plano == 'anual'), 'anual_renova_60d': int(plano == 'anual' and dias <= 60),
            'dias_ate_renovacao': dias, 'tempo_casa_dias': tempo,
            'treinos_30d': atual, 'treinos_31_60d': anterior,
            'queda_treinos': (anterior - atual) / (atual + anterior + 2),
            'dias_sem_treinar': sem_dias, 'sem_treino_60d': sem_treino,
            'parcela_ar_livre': livre[g.inteiro(0, len(livre) - 1)],
            'sessoes_app_mes': g.inteiro(amin // 5, amax // 5) * 5,
            'renovacao_desligada': int(sit in ('MD', 'AD')),
            'recusas_90d': int(g.numero() < .05), 'carencia_90d': 0,
            'canal_app_store': int(canal == 'canal_app_store'),
            'canal_google_play': int(canal == 'canal_google_play'),
            'canal_web_cartao': int(canal == 'canal_web_cartao'),
            'tickets_90d': int(g.numero() < .12), 'idade': [25, 35, 45, 55, 65][i % 5],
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
