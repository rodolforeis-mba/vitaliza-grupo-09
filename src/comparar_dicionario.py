"""Comparação dos arquivos brutos com docs/dicionario_dados.md, sem alterar os dados originais."""
from pathlib import Path
from collections import Counter
import csv
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'dados/brutos'

# Colunas e linhas esperadas, transcritas de docs/dicionario_dados.md.
ESPERADO = {
    'usuarios.csv': (64948, ['user_id','email','data_cadastro','data_nascimento','sexo','cidade','uf','cep_prefixo','canal_aquisicao','sistema','versao_app','relogio_conectado']),
    'assinaturas.csv': (32643, ['assinatura_id','user_id','plano_atual','canal_cobranca','inicio','status_atual','renovacao_automatica','data_fim','motivo_fim']),
    'amizades.csv': (113480, ['seguidor_id','seguido_id','desde']),
    'campanha_ago26.csv': (14120, ['user_id','grupo','enviado_em','canal','titulo_mensagem','oferta','abriu_push','abriu_email','clicou']),
    'eventos_assinatura.csv': (275565, ['user_id','data_hora','evento','plano','canal_cobranca','detalhe']),
    'pagamentos.csv': (165548, ['pagamento_id','user_id','data_hora','valor','metodo','status','tentativa']),
    'uso_mensal.csv': (591662, ['user_id','mes','atividades','atividades_ar_livre','atividades_video','minutos','dias_ativos','sessoes_app']),
    'atividades.parquet': (1254475, ['atividade_id','user_id','inicio','tipo','duracao_min','distancia_km','ritmo_min_km','fc_media','origem','gps_ok','treino_com']),
    'onboarding.csv': (63929, ['onboarding_id','user_id','respondido_em','objetivo_texto','como_conheceu','nivel','dias_por_semana']),
    'pesquisa_saida.csv': (643, ['resposta_id','user_id','respondido_em','motivo_principal','comentario']),
    'feed_posts.csv': (119309, ['post_id','user_id','data_hora','texto','curtidas']),
    'tickets_suporte.csv': (4422, ['ticket_id','user_id','aberto_em','canal','texto_cliente','categoria_atendente','status','resolvido_em']),
}
# Categorias que o dicionário lista explicitamente.
CATEGORIAS = {
    ('assinaturas.csv','plano_atual'): ['mensal','anual'],
    ('assinaturas.csv','canal_cobranca'): ['app_store','google_play','web_cartao','web_pix'],
    ('campanha_ago26.csv','grupo'): ['controle','desafio','cupom','conteudo'],
    ('campanha_ago26.csv','canal'): ['push+email'],
    ('campanha_ago26.csv','oferta'): ['30pct_3_meses','1_mes_gratis'],
    ('eventos_assinatura.csv','evento'): ['trial_iniciado','trial_expirado','assinatura_iniciada','renovacao','renovacao_automatica_desligada','renovacao_automatica_religada','periodo_carencia','assinatura_expirada','cancelamento_web','reembolso','chargeback'],
    ('eventos_assinatura.csv','plano'): ['mensal','anual'],
    ('eventos_assinatura.csv','canal_cobranca'): ['app_store','google_play','web_cartao','web_pix'],
    ('pagamentos.csv','metodo'): ['app_store','google_play','cartao','pix_automatico'],
    ('pagamentos.csv','status'): ['aprovado','recusado','estornado','chargeback'],
    ('atividades.parquet','origem'): ['app','garmin','apple_health'],
    ('pesquisa_saida.csv','motivo_principal'): ['preco','nao_uso','problema_tecnico','outro_app','saude','outro'],
    ('tickets_suporte.csv','canal'): ['chat','email','loja'],
    ('tickets_suporte.csv','status'): ['resolvido','aberto','sem_resposta'],
}
# Categorias sem lista no dicionário: verifica só variações de maiúsculas e espaços.
SEM_LISTA = {
    'usuarios.csv': ['sexo','uf','canal_aquisicao','sistema','relogio_conectado'],
    'assinaturas.csv': ['status_atual','renovacao_automatica','motivo_fim'],
    'atividades.parquet': ['tipo'],
    'onboarding.csv': ['nivel'],
    'tickets_suporte.csv': ['categoria_atendente'],
}
DATAS = {
    'usuarios.csv': ['data_cadastro','data_nascimento'], 'assinaturas.csv': ['inicio','data_fim'],
    'amizades.csv': ['desde'], 'campanha_ago26.csv': ['enviado_em'], 'eventos_assinatura.csv': ['data_hora'],
    'pagamentos.csv': ['data_hora'], 'uso_mensal.csv': ['mes'], 'atividades.parquet': ['inicio'],
    'onboarding.csv': ['respondido_em'], 'pesquisa_saida.csv': ['respondido_em'], 'feed_posts.csv': ['data_hora'],
    'tickets_suporte.csv': ['aberto_em','resolvido_em'],
}
HEATMAPS = {'2026-07-31': 12426, '2026-09-30': 13047}


