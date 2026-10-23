"""Inventário técnico dos arquivos recebidos, sem alterar os dados originais."""
from pathlib import Path
from collections import Counter
import csv
import gc
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'dados/brutos'
lines = ['# Inventário do data room Vitaliza · grupo 9', '',
         '## Escopo e limitações', '',
         'Inventário estrutural dos arquivos recebidos. Nenhum filtro, junção ou limpeza foi aplicado. Os números representam os arquivos completos, sem aplicação de corte temporal para análise de negócio.', '',
         'O pacote recebido contém 11 CSVs; o roteiro de configuração prevê 12. Sem a lista oficial não é possível concluir se há arquivo faltante ou divergência no roteiro. Enunciado, dicionário, LEIA-ME.md e premissas.md não vieram no pacote. Comparação de colunas e tipos esperados permanece pendente.', '',
         'Tipos são os detectados pelo pandas na leitura padrão, não uma validação do significado das colunas. Vazios seguem a detecção padrão de valores ausentes do pandas. Textos vazios ou espaços e sentinelas não convencionais podem exigir revisão quando o dicionário estiver disponível.', '']
summary=[]
for f in sorted(RAW.iterdir()):
    if f.suffix.lower() == '.csv':
        with f.open('r',encoding='utf-8-sig',newline='') as stream:
            sample=stream.read(16384)
        sep=csv.Sniffer().sniff(sample,delimiters=',;\t|').delimiter
        df=pd.read_csv(f,sep=sep,encoding='utf-8-sig',low_memory=False)
    elif f.suffix.lower() == '.parquet':
        df=pd.read_parquet(f,engine='pyarrow')
    else:
        continue
    rows,cols=df.shape
    print(f'{f.name}: {rows:,} linhas; {cols} colunas; entrada={rows}; saída={rows}; filtros=0; junções=0',flush=True)
    summary.append((f.name,rows,cols))
    lines += [f'## {f.name}', '',f'- Linhas: {rows:,}.',f'- Colunas: {cols}.',f'- Linhas antes/depois: {rows:,} / {rows:,}; sem filtros ou junções.', '',
              '| Coluna | Tipo detectado | Vazios |', '| --- | --- | ---: |']
    for col in df.columns:
        lines.append(f'| {str(col).replace("|", "&#124;")} | {df[col].dtype} | {int(df[col].isna().sum()):,} |')
    lines += ['']
    del df
    gc.collect()
lines += ['## Heatmaps', '', '| Data | Imagens | Exemplo |', '| --- | ---: | --- |']
for folder in sorted((RAW/'heatmaps_90d').iterdir()):
    images=sorted(f for f in folder.rglob('*') if f.is_file() and f.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.gif','.bmp','.tif','.tiff'})
    print(f'Heatmaps {folder.name}: {len(images)} imagens',flush=True)
    example=images[0].relative_to(folder).as_posix() if images else '(nenhuma)'
    lines.append(f'| {folder.name} | {len(images):,} | {example} |')
lines += ['', '## Comparação com o dicionário', '',
          'Pendente: docs/dicionario_dados.md não foi recebido. Não foram atribuídos significados, formatos esperados ou decisões de limpeza às colunas sem essa referência.', '',
          '## Preservação', '', 'Nenhum arquivo de dados/brutos/ foi modificado pelo inventário. Dados permanecem excluídos do Git. A proteção contra escrita é aplicada e verificada na etapa de importação.', '']
(ROOT/'saidas/inventario.md').write_text('\n'.join(lines),encoding='utf-8')
print('Inventário salvo em saidas/inventario.md',flush=True)
