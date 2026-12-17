"""T5 · Mensagem personalizada: prompt dinâmico, chamada ao Claude Haiku 5.5 e validação do texto.

A IA recebe só persona, faixa e score de risco arredondado, plano, uso e objetivo declarado. Nome, e-mail e identificador
nunca entram: dados_permitidos() monta o que é enviado campo a campo e ignora o resto da linha.
O conteúdo do briefing fica em briefing.json, que Negócios pode editar sem mexer no código.
"""
import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path

import anthropic
from pydantic import BaseModel

AQUI = Path(__file__).resolve().parent
ROOT = AQUI.parents[1]
BRIEFING = json.loads((AQUI / 'briefing.json').read_text(encoding='utf-8'))
MODELO = 'claude-haiku-5-5'
US_ENTRADA, US_SAIDA, CAMBIO = 0.10 / 1e6, 0.50 / 1e6, 5.71  # Premissas_Custo_ROI.md
FAIXAS = {'alto': 'alto (probabilidade de saída de 20% ou mais em 60 dias)',
          'médio': 'médio (probabilidade de saída de 10% a 20% em 60 dias)',
          'baixo': 'baixo (probabilidade de saída abaixo de 10% em 60 dias)'}
OBJETIVOS = {'saude': 'bem-estar', 'estetica': 'treinar para se sentir bem consigo', 'performance': 'melhorar o desempenho',
             'social': 'treinar em companhia', 'mente': 'relaxar e aliviar a rotina', 'evento pessoal': 'preparar-se para uma data especial'}


class Variante(BaseModel):
    titulo: str
    texto: str


class Mensagens(BaseModel):
    variante_a: Variante
    variante_b: Variante


class SemMensagem(Exception):
    """A mensagem não pôde ser gerada; o texto explica o motivo para quem usa o app."""


def uso(l):
    """Resume o uso em palavras: a IA não precisa da contagem exata de treinos."""
    n, antes = l['treinos_30d'], l['treinos_31_60d']
    nivel = 'nenhum treino' if n == 0 else 'até 1 treino por semana' if n <= 4 else 'de 1 a 3 treinos por semana' if n <= 12 else 'mais de 3 treinos por semana'
    ritmo = 'menos que no mês anterior' if n < antes else 'mais que no mês anterior' if n > antes else 'igual ao mês anterior'
    app = 'não abriu o app no mês' if l['sessoes_app_mes'] == 0 else 'abriu o app no mês'
    return f'{nivel} nos últimos 30 dias ({ritmo}); {app}'


def dados_permitidos(l):
    """Tudo o que sai do computador sobre a pessoa. Lista fechada: campo novo só entra se for escrito aqui."""
    return {'persona': l['persona'], 'faixa de risco': FAIXAS[l['faixa']], 'score de risco': f"{100 * l['score']:.0f}%",
            'plano': l['plano'], 'uso': uso(l),
            'objetivo declarado': OBJETIVOS.get(l['objetivo'], 'não informado')}


def instrucao(b=BRIEFING):
    """Parte fixa do prompt, igual para todos."""
    nunca = '\n'.join(f'- {n}' for n in b['6_nunca_dizer'])
    return f"""Você escreve mensagens da Vitaliza, um app de assinatura para quem treina.

Tom de voz: {b['4_tom']['descricao']}
Soa certo: "{b['4_tom']['soa_certo']}"
Soa errado: "{b['4_tom']['soa_errado']}"

Nunca diga:
{nunca}

Os dados da pessoa servem para você escolher o assunto, o tom e o tamanho do convite. Não os cite nem deixe transparecer que os conhece: quem lê não deve se sentir observado. Quanto maior o risco, mais simples e fácil deve ser o primeiro passo.

Escreva duas variantes com abordagens diferentes, para um teste entre elas. Cada uma faz um único convite e cita a oferta indicada, sem inventar regras, prazos ou benefícios. O aviso de mensagem automática é acrescentado depois; não o escreva."""


def pedido(l, b=BRIEFING):
    """Parte dinâmica do prompt: segmento, risco, variáveis da pessoa, oferta e canal."""
    if not l['canal_contato'] or not l['oferta']:
        raise SemMensagem('A regra diz para não contatar esta pessoa, então não há mensagem a gerar.')
    c = b['3_canal'][l['canal_contato']]
    dados = '\n'.join(f'- {k}: {v}' for k, v in dados_permitidos(l).items())
    titulo = f"título com até {c['titulo_max']} caracteres" if c['titulo_max'] else 'título vazio'
    segmento = b['1_segmento'].get(l['persona'], 'Adapte a mensagem ao perfil sem expor os dados usados na segmentação.')
    objetivo = b['2_objetivo'].get(l['oferta'], f"Apresentar a oferta configurada: {l['oferta']}.")
    return f"""Dados da pessoa:
{dados}

Como falar com este segmento: {segmento}
Objetivo: {objetivo}
Oferta: {l['oferta']}
Canal: {l['canal_contato']}, {c['formato']}
Limites por variante: {titulo}; texto com até {c['texto_max']} caracteres."""


def impressao(l):
    """Identifica o prompt usado. Se o briefing ou os dados mudarem, a mensagem salva deixa de corresponder."""
    return hashlib.sha256((instrucao() + pedido(l)).encode()).hexdigest()[:12]


