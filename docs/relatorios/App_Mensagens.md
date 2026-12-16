# App de retenção e mensagem com IA

O app mostra, para cada assinante, a chance de sair em 60 dias, os motivos, a decisão de contato e a mensagem. Quem opera não precisa saber programar.

## Como abrir

Na raiz do projeto, com o ambiente ativado e as dependências instaladas:

```
python -m marimo run src/app/app.py
```

O app abre sem chave e sem os dados brutos. A chave (`ANTHROPIC_API_KEY`, no arquivo `.env`, que fica fora do Git) só é necessária para gerar mensagens novas com a IA.

## O que acontece na tela

1. **Escolha:** filtros de decisão e risco, e a lista de assinantes da amostra.
2. **Risco:** o modelo roda na hora. Ao lado do score aparece a saída real de pessoas parecidas no teste.
3. **Decisão:** a regra de `src/modelo/regra_contato.json` diz se há contato, por qual canal, com qual oferta e por quê.
4. **Simulação:** mudar treinos, uso do app, renovação ou cobrança refaz o score e a decisão. A simulação mostra associação, não causa.
5. **Mensagem:** duas variantes, conferidas pelo código e editáveis. O app não envia nada.

## Mensagem com IA

| Item | Definição |
|---|---|
| Modelo | Claude Haiku 5.5 |
| Briefing | `src/app/briefing.json`, com os sete campos da Aula 9. **Rascunho: aguarda validação de Negócios** |
| Muda a cada pessoa | Persona, faixa de risco, plano, uso, objetivo declarado, oferta e canal |
| Não é enviado | Nome, e-mail, ID, idade, score exato e contagem exata de treinos |
| Conferência | Limite de caracteres, termos proibidos e presença da oferta. Se reprovar, a IA tem uma chance de corrigir; se reprovar de novo, o problema aparece na tela |
| Aviso | "Mensagem automática da Vitaliza", com a saída da lista, acrescentado pelo código |

No canal CS, o texto é um roteiro para o atendente, não uma mensagem para o cliente. Por isso, os termos proibidos não são conferidos nele.

## Amostra pública

São 135 assinantes, sem ID nem datas e com valores arredondados. Cada um pertence a um grupo de pelo menos 20 pessoas da base com o mesmo plano, faixa de idade, tempo de casa, canal e persona. A amostra foi montada para mostrar todas as situações e não representa as proporções da base; para isso, use a tabela do plano do mês.

## Arquivos

| Arquivo | Função |
|---|---|
| `src/app/app.py` | Tela |
| `src/app/nucleo.py` | Score, regra e simulação |
| `src/app/mensagem.py` | Prompt, chamada à IA e conferência |
| `src/app/briefing.json` | Conteúdo do briefing, editável por Negócios |
| `src/app/amostra.py` | Gera a amostra e os pesos em `src/app/demonstracao/` |
| `src/app/pregerar.py` | Gera e salva as mensagens da amostra (precisa da chave) |
| `tests/test_app.py` | Testes |

## Limites

- Nenhuma mensagem real foi gerada ainda: falta a chave. Até lá, o app mostra um texto fixo, identificado como "sem IA".
- O custo por mensagem (R$ 0,0016) ainda é premissa; `pregerar.py` informa o valor medido.
- O modelo exagera o risco nos planos mensais. O app avisa quando isso acontece.
- A regra e o briefing são provisórios até a validação de Negócios.