def ler(f):
    """Lê todas as colunas como texto, sem converter vazios, para ver o valor bruto."""
    if f.suffix == '.parquet':
        df = pd.read_parquet(f, engine='pyarrow')
        return df.astype(str).where(df.notna(), '')
    with f.open('r', encoding='utf-8-sig', newline='') as stream:
        sep = csv.Sniffer().sniff(stream.read(16384), delimiters=',;\t|').delimiter
    return pd.read_csv(f, sep=sep, encoding='utf-8-sig', dtype=str, keep_default_na=False)


def padrao(v):
    return re.sub(r'[A-Za-z]', 'a', re.sub(r'\d', '9', v)) if v else '(vazio)'


def fmt(counter, n=6):
    return '; '.join(f'`{k}` ({v:,})' for k, v in counter.most_common(n))


def comparar():
    lines = ['## Comparação com o dicionário', '',
             f'Referência: docs/dicionario_dados.md. Gerado por src/comparar_dicionario.py. Leitura de todas as colunas como texto, sem conversão de vazios; nenhum arquivo de dados/brutos/ foi alterado.', '']
    linhas_tab, colunas_tab, cat_tab, var_tab, data_tab, outros = [], [], [], [], [], []
    for nome, (n_esp, cols_esp) in ESPERADO.items():
        df = ler(RAW / nome)
        print(f'{nome}: {len(df):,} linhas lidas', flush=True)
        linhas_tab.append(f'| {nome} | {n_esp:,} | {len(df):,} | {"ok" if n_esp == len(df) else "DIFERENTE"} |')
        falta = [c for c in cols_esp if c not in df.columns]
        sobra = [c for c in df.columns if c not in cols_esp]
        colunas_tab.append(f'| {nome} | {", ".join(falta) or "—"} | {", ".join(sobra) or "—"} |')
        for (arq, col), validos in CATEGORIAS.items():
            if arq != nome or col not in df.columns:
                continue
            vals = Counter(df[col])
            fora = Counter({k: v for k, v in vals.items() if k not in validos})
            cat_tab.append(f'| {nome} | {col} | {sum(fora.values()):,} | {fmt(fora) or "—"} |')
        for col in SEM_LISTA.get(nome, []):
            vals = Counter(df[col])
            grupos = {}
            for k in vals:
                grupos.setdefault(k.strip().lower(), []).append(k)
            variacoes = {g: ks for g, ks in grupos.items() if len(ks) > 1}
            exemplo = '; '.join(' / '.join(f'`{k}`' for k in ks) for ks in list(variacoes.values())[:3])
            var_tab.append(f'| {nome} | {col} | {len(vals):,} | {len(variacoes)} | {exemplo or "—"} |')
        for col in DATAS.get(nome, []):
            pads = Counter(df[col].map(padrao))
            data_tab.append(f'| {nome} | {col} | {len(pads)} | {fmt(pads, 4)} |')
        if nome == 'eventos_assinatura.csv':
            z = df['data_hora'].str.endswith('Z')
            tab = pd.crosstab(df['canal_cobranca'], z)
            for canal, row in tab.iterrows():
                outros.append(f'- eventos_assinatura.csv · `{canal}`: {int(row.get(True, 0)):,} horários com "Z" e {int(row.get(False, 0)):,} sem "Z".')
            vazio = df[df['plano'] == '']['evento']
            outros.append(f'- eventos_assinatura.csv · `plano` vazio por evento: {fmt(Counter(vazio), 11)}.')
        if nome == 'campanha_ago26.csv':
            outros.append(f'- campanha_ago26.csv · `canal` vazio por grupo: {fmt(Counter(df[df["canal"] == ""]["grupo"]), 4)}.')
            outros.append(f'- campanha_ago26.csv · `oferta` preenchida por grupo: {fmt(Counter(df[df["oferta"] != ""]["grupo"]), 4)}.')
        if nome == 'uso_mensal.csv':
            outros.append(f'- uso_mensal.csv · `mes` vai de {df["mes"].min()} a {df["mes"].max()} (dicionário: 2025-01 a 2026-09).')
        if nome == 'pagamentos.csv':
            num = pd.to_numeric(df['valor'], errors='coerce')
            outros.append(f'- pagamentos.csv · `valor`: {int(num.isna().sum()):,} valores não numéricos na leitura padrão; padrões mais comuns: {fmt(Counter(df["valor"].map(padrao)), 5)}.')
            rs = df['valor'].str.startswith('R$')
            outros.append(f'- pagamentos.csv · `valor` no formato "R$ 99,99" por método: {fmt(Counter(df[rs]["metodo"]), 4)}.')
            outros.append(f'- pagamentos.csv · `valor` negativo por status: {fmt(Counter(df[df["valor"].str.startswith("-")]["status"]), 4) or "—"}.')
            z = df['data_hora'].str.endswith('Z')
            for metodo, row in pd.crosstab(df['metodo'], z).iterrows():
                outros.append(f'- pagamentos.csv · `{metodo}`: {int(row.get(True, 0)):,} horários com "Z" e {int(row.get(False, 0)):,} sem "Z".')
        if nome == 'usuarios.csv':
            cep = df['cep_prefixo']
            curtos = cep[(cep != '') & (cep.str.replace(r'\.0$', '', regex=True).str.len() != 3)]
            outros.append(f'- usuarios.csv · `cep_prefixo`: {int((cep == "").sum()):,} vazios; {len(curtos):,} preenchidos sem 3 dígitos (padrões: {fmt(Counter(curtos.map(padrao)), 4) or "—"}).')
        if nome == 'atividades.parquet':
            # Só contagens: valores preenchidos são user_id e não devem ir para o GitHub.
            vazios = int((df['treino_com'] == '').sum())
            outros.append(f'- atividades.parquet · `treino_com`: {vazios:,} textos vazios e {len(df) - vazios:,} preenchidos; o dicionário diz "se houver", mas a coluna não tem nulos.')
        del df
    lines += ['### Linhas', '', '| Arquivo | Dicionário | Base | Situação |', '| --- | ---: | ---: | --- |', *linhas_tab, '',
              '### Colunas', '', '| Arquivo | Faltam | Sobram |', '| --- | --- | --- |', *colunas_tab, '',
              '### Categorias listadas no dicionário', '', 'Valores fora da lista do dicionário (inclui vazios).', '',
              '| Arquivo | Coluna | Linhas fora da lista | Valores fora da lista (mais comuns) |', '| --- | --- | ---: | --- |', *cat_tab, '',
              '### Categorias sem lista no dicionário', '', 'Variações = valores que viram o mesmo depois de tirar espaços e maiúsculas.', '',
              '| Arquivo | Coluna | Valores distintos | Grupos com variação | Exemplos |', '| --- | --- | ---: | ---: | --- |', *var_tab, '',
              '### Formatos de data', '', 'Padrão: dígitos viram 9 e letras viram a.', '',
              '| Arquivo | Coluna | Padrões distintos | Padrões mais comuns |', '| --- | --- | ---: | --- |', *data_tab, '',
              '### Heatmaps', '', '| Data | Dicionário | Base | Situação |', '| --- | ---: | ---: | --- |']
    for data, n_esp in HEATMAPS.items():
        n = sum(1 for _ in (RAW / 'heatmaps_90d' / data).glob('*.png'))
        lines.append(f'| {data} | {n_esp:,} | {n:,} | {"ok" if n == n_esp else "DIFERENTE"} |')
    lines += ['', '### Outros pontos', '', *outros, '']
    return lines


if __name__ == '__main__':
    print('\n'.join(comparar()))