def _normalizar(texto):
    texto = unicodedata.normalize('NFKD', str(texto)).encode('ascii', 'ignore').decode('ascii')
    return re.sub(r'[^a-z0-9]+', ' ', texto.lower()).strip()


def validar(v, canal, b=BRIEFING, oferta=None):
    """Valida limites, termos proibidos e a oferta efetivamente configurada na regra."""
    c, tudo = b['3_canal'][canal], f'{v.titulo} {v.texto}'
    erros = []
    if not v.texto.strip():
        erros.append('texto vazio')
    if len(v.texto) > c['texto_max']:
        erros.append(f'texto com {len(v.texto)} caracteres; o limite é {c["texto_max"]}')
    if len(v.titulo) > c['titulo_max']:
        erros.append(f'título com {len(v.titulo)} caracteres; o limite é {c["titulo_max"]}')
    if canal != 'CS':  # o roteiro do CS é lido pelo atendente, não pelo cliente
        for t in b['termos_proibidos']:
            if m := re.search(t, tudo, re.I):
                erros.append(f'termo proibido: "{m.group()}"')
    if oferta:
        opcoes = [p.strip() for p in re.split(r'\s+ou\s+', oferta, flags=re.I) if p.strip()]
        texto = _normalizar(tudo)
        if not any(_normalizar(opcao) in texto for opcao in opcoes):
            erros.append(f'não cita a oferta configurada ({oferta})')
    return erros

def ler_env(arquivo=ROOT / '.env'):
    """Põe a chave do .env no ambiente, sem mostrá-la. Uma chave já definida no ambiente prevalece."""
    if arquivo.exists():
        for linha in arquivo.read_text(encoding='utf-8-sig').splitlines():
            nome, _, valor = linha.strip().partition('=')
            valor = valor.strip().strip('"\'')
            if nome.strip() == 'ANTHROPIC_API_KEY' and valor:
                os.environ.setdefault('ANTHROPIC_API_KEY', valor)


def tem_chave():
    ler_env()
    return bool(os.environ.get('ANTHROPIC_API_KEY'))


def gerar(l, cliente=None):
    """Gera as duas variantes. Se alguma reprovar na validação, pede uma correção, uma única vez."""
    canal, texto = l['canal_contato'], pedido(l)
    if cliente is None:
        if not tem_chave():
            raise SemMensagem('Falta a chave da API no arquivo .env.')
        cliente = anthropic.Anthropic(timeout=60)
    entrada = saida = 0
    conteudo = texto
    for tentativa in (1, 2):
        try:
            r = cliente.messages.parse(model=MODELO, max_tokens=4000, system=instrucao(), output_format=Mensagens,
                                       output_config={'effort': 'low'}, messages=[{'role': 'user', 'content': conteudo}])
        except anthropic.AuthenticationError as e:
            raise SemMensagem('A chave da API foi recusada. Confira o arquivo .env.') from e
        except anthropic.RateLimitError as e:
            raise SemMensagem('Limite de uso da API atingido. Tente de novo em alguns minutos.') from e
        except anthropic.APIStatusError as e:
            raise SemMensagem(f'A API devolveu o erro {e.status_code}. Confira também se há crédito na conta.') from e
        except anthropic.APIConnectionError as e:
            raise SemMensagem('Sem conexão com a API.') from e
        entrada, saida = entrada + r.usage.input_tokens, saida + r.usage.output_tokens
        if r.stop_reason != 'end_turn' or r.parsed_output is None:
            raise SemMensagem(f'A IA não concluiu o texto (motivo: {r.stop_reason}).')
        m = r.parsed_output
        erros = {n: validar(getattr(m, n), canal, oferta=l['oferta']) for n in ('variante_a', 'variante_b')}
        if not any(erros.values()):
            break
        conteudo = (f'{texto}\n\nUma versão anterior foi reprovada. Escreva outra, sem estes problemas:\n{m.model_dump_json()}\n'
                    + '\n'.join(f'- {n}: {e}' for n, es in erros.items() for e in es))
    return {**m.model_dump(), 'prompt': impressao(l), 'erros': erros, 'tentativas': tentativa, 'tokens_entrada': entrada, 'tokens_saida': saida,
            'custo_rs': (entrada * US_ENTRADA + saida * US_SAIDA) * CAMBIO, 'modelo': MODELO}


def texto_modelo(l, b=BRIEFING):
    """Texto fixo, escrito pelo grupo, para o app abrir sem chave. Não usa IA e não é personalizado."""
    if l['canal_contato'] == 'CS':
        a = Variante(titulo='Entender o momento antes de oferecer', texto='Pergunte como estão os treinos e o que mudou na rotina. Ouça primeiro. Se fizer sentido, ofereça um plano de treino personalizado. Se a pessoa precisar de tempo, ofereça uma pausa de até 60 dias.')
        return {'variante_a': a.model_dump()}
    oferta = l.get('oferta') or 'uma nova opção'
    a = Variante(titulo='Um novo passo para sua rotina' if b['3_canal'][l['canal_contato']]['titulo_max'] else '',
                 texto=f'Conheça {oferta} no app e escolha por onde começar, no seu ritmo.')
    return {'variante_a': a.model_dump()}
