# Classificação da população ativa em 30/09/2026

## Regra de aplicação

O modelo do item 3.3 foi ajustado na coorte pagante de 01/09/2026, com julho e agosto como janela comportamental. O status e o plano em 30/09 são reconstruídos pelo último evento de início, renovação ou expiração anterior a 01/10/2026, com horários convertidos para Brasília. Desligar a renovação automática não é expiração e não retira o assinante da base ativa. `assinaturas.csv` fornece a data histórica de início e a lista de contas; `status_atual` e `data_fim` do retrato de 01/10 não definem o status histórico. Para a fotografia de 30/09:

1. Assinantes ainda ativos no corte e presentes na coorte de 01/09 mantêm o grupo atribuído pelo modelo revisado. Não se retreina nem se recalculam centroides nesta etapa de aplicação.
2. Assinantes cuja assinatura começou entre 01/09 e 30/09 recebem a categoria **Novo em setembro · sem janela comparável**. Julho e agosto antecedem a assinatura; imputar zero criaria uma falsa evidência de inatividade.
3. Assinantes ativos com início anterior a setembro e sem grupo na coorte de 01/09 interrompem a execução para investigação. O script não inventa uma classe para reativações ou inconsistências.
4. Contas internas são excluídas pelo domínio `@vitaliza.com.br`; o plano vigente é o último evento com plano preenchido e apenas mensal/anual entram na população pagante.

## Execução

Depois de rodar o modelo revisado do item 3.3 com o data room original:

```sh
python src/segmentacao/kmeans_3_3.py
python src/segmentacao/classificar_ativos_3009.py
```

O mapeamento individual fica apenas em `dados/processados/segmentacao/classificacao_3009_assinantes.csv`, fora do Git. O arquivo versionado `saidas/segmentacao/classificacao_3009_resumo.csv` contém apenas contagens agregadas.

## Conferências obrigatórias

- Uma linha por usuário ativo no corte, sem duplicidade.
- Total da base reconciliado com o enunciado (referência: 14.753); o script interrompe a execução se divergir.
- Soma das categorias igual ao total ativo.
- Nenhum novo assinante de setembro incluído no grupo Sem treino, pois não teve janela de observação prévia.
- Nenhum assinante antigo ativo sem grupo silenciosamente descartado.

**Limitação desta branch:** os arquivos originais de `dados/brutos/` não estão disponíveis neste ambiente. O script e os testes sintéticos foram preparados, mas a contagem de 30/09 e a geração dos agregados precisam ser executadas com o data room privado antes de declarar a classificação concluída.
