# App de retenção e mensagem com IA

O app mostra, para cada assinante, a chance de sair em 60 dias, os motivos, a decisão de contato e a mensagem. Quem opera não precisa saber programar.

## Como abrir

Na raiz do projeto, com o ambiente ativado e as dependências instaladas:

```
python -m marimo run src/app/app.py
```

O app abre sem chave e sem os dados brutos. A chave (`ANTHROPIC_API_KEY`, no arquivo `.env`, que fica fora do Git) só é necessária para gerar mensagens novas. Sem ela, o botão "Gerar com IA" não aparece.

## O que acontece na tela

**Aba Assinantes**

1. **Lista:** pessoas da amostra, do maior para o menor risco, com filtros de decisão e risco.
2. **Decisão:** o que fazer, com qual oferta e por quê. Vem da regra em `src/modelo/regra_contato.json`.
3. **Risco e motivos:** o modelo roda na hora. Junto do score aparece quantas pessoas parecidas saíram no teste.
4. **Simulação:** mudar treinos, uso do app ou renovação refaz o risco e a decisão. Mostra associação, não causa. Cobrança recusada ficou de fora porque o modelo erra a direção desse efeito.
5. **Mensagem:** aparece como o cliente veria. O texto pode ser editado, e a conferência acompanha a digitação. O app não envia nada.

**Aba Plano do mês:** contatos, custo e saídas esperadas na base inteira.

## Desenho da tela

- A decisão vem primeiro; simulador, edição e dados enviados à IA ficam recolhidos até serem necessários.
- Uma cor de destaque. O nível de risco sempre tem ícone e texto, além da cor.
- Contraste dos textos acima de 4,5:1 nos temas claro e escuro. No celular, a lista fica acima do detalhe.
- Para trocar as cores, basta mudar as variáveis no início de `src/app/estilo.css`.

## Mensagem com IA

| Item | Definição |
|---|---|
| Mensagens do app | 72 textos, duas variantes para cada uma das 36 pessoas da amostra sintética com contato. Escritos pelo Claude Opus 5.5 no Claude Code, com o prompt do app, sem chamada à API. Nenhum texto se refere a um assinante real |
| Geração ao vivo (opcional) | Claude Haiku 5.5 pela API, com a chave no `.env` |
| Briefing | `src/app/briefing.json`, com os sete campos da Aula 9. Validado por Negócios em 17/12/2026 |
| Muda a cada pessoa | Persona, faixa de risco, score arredondado, plano, uso, objetivo declarado, oferta e canal |
| Não é enviado | Nome, e-mail, ID, idade e contagem exata de treinos |
| Conferência | Limite de caracteres, termos proibidos e presença de uma das alternativas da oferta efetiva configurada na regra. Se reprovar, a IA tem uma chance de corrigir; se reprovar de novo, o problema aparece na tela |
| Aviso | "Mensagem automática da Vitaliza", com a saída da lista, acrescentado pelo código |

No canal CS, o texto é um roteiro para o atendente, não uma mensagem para o cliente. Os termos proibidos destinados a mensagens externas não são conferidos nele; a oferta configurada continua sendo validada.

## Amostra pública

O CSV publicado contém 135 registros inteiramente sintéticos, gerados do zero por src/app/amostra.py. Nenhuma linha, ID, hash ou atributo de assinante real é copiado para a demonstração. Os códigos A-xxx são fictícios e a coluna origem_dados identifica explicitamente os registros como sintéticos. A amostra serve apenas para demonstrar a interface e o fluxo; não representa pessoas, distribuição da base, desempenho real nem deve orientar contatos.

A amostra usa as mesmas cinco personas da base real. Quem acabou de assinar aparece como Novos, como na classificação de 30/09 (`src/segmentacao/classificar_3009.py`). Até 18/12, 22 linhas usavam o rótulo "Novo em setembro"; as 6 mensagens dessas linhas foram reescritas com o prompt atual, no mesmo método das demais (Claude no Claude Code, sem chamada à API).

**Número principal do cartão de risco (17/12):** o app mostra a saída observada no teste para pessoas parecidas (mesma situação do contrato e faixa de score). O score do modelo aparece no texto, como critério de ordem, porque no mensal ele fica acima da saída real (`Modelo_Preditivo.md`, calibração).

## Arquivos

| Arquivo | Função |
|---|---|
| `src/app/app.py` | Tela |
| `src/app/estilo.css` | Cores e espaços |
| `src/app/nucleo.py` | Score, regra e simulação |
| `src/app/mensagem.py` | Prompt, chamada à IA e conferência |
| `src/app/briefing.json` | Conteúdo do briefing, editável por Negócios |
| `src/app/amostra.py` | Gera a amostra e os pesos em `src/app/demonstracao/` |
| `src/app/demonstracao/mensagens.json` | 72 mensagens da amostra sintética, escritas no Claude Code sem chamada à API; a geração pela API é opcional |
| `src/app/pregerar.py` | Opcional: gera pela API as mensagens da amostra |
| `tests/test_app.py` | Testes |

## Limites

- A chamada à API está escrita e testada com respostas simuladas, mas nunca foi feita com uma chave real.
- Cada mensagem salva vale para o prompt com que foi escrita. Na simulação, ou se o briefing mudar, o app mostra um texto fixo, identificado como tal.
- O custo por mensagem (R$ 0,0016) é premissa para o uso da API; não foi medido.
- O modelo exagera o risco nos planos mensais. O app avisa quando isso acontece.
- A regra e o briefing foram validados por Negócios em 17/12/2026 (decisões D1 a D4, em `Diario_Decisoes.md`). Cada perfil recebe o próprio desafio; a campanha de agosto mediu um desafio único, e o grupo de controle de cada perfil vai mostrar se o efeito muda.
- A amostra pública é sintética; não deve ser interpretada como base de clientes ou usada para disparar contatos.
